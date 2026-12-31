
from fastapi import APIRouter, HTTPException

from fusion_backend.database import get_connection

router = APIRouter(
    prefix="/invoices",
    tags=["Invoices"]
)


# -----------------------------------------
# GET ALL INVOICES
# -----------------------------------------

@router.get("/")
def get_all_invoices():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM invoices")

    records = cursor.fetchall()

    connection.close()

    return {
        "success": True,
        "count": len(records),
        "data": [dict(record) for record in records]
    }


# -----------------------------------------
# GET INVOICE BY NUMBER
# -----------------------------------------

@router.get("/{invoice_number}")
def get_invoice(invoice_number: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM invoices WHERE invoice_number = ?",
        (invoice_number.upper(),)
    )

    record = cursor.fetchone()

    connection.close()

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"Invoice {invoice_number} not found"
        )

    return {
        "success": True,
        "data": dict(record)
    }


# -----------------------------------------
# GET INVOICES BY STATUS
# -----------------------------------------

@router.get("/status/{status}")
def get_invoices_by_status(status: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM invoices WHERE LOWER(status) = LOWER(?)",
        (status,)
    )

    records = cursor.fetchall()

    connection.close()

    return {
        "success": True,
        "count": len(records),
        "data": [dict(record) for record in records]
    }
