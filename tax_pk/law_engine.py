"""Date-based resolution of versioned law/rate records.

Every law-derived fact in this app (a section's operative text, a withholding
rate, a slab, an exemption, a penalty ...) is stored as a record carrying
``effective_from`` and ``effective_to`` (nullable = still in force). Rather
than each doctype re-implementing "what applied on date X", every one of
them is resolved through the single helper below, so a transaction dated any
day between 1 Jul 2018 and 30 Jun 2027 gets the treatment that actually
applied on that day.
"""

import frappe
from frappe.utils import getdate


def get_effective_record(doctype: str, filters: dict, as_of_date, order_by_desc="effective_from"):
	"""Return the single record of `doctype` whose [effective_from, effective_to]
	window contains `as_of_date`, or None if nothing was in force that day.

	`filters` should narrow to the identity of the thing being looked up
	(e.g. {"section": "153", "payment_nature": "Goods", "filer_status": "Filer"})
	-- effective_from/effective_to are added automatically.

	If more than one record's window contains the date (shouldn't happen if
	each doctype's validate() enforces non-overlapping windows per identity),
	the one with the latest effective_from wins.
	"""
	as_of_date = getdate(as_of_date)

	date_filters = dict(filters)
	date_filters["effective_from"] = ["<=", as_of_date]

	candidates = frappe.get_all(
		doctype,
		filters=date_filters,
		fields=["name", "effective_from", "effective_to"],
		order_by=f"{order_by_desc} desc",
	)

	for row in candidates:
		if row.effective_to is None or getdate(row.effective_to) >= as_of_date:
			return frappe.get_doc(doctype, row.name)

	return None


def assert_no_overlap(doctype: str, doc, identity_fields: list[str]):
	"""Call from a doctype's validate() to reject overlapping effective windows
	for the same identity (e.g. same section + payment_nature + filer_status).
	"""
	filters = {f: doc.get(f) for f in identity_fields}
	filters["name"] = ["!=", doc.name or ""]

	others = frappe.get_all(doctype, filters=filters, fields=["name", "effective_from", "effective_to"])

	new_from = getdate(doc.effective_from)
	new_to = getdate(doc.effective_to) if doc.effective_to else None

	for row in others:
		existing_from = getdate(row.effective_from)
		existing_to = getdate(row.effective_to) if row.effective_to else None

		starts_before_existing_ends = existing_to is None or new_from <= existing_to
		ends_after_existing_starts = new_to is None or new_to >= existing_from

		if starts_before_existing_ends and ends_after_existing_starts:
			frappe.throw(
				frappe.msgprint(
					f"Effective period overlaps with {row.name} "
					f"({row.effective_from} to {row.effective_to or 'present'})",
					raise_exception=True,
				)
			)


@frappe.whitelist()
def get_wht_rate(
	section: str,
	as_of_date,
	payment_nature: str | None = None,
	filer_status: str | None = None,
	recipient_category: str | None = None,
):
	"""Whitelisted lookup used by the client/consultant UI: what withholding
	rate applied to a given section/payment nature/recipient category/filer
	status on a given date.

	`recipient_category` falls back to "All" if no exact match is found for
	the specific category, since many Withholding Tax Rate rows are filed
	under "All" when the source doesn't distinguish by recipient type.
	"""
	filters = {"section": section}
	if payment_nature:
		filters["payment_nature"] = payment_nature
	if filer_status:
		filters["filer_status"] = filer_status

	if recipient_category:
		doc = get_effective_record("Withholding Tax Rate", {**filters, "recipient_category": recipient_category}, as_of_date)
		if doc:
			return doc.as_dict()
		doc = get_effective_record("Withholding Tax Rate", {**filters, "recipient_category": "All"}, as_of_date)
		return doc.as_dict() if doc else None

	doc = get_effective_record("Withholding Tax Rate", filters, as_of_date)
	return doc.as_dict() if doc else None


@frappe.whitelist()
def get_section_provision(section: str, as_of_date):
	"""What text/treatment of a section was in force on a given date."""
	doc = get_effective_record("Section Provision Version", {"section": section}, as_of_date)
	return doc.as_dict() if doc else None


@frappe.whitelist()
def get_slab(taxpayer_category: str, as_of_date):
	"""Progressive slab table (Tax Rate Slab) in force for a taxpayer category on a date."""
	doc = get_effective_record("Tax Rate Slab", {"taxpayer_category": taxpayer_category}, as_of_date)
	return doc.as_dict() if doc else None


def get_tax_year_for_date(as_of_date):
	"""Pakistani Normal Tax Year containing `as_of_date` (1 Jul-30 Jun,
	named by the calendar year in which it ends)."""
	as_of_date = getdate(as_of_date)
	return frappe.db.get_value(
		"Tax Year",
		{"start_date": ["<=", as_of_date], "end_date": [">=", as_of_date], "year_type": "Normal"},
		"name",
	)
