
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pathlib import Path
import os

BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")


def classify_question(question: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured")

    llm = ChatOpenAI(
        model="gpt-6.2-sol",
        api_key=api_key,
    )

    response = llm.invoke([
        (
            "system",
            """
            You are a query classifier for a business data assistant.

            Classify the user's question into exactly one category:

            RAG:
            Questions about business policies, documentation,
            procedures, definitions, and explanations.

            SQL:
            Questions requiring structured database information,
            calculations, counts, aggregations, or customer/order data.

            BOTH:
            Questions requiring both business documents and database data.

            Return only one word: RAG, SQL, or BOTH.
            """
        ),
        ("human", question),
    ])

    classification = response.content.strip().upper()

    if classification not in {"RAG", "SQL", "BOTH"}:
        raise ValueError(
            f"Unexpected classification: {classification}"
        )

    return classification
