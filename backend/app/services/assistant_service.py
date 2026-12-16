
from app.services.query_router import classify_question
from app.services.rag_service import generate_rag_answer
from app.services.text_to_sql_service import answer_sql_question
from langchain_openai import ChatOpenAI


def answer_question(question: str):
    route = classify_question(question)

    if route == "RAG":
        result = generate_rag_answer(question)

        return {
            "route": route,
            "answer": result["answer"],
            "sources": result["sources"],
        }

    if route == "SQL":
        result = answer_sql_question(question)

        if result["unsupported"]:
            return {
                "route": route,
                "answer": result["answer"],
                "generated_sql": None,
                "data": [],
            }

        sql_answer = generate_sql_answer(
            question=question,
            database_data=result["data"],
        )

        return {
            "route": route,
            "answer": sql_answer,
            "generated_sql": result["generated_sql"],
            "data": result["data"],
        }


    if route == "BOTH":
        rag_result = generate_rag_answer(question)
        sql_result = answer_sql_question(question)

        if sql_result["unsupported"]:
            return {
                "route": route,
                "answer": (
                    rag_result["answer"]
                    + "\n\n"
                    + sql_result["answer"]
                ),
                "sources": rag_result["sources"],
                "generated_sql": None,
                "data": [],
            }

        combined_answer = generate_combined_answer(
            question=question,
            rag_answer=rag_result["answer"],
            database_data=sql_result["data"],
        )

        return {
            "route": route,
            "answer": combined_answer,
            "sources": rag_result["sources"],
            "generated_sql": sql_result["generated_sql"],
            "data": sql_result["data"],
        }

    raise ValueError(f"Unsupported route: {route}")


def generate_combined_answer(question: str, rag_answer: str, database_data: list):
    llm = ChatOpenAI(model="gpt-6.2-sol")

    response = llm.invoke([
        (
            "system",
            """
            You are a business data assistant.

            Create one clear, concise answer using the supplied information.

            Rules:
            - Use the RAG answer for business policies and explanations.
            - Use database results for current counts, revenue, customer,
            product, and order information.
            - Database results are authoritative for database questions.
            - Never say information is unavailable if it exists in database results.
            - Do not contradict the supplied database results.
            - Do not invent facts or policies.
            - If information is genuinely missing, say so.
            - Return only the final answer in natural language.
            """
        ),
        (
            "human",
            f"""
            User question:
            {question}

            Information from business documents:
            {rag_answer}

            Actual database results:
            {database_data}
            """
        ),
    ])

    return response.content.strip()


def generate_sql_answer(question: str, database_data: list):
    llm = ChatOpenAI(model="gpt-6.2-sol")

    response = llm.invoke([
        (
            "system",
            """
You are a business data assistant.

Answer the user's question clearly and concisely
using only the supplied database results.

Rules:
- Treat database results as the source of truth.
- Include relevant names, counts, dates, and monetary values.
- Do not invent information.
- If the results are empty, clearly say that no matching records were found.
- Do not mention SQL or database execution.
- Return only the natural-language answer.
- All monetary values in this business database are in EUR (€).
  Always use € when presenting monetary amounts. Never use $.
"""
        ),
        (
            "human",
            f"""
User question:
{question}

Database results:
{database_data}
"""
        ),
    ])

    return response.content.strip()
