app_name = "tax_pk"
app_title = "Pakistan Income Tax"
app_publisher = "Tax PK"
app_description = "Practice-management app for Pakistani income tax consultants: client profiling, a date-versioned law/rate engine, and tax workings/returns."
app_email = "jwabdms@gmail.com"
app_license = "mit"
app_version = "0.1.0"

# Fixtures exported/imported on migrate (Workspace, Roles, and the
# tax_pk_-prefixed Custom Fields this app adds to Supplier/Customer/
# Purchase Invoice/Sales Invoice/Payment Entry for the ERPNext integration)
fixtures = [
	{"dt": "Workspace", "filters": [["name", "in", ["Pakistan Income Tax"]]]},
	{"dt": "Role", "filters": [["name", "in", ["Tax Consultant", "Tax Manager"]]]},
	{"dt": "Custom Field", "filters": [["fieldname", "like", "tax_pk_%"]]},
]

# Runs once when the app is installed on a site: seeds Tax Years, Finance Act
# headers, Industry Sectors, Payment Natures, and the worked-example TY2026
# rate data.
after_install = "tax_pk.setup.install.after_install"

# Auto-resolve the applicable withholding tax rate (from tax_pk's own
# date-versioned Withholding Tax Rate data) directly on ERPNext's native
# transactional doctypes, using the Pakistan-specific custom fields added
# to Supplier/Customer above. Purely informational - never blocks saving
# even if the app or the fields aren't fully set up.
doc_events = {
	"Purchase Invoice": {"validate": "tax_pk.erpnext_integration.purchase_invoice_validate"},
	"Sales Invoice": {"validate": "tax_pk.erpnext_integration.sales_invoice_validate"},
	"Payment Entry": {"validate": "tax_pk.erpnext_integration.payment_entry_validate"},
}
