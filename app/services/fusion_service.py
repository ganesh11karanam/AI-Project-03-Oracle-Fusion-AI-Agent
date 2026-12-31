# Mock Oracle Fusion invoice data

INVOICES = {

    "INV10025": {
        "invoice_number": "INV10025",
        "supplier": "ABC Technologies",
        "amount": 125000,
        "currency": "INR",
        "status": "Unpaid",
        "due_date": "2026-12-15"
    },

    "INV10026": {
        "invoice_number": "INV10026",
        "supplier": "XYZ Solutions",
        "amount": 85000,
        "currency": "INR",
        "status": "Paid",
        "due_date": "2026-12-20"
    }

}


def get_invoice(invoice_id: str):

    return INVOICES.get(invoice_id.upper())