import frappe


def execute(filters=None):
	filters = filters or {}

	columns = [
		{"label": "Taxpayer", "fieldname": "taxpayer", "fieldtype": "Link", "options": "Taxpayer", "width": 180},
		{"label": "Tax Year", "fieldname": "tax_year", "fieldtype": "Link", "options": "Tax Year", "width": 90},
		{"label": "Vouchers", "fieldname": "voucher_count", "fieldtype": "Int", "width": 90},
		{"label": "Total Gross", "fieldname": "total_gross", "fieldtype": "Currency", "width": 140},
		{"label": "Total Tax Withheld", "fieldname": "total_tax", "fieldtype": "Currency", "width": 150},
		{"label": "Total Net Paid", "fieldname": "total_net", "fieldtype": "Currency", "width": 140},
	]

	conditions = {}
	if filters.get("taxpayer"):
		conditions["taxpayer"] = filters["taxpayer"]
	if filters.get("tax_year"):
		conditions["tax_year"] = filters["tax_year"]

	data = frappe.get_list(
		"Payment WHT Voucher",
		filters=conditions,
		group_by="taxpayer, tax_year",
		fields=[
			"taxpayer",
			"tax_year",
			"count(name) as voucher_count",
			"sum(gross_amount) as total_gross",
			"sum(tax_to_withhold) as total_tax",
			"sum(net_payable) as total_net",
		],
		order_by="tax_year desc, taxpayer asc",
	)

	return columns, data
