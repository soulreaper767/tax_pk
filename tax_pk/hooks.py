app_name = "tax_pk"
app_title = "Pakistan Income Tax"
app_publisher = "Tax PK"
app_description = "Practice-management app for Pakistani income tax consultants: client profiling, a date-versioned law/rate engine, and tax workings/returns."
app_email = "jwabdms@gmail.com"
app_license = "mit"
app_version = "0.1.0"

# Shows the app on Frappe v16's Desk apps/app-switcher screen.
# https://docs.frappe.io/framework/user/en/apps-page
add_to_apps_screen = [
	{
		"name": "tax_pk",
		"logo": "/assets/tax_pk/logo.png",
		"title": app_title,
		"route": "/app/pakistan-income-tax",
		"has_permission": "tax_pk.setup.install.has_app_permission",
	}
]

# Fixtures exported/imported on migrate. NOT used for Workspace - on this
# Frappe version (v16.31.0), a fixture-supplied Workspace on a custom
# app's own module was found to be silently deleted by bench migrate's
# orphan-workspace cleanup every time. The Workspace tree is instead built
# programmatically (see setup/workspace.py), the same pattern already
# proven to survive migrate in this environment (mirrors ca_firm's own
# setup/workspace.py).
fixtures = [
	{"dt": "Role", "filters": [["name", "in", ["Tax Consultant", "Tax Manager"]]]},
	{"dt": "Custom Field", "filters": [["fieldname", "like", "tax_pk_%"]]},
]

# Runs once when the app is installed on a site: seeds Tax Years, Finance Act
# headers, Industry Sectors, Payment Natures, the worked-example TY2026 rate
# data, and builds the Workspace tree.
after_install = "tax_pk.setup.install.after_install"

# Rebuilds the Workspace tree on every migrate, not just on install - it was
# found to be dropped by migrate's own orphan-workspace cleanup, so it must
# be recreated every time rather than relying on it persisting once created.
after_migrate = "tax_pk.setup.workspace.create_workspace"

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
