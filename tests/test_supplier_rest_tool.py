
from app.tools.supplier_tool import supplier_lookup

print("\n--- SUPPLIER REST TOOL TEST ---")

print("\nTest 1: Existing supplier")
print(supplier_lookup("ABC"))

print("\nTest 2: Non-existing supplier")
print(supplier_lookup("UNKNOWN"))

print("\nTest 3: Missing supplier ID")
print(supplier_lookup(""))
