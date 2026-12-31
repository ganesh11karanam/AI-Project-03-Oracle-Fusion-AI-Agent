
from fastapi import APIRouter, HTTPException

from fusion_backend.database import get_connection


router = APIRouter(
    prefix="/suppliers",
    tags=["Suppliers"]
)


# -----------------------------------------
# GET ALL SUPPLIERS
# -----------------------------------------

@router.get("/")
def get_all_suppliers():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM suppliers")

    records = cursor.fetchall()
    connection.close()

    return {
        "success": True,
        "count": len(records),
        "data": [dict(record) for record in records]
    }


# -----------------------------------------
# GET SUPPLIERS BY STATUS
# -----------------------------------------

@router.get("/status/{status}")
def get_suppliers_by_status(status: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM suppliers WHERE LOWER(status) = LOWER(?)",
        (status,)
    )

    records = cursor.fetchall()
    connection.close()

    return {
        "success": True,
        "count": len(records),
        "data": [dict(record) for record in records]
    }


# -----------------------------------------
# GET SUPPLIER BY ID OR SUPPLIER NUMBER
# -----------------------------------------

@router.get("/{supplier_id}")
def get_supplier(supplier_id: str):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM suppliers
        WHERE UPPER(supplier_id) = UPPER(?)
           OR UPPER(supplier_number) = UPPER(?)
        """,
        (supplier_id, supplier_id)
    )

    record = cursor.fetchone()
    connection.close()

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"Supplier {supplier_id} not found"
        )

    return {
        "success": True,
        "data": dict(record)
    }
