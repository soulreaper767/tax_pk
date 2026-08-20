app_name = "tax_pk"
app_title = "Pakistan Income Tax"
app_publisher = "Tax PK"
app_description = "Practice-management app for Pakistani income tax consultants: client profiling, a date-versioned law/rate engine, and tax workings/returns."
app_email = "jwabdms@gmail.com"
app_license = "mit"
app_version = "0.1.0"

# Fixtures exported/imported on migrate (Workspace, and any roles this app owns)
fixtures = [
	{"dt": "Workspace", "filters": [["name", "in", ["Tax Practice"]]]},
	{"dt": "Role", "filters": [["name", "in", ["Tax Consultant", "Tax Manager"]]]},
]

# Runs once when the app is installed on a site: seeds Tax Years, Finance Act
# headers, Industry Sectors, and the worked-example TY2026 rate data.
after_install = "tax_pk.setup.install.after_install"
