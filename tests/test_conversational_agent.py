from app.agent import process_question

questions = [
    "Check invoice INV10025",
    "What is the payment status of PAY10025?",
    "Get supplier ABC details",
    "Explain Oracle Fusion ERP"
]

for question in questions:

    print("\nUSER QUESTION:")
    print(question)

    result = process_question(question)

    print("\nAGENT RESPONSE:")
    print(result)

    print("-" * 60)