from app.services.erp_api_client import (
    check_erp_connection,
    get_invoice,
    get_payment,
    get_supplier
)


print("\n--- ERP CONNECTION TEST ---")

try:
    result = check_erp_connection()
    print("ERP Backend:", result)

    print("\n--- INVOICE API TEST ---")
    print(get_invoice("INV10025"))

    print("\n--- PAYMENT API TEST ---")
    print(get_payment("PAY10025"))

    print("\n--- SUPPLIER API TEST ---")
    print(get_supplier("ABC"))

except RuntimeError as error:
    print("ERROR:", error)