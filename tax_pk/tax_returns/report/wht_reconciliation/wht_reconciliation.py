import frappe
from frappe.utils import flt


def execute(filters=None):
	filters = filters or {}

	columns = [
		{"label": "Taxpayer", "fieldname": "taxpayer", "fieldtype": "Link", "options": "Taxpayer", "width": 180},
		{"label": "Tax Year", "fieldname": "tax_year", "fieldtype": "Link", "options": "Tax Year", "width": 90},
		{"label": "WHT per Deduction Records", "fieldname": "wht_per_deductions", "fieldtype": "Currency", "width": 180},
		{"label": "WHT per Return Summary", "fieldname": "wht_per_return", "fieldtype": "Currency", "width": 170},
		{"label": "Difference", "fieldname": "difference", "fieldtype": "Currency", "width": 120},
	]

	conditions = {}
	if filters.get("taxpayer"):
		conditions["taxpayer"] = filters["taxpayer"]
	if filters.get("tax_year"):
		conditions["tax_year"] = filters["tax_year"]

	grouped = frappe.get_list(
		"Withholding Tax Deduction",
		filters=conditions,
		group_by="taxpayer, tax_year",
		fields=["taxpayer", "tax_year", "sum(tax_deducted) as wht_deducted"],
	)

	data = []
	for row in grouped:
		return_total = (
			frappe.db.sql(
				"""
			select sum(r.total_tax_deducted)
			from `tabReturn WHT Row` r
			inner join `tabIncome Tax Return` itr on r.parent = itr.name
			where itr.taxpayer=%s and itr.tax_year=%s
			""",
				(row.taxpayer, row.tax_year),
			)[0][0]
			or 0
		)
		data.append(
			{
				"taxpayer": row.taxpayer,
				"tax_year": row.tax_year,
				"wht_per_deductions": flt(row.wht_deducted),
				"wht_per_return": flt(return_total),
				"difference": flt(row.wht_deducted) - flt(return_total),
			}
		)

	return columns, data
