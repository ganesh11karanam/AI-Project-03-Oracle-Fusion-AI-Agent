
from fastapi import APIRouter, HTTPException

from fusion_backend.database import get_connection

router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


# GET ALL PAYMENTS
@router.get("/")
def get_all_payments():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM payments")

    records = cursor.fetchall()
    connection.close()

    return {
        "success": True,
        "count": len(records),
        "data": [dict(record) for record in records]
    }


# GET PAYMENTS BY STATUS
@router.get("/status/{status}")
def get_payments_by_status(status: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM payments WHERE LOWER(status) = LOWER(?)",
        (status,)
    )

    records = cursor.fetchall()
    connection.close()

    return {
        "success": True,
        "count": len(records),
        "data": [dict(record) for record in records]
    }


# GET PAYMENT BY NUMBER
@router.get("/{payment_number}")
def get_payment(payment_number: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM payments WHERE payment_number = ?",
        (payment_number.upper(),)
    )

    record = cursor.fetchone()
    connection.close()

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"Payment {payment_number} not found"
        )

    return {
        "success": True,
        "data": dict(record)
    }
