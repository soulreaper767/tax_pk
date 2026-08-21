import frappe
from frappe.utils import getdate, nowdate


def execute(filters=None):
	filters = filters or {}

	columns = [
		{"label": "Taxpayer", "fieldname": "taxpayer", "fieldtype": "Link", "options": "Taxpayer", "width": 180},
		{"label": "Tax Year", "fieldname": "tax_year", "fieldtype": "Link", "options": "Tax Year", "width": 90},
		{"label": "Filing Status", "fieldname": "filing_status", "fieldtype": "Data", "width": 110},
		{"label": "Due Date", "fieldname": "due_date", "fieldtype": "Date", "width": 100},
		{"label": "Filing Date", "fieldname": "filing_date", "fieldtype": "Date", "width": 100},
		{"label": "Overdue", "fieldname": "overdue", "fieldtype": "Data", "width": 90},
	]

	conditions = {}
	if filters.get("taxpayer"):
		conditions["taxpayer"] = filters["taxpayer"]
	if filters.get("tax_year"):
		conditions["tax_year"] = filters["tax_year"]

	returns = frappe.get_all(
		"Income Tax Return", filters=conditions, fields=["name", "taxpayer", "tax_year", "filing_status", "filing_date"]
	)

	today = getdate(nowdate())
	data = []
	for r in returns:
		taxpayer_type = frappe.db.get_value("Taxpayer", r.taxpayer, "taxpayer_type")
		compliance_type = (
			"Annual Income Tax Return - Company"
			if taxpayer_type == "Company"
			else "Annual Income Tax Return - Individual/AOP"
		)
		due = frappe.db.get_value(
			"Statutory Due Date",
			{"compliance_type": compliance_type, "tax_year": r.tax_year},
			["due_date", "extended_due_date"],
		)
		due_date = (due[1] or due[0]) if due else None

		overdue = ""
		if due_date:
			if r.filing_date:
				overdue = "Yes" if getdate(r.filing_date) > getdate(due_date) else "No"
			else:
				overdue = "Yes" if today > getdate(due_date) else "Pending"

		data.append(
			{
				"taxpayer": r.taxpayer,
				"tax_year": r.tax_year,
				"filing_status": r.filing_status,
				"due_date": due_date,
				"filing_date": r.filing_date,
				"overdue": overdue,
			}
		)

	return columns, data
