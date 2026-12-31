from app.tools.invoice_tool import invoice_lookup
from app.tools.payment_tool import payment_lookup
from app.tools.supplier_tool import supplier_lookup


def route_tool(decision):

    """
    Routes agent decisions to the appropriate business tool.
    """

    intent = decision.get("intent")
    entity_id = decision.get("entity_id")

    # Invoice lookup
    if intent == "invoice_lookup":

        if not entity_id:
            return {
                "success": False,
                "message": "Invoice number is missing."
            }

        return invoice_lookup(entity_id)

    # Payment lookup
    elif intent == "payment_lookup":

        if not entity_id:
            return {
                "success": False,
                "message": "Payment number is missing."
            }

        return payment_lookup(entity_id)

    # Supplier lookup
    elif intent == "supplier_lookup":

        if not entity_id:
            return {
                "success": False,
                "message": "Supplier ID is missing."
            }

        return supplier_lookup(entity_id)

    # General questions
    elif intent == "general_question":

        return {
            "success": True,
            "type": "general_question",
            "message": "This question should be handled by the LLM."
        }

    else:

        return {
            "success": False,
            "message": "Unsupported agent intent."
        }
