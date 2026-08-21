"""Flags entries across the app's transactional doctypes where no law/rate
record could be resolved as of the entry's own date - either a genuine
data gap (rate data not populated yet for that section/period) or an
entry that needs a second look (wrong section, wrong date, etc).
"""

import frappe


def execute(filters=None):
	filters = filters or {}

	columns = [
		{"label": "Source Doctype", "fieldname": "source_doctype", "fieldtype": "Data", "width": 190},
		{"label": "Record", "fieldname": "record", "fieldtype": "Dynamic Link", "options": "source_doctype", "width": 160},
		{"label": "Taxpayer", "fieldname": "taxpayer", "fieldtype": "Link", "options": "Taxpayer", "width": 160},
		{"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 100},
		{"label": "Section", "fieldname": "section", "fieldtype": "Link", "options": "Income Tax Section", "width": 90},
		{"label": "Issue", "fieldname": "issue", "fieldtype": "Data", "width": 360},
	]

	taxpayer_filter = {"taxpayer": filters["taxpayer"]} if filters.get("taxpayer") else {}
	data = []

	for row in frappe.get_all(
		"Income Entry",
		filters={**taxpayer_filter, "applicable_section": ["is", "set"]},
		fields=["name", "taxpayer", "transaction_date", "applicable_section", "resolved_provision"],
	):
		if not row.resolved_provision:
			data.append(
				{
					"source_doctype": "Income Entry",
					"record": row.name,
					"taxpayer": row.taxpayer,
					"date": row.transaction_date,
					"section": row.applicable_section,
					"issue": "No Section Provision Version found as of this date - law text not yet populated for this section/period.",
				}
			)

	for row in frappe.get_all(
		"Withholding Tax Deduction",
		filters=taxpayer_filter,
		fields=["name", "taxpayer", "transaction_date", "section", "expected_rate_percent"],
	):
		if row.expected_rate_percent is None:
			data.append(
				{
					"source_doctype": "Withholding Tax Deduction",
					"record": row.name,
					"taxpayer": row.taxpayer,
					"date": row.transaction_date,
					"section": row.section,
					"issue": "No Withholding Tax Rate found as of this date - rate data not yet populated for this section/period.",
				}
			)

	for row in frappe.get_all(
		"Payment WHT Voucher",
		filters=taxpayer_filter,
		fields=["name", "taxpayer", "payment_date", "section", "resolved_rate_percent"],
	):
		if row.resolved_rate_percent is None:
			data.append(
				{
					"source_doctype": "Payment WHT Voucher",
					"record": row.name,
					"taxpayer": row.taxpayer,
					"date": row.payment_date,
					"section": row.section,
					"issue": "No Withholding Tax Rate found as of this date - rate data not yet populated for this section/period.",
				}
			)

	return columns, data
