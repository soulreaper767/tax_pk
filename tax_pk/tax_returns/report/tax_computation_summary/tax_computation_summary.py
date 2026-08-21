import frappe


def execute(filters=None):
	filters = filters or {}

	columns = [
		{"label": "Taxpayer", "fieldname": "taxpayer", "fieldtype": "Link", "options": "Taxpayer", "width": 180},
		{"label": "Tax Year", "fieldname": "tax_year", "fieldtype": "Link", "options": "Tax Year", "width": 90},
		{"label": "Filing Status", "fieldname": "filing_status", "fieldtype": "Data", "width": 110},
		{"label": "Taxable Income", "fieldname": "total_taxable_income", "fieldtype": "Currency", "width": 140},
		{"label": "Applicable Tax", "fieldname": "applicable_tax_amount", "fieldtype": "Currency", "width": 130},
		{"label": "Super Tax", "fieldname": "super_tax_amount", "fieldtype": "Currency", "width": 110},
		{"label": "Tax Credits", "fieldname": "total_tax_credits", "fieldtype": "Currency", "width": 110},
		{
			"label": "Net Payable / (Refundable)",
			"fieldname": "net_tax_payable_or_refundable",
			"fieldtype": "Currency",
			"width": 170,
		},
		{"label": "Last Computed", "fieldname": "computed_on", "fieldtype": "Datetime", "width": 160},
	]

	conditions = {}
	if filters.get("taxpayer"):
		conditions["taxpayer"] = filters["taxpayer"]
	if filters.get("tax_year"):
		conditions["tax_year"] = filters["tax_year"]

	data = frappe.get_all(
		"Income Tax Return",
		filters=conditions,
		fields=[
			"taxpayer",
			"tax_year",
			"filing_status",
			"total_taxable_income",
			"applicable_tax_amount",
			"super_tax_amount",
			"total_tax_credits",
			"net_tax_payable_or_refundable",
			"computed_on",
		],
		order_by="tax_year desc, taxpayer asc",
	)

	return columns, data
