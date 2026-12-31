from app.services.erp_api_client import get_supplier


def supplier_lookup(supplier_id: str) -> dict:
    if not supplier_id or not supplier_id.strip():
        return {
            "success": False,
            "message": "Supplier ID is required"
        }

    try:
        supplier = get_supplier(supplier_id.strip())

        if not supplier:
            return {
                "success": False,
                "message": f"Supplier {supplier_id} not found"
            }

        return {
            "success": True,
            "data": supplier
        }

    except RuntimeError as error:
        return {
            "success": False,
            "message": str(error)
        }