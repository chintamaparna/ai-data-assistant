import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_openai import ChatOpenAI

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent

load_dotenv(BACKEND_DIR / ".env")

DOCUMENT_DIR = BACKEND_DIR / "data" / "documents"
CHROMA_DIR = BACKEND_DIR / "data" / "chroma_db"
COLLECTION_NAME = "business_documents"


def get_vector_store():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError("Configure OPENAI_API_KEY in backend/.env")

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        api_key=api_key,
    )

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )


def ingest_documents():
    documents = []

    for file_path in DOCUMENT_DIR.glob("*.md"):
        content = file_path.read_text(encoding="utf-8")

        documents.append(
            Document(
                page_content=content,
                metadata={"source": file_path.name},
            )
        )

    if not documents:
        raise ValueError("No Markdown documents found")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100,
    )

    chunks = splitter.split_documents(documents)

    vector_store = get_vector_store()

    # Remove previous chunks from these source files before re-ingestion.
    for document in documents:
        vector_store.delete(
            where={"source": document.metadata["source"]}
        )

    vector_store.add_documents(chunks)

    return {
        "documents_processed": len(documents),
        "chunks_created": len(chunks),
    }


def search_documents(question: str, k: int = 3):
    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        question,
        k=k,
    )

    return [
        {
            "content": document.page_content,
            "source": document.metadata.get("source", "unknown"),
            "distance": float(score),
        }
        for document, score in results
    ]

def generate_rag_answer(question: str, k: int = 3):
    results = search_documents(question, k)

    if not results:
        return {
            "answer": "I couldn't find relevant information in the documents.",
            "sources": [],
        }

    context = "\n\n".join(
        [
            f"Source: {item['source']}\n{item['content']}"
            for item in results
        ]
    )

    llm = ChatOpenAI(
        model="gpt-6.2-sol",
        api_key=os.getenv("OPENAI_API_KEY"),
    )

    response = llm.invoke([
        (
            "system",
            "You are a business data assistant. "
            "Answer questions using only the supplied context. "
            "If the answer is not present in the context, "
            "say you do not have enough information. "
            "Do not invent facts."
        ),
        (
            "human",
            f"Context:\n{context}\n\nQuestion: {question}"
        ),
    ])

    return {
        "answer": response.content,
        "sources": list({
            item["source"] for item in results
        }),
    }