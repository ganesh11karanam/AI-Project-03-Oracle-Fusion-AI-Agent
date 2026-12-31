from app.agent import identify_intent
from app.tools.tool_router import route_tool


questions = [
    "Check invoice INV10025",
    "What is the payment status of PAY10025?",
    "Get supplier ABC details",
    "Explain Oracle Fusion ERP"
]


for question in questions:

    print("\nUSER QUESTION:")
    print(question)

    # Step 1: Agent identifies intent
    decision = identify_intent(question)

    print("\nAGENT DECISION:")
    print(decision)

    # Step 2: Tool router selects appropriate tool
    result = route_tool(decision)

    print("\nTOOL RESULT:")
    print(result)

    print("-" * 60)