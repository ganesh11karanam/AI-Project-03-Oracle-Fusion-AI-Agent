from app.services.erp_api_client import get_payment


def payment_lookup(payment_number: str) -> dict:

    if not payment_number or not payment_number.strip():
        return {
            "success": False,
            "message": "Payment number is required"
        }

    try:
        payment = get_payment(payment_number.strip())

        if not payment:
            return {
                "success": False,
                "message": f"Payment {payment_number} not found"
            }

        return {
            "success": True,
            "data": payment
        }

    except RuntimeError as error:
        return {
            "success": False,
            "message": str(error)
        }