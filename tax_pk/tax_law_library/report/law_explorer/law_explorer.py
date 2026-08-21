import frappe
from frappe.utils import getdate, nowdate

from tax_pk.law_engine import get_effective_record


def execute(filters=None):
	filters = filters or {}

	columns = [
		{"label": "Record Type", "fieldname": "record_type", "fieldtype": "Data", "width": 180},
		{"label": "Record", "fieldname": "record", "fieldtype": "Data", "width": 220},
		{"label": "Detail", "fieldname": "detail", "fieldtype": "Data", "width": 420},
	]

	section = filters.get("section")
	as_of_date = filters.get("as_of_date") or nowdate()

	if not section:
		return columns, []

	data = []

	provision = get_effective_record("Section Provision Version", {"section": section}, as_of_date)
	if provision:
		data.append(
			{
				"record_type": "Section Provision Version",
				"record": provision.name,
				"detail": provision.summary or (provision.provision_text or "")[:200] or "(no text recorded)",
			}
		)
	else:
		data.append(
			{
				"record_type": "Section Provision Version",
				"record": "-",
				"detail": "No provision version found as of this date - not yet populated for this section/period.",
			}
		)

	wht_rows = frappe.get_all(
		"Withholding Tax Rate",
		filters={"section": section},
		fields=[
			"name",
			"payment_nature",
			"recipient_category",
			"filer_status",
			"effective_from",
			"effective_to",
			"rate_percent",
			"tax_treatment",
		],
	)
	matched = False
	for row in wht_rows:
		if getdate(row.effective_from) <= getdate(as_of_date) and (
			not row.effective_to or getdate(row.effective_to) >= getdate(as_of_date)
		):
			matched = True
			data.append(
				{
					"record_type": "Withholding Tax Rate",
					"record": row.name,
					"detail": (
						f"{row.payment_nature} | {row.recipient_category}/{row.filer_status} | "
						f"{row.rate_percent}% | {row.tax_treatment}"
					),
				}
			)
	if not matched:
		data.append(
			{
				"record_type": "Withholding Tax Rate",
				"record": "-",
				"detail": "No withholding rate found as of this date for this section.",
			}
		)

	return columns, data
