
from app.tools.payment_tool import payment_lookup

print("\n--- PAYMENT REST TOOL TEST ---")

print("\nTest 1: Existing payment")
print(payment_lookup("PAY10025"))

print("\nTest 2: Non-existing payment")
print(payment_lookup("PAY99999"))

print("\nTest 3: Missing payment number")
print(payment_lookup(""))
