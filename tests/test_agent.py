from app.agent import identify_intent


questions = [
    "Check invoice INV10025",

    "What is the payment status of PAY10025?",

    "Get supplier ABC details",

    "Explain Oracle Fusion ERP"
]


for question in questions:

    print("\nUSER QUESTION:")
    print(question)

    try:

        result = identify_intent(question)

        print("\nAGENT DECISION:")
        print(result)

    except Exception as error:

        print("\nAGENT ERROR:")
        print(error)

    print("-" * 60)