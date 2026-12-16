
from app.services.query_router import classify_question

questions = [
    "What is our order cancellation policy?",
    "Who are our top 5 customers by revenue?",
    "Explain our order policy and show how many orders are pending.",
]

for question in questions:
    result = classify_question(question)

    print(f"\nQuestion: {question}")
    print(f"Route: {result}")
