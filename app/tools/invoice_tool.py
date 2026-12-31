
from app.services.erp_api_client import get_invoice


def invoice_lookup(invoice_id: str) -> dict:
    """
    Retrieve invoice details from the ERP REST API.
    """

    if not invoice_id:
        return {
            "success": False,
            "message": "Invoice ID is required"
        }

    try:
        invoice = get_invoice(invoice_id)

        if not invoice:
            return {
                "success": False,
                "message": f"Invoice {invoice_id} not found"
            }

        return {
            "success": True,
            "data": invoice
        }

    except RuntimeError as error:
        return {
            "success": False,
            "message": str(error)
        }
