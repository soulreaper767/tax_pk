import frappe
from frappe.utils import flt, getdate, nowdate


def execute(filters=None):
	filters = filters or {}

	columns = [
		{"label": "Section", "fieldname": "section", "fieldtype": "Link", "options": "Income Tax Section", "width": 90},
		{"label": "Payment Nature", "fieldname": "payment_nature", "fieldtype": "Link", "options": "Payment Nature", "width": 260},
		{"label": "Recipient Category", "fieldname": "recipient_category", "fieldtype": "Data", "width": 140},
		{"label": "Filer Status", "fieldname": "filer_status", "fieldtype": "Data", "width": 100},
		{"label": "Rate %", "fieldname": "rate_percent", "fieldtype": "Percent", "width": 90},
		{"label": "Treatment", "fieldname": "tax_treatment", "fieldtype": "Data", "width": 170},
		{"label": "Computed Tax", "fieldname": "computed_tax", "fieldtype": "Currency", "width": 130},
		{"label": "Effective From", "fieldname": "effective_from", "fieldtype": "Date", "width": 100},
		{"label": "Effective To", "fieldname": "effective_to", "fieldtype": "Date", "width": 100},
		{"label": "Remarks", "fieldname": "remarks", "fieldtype": "Data", "width": 260},
	]

	as_of_date = getdate(filters.get("as_of_date") or nowdate())

	conditions = {}
	for key in ("section", "payment_nature", "recipient_category", "filer_status"):
		if filters.get(key):
			conditions[key] = filters[key]

	rows = frappe.get_all(
		"Withholding Tax Rate",
		filters=conditions,
		fields=[
			"section",
			"payment_nature",
			"recipient_category",
			"filer_status",
			"rate_percent",
			"tax_treatment",
			"effective_from",
			"effective_to",
			"remarks",
		],
		order_by="section asc, effective_from desc",
	)

	gross_amount = flt(filters.get("gross_amount") or 0)
	data = []
	for r in rows:
		if getdate(r.effective_from) > as_of_date:
			continue
		if r.effective_to and getdate(r.effective_to) < as_of_date:
			continue
		r["computed_tax"] = gross_amount * flt(r.rate_percent) / 100 if gross_amount else None
		data.append(r)

	return columns, data
