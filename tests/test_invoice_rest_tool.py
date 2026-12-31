
from app.tools.invoice_tool import invoice_lookup

print("\n--- INVOICE REST TOOL TEST ---")

# Test 1: Existing invoice
print("\nTest 1: Existing invoice")
result = invoice_lookup("INV10025")
print(result)

# Test 2: Non-existing invoice
print("\nTest 2: Non-existing invoice")
result = invoice_lookup("INV99999")
print(result)

# Test 3: Missing invoice ID
print("\nTest 3: Missing invoice ID")
result = invoice_lookup("")
print(result)
