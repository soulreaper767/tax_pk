"""Hooks into ERPNext's native transactional doctypes (Supplier/Customer
already carry the Pakistan-specific custom fields defined in
fixtures/custom_field.json). This module auto-resolves the applicable
withholding tax rate/treatment/amount as of the document's posting date,
using tax_pk's own date-versioned Withholding Tax Rate data - it does not
touch ERPNext's native Tax Withholding Category / apply_tds mechanism,
it's a parallel, informational computation surfaced directly on the
document so a bookkeeper sees the correct section/rate without leaving
Purchase Invoice/Sales Invoice/Payment Entry.

Wired via hooks.py `doc_events`. Silently does nothing if the app isn't
installed alongside ERPNext, or if the relevant custom fields haven't
been filled in yet - never blocks saving a transaction over missing tax
reference data.
"""

import frappe
from frappe.utils import flt

from tax_pk.law_engine import get_wht_rate

RECIPIENT_CATEGORY_MAP = {
	"Individual": "Individual",
	"Association of Persons (AOP)": "Association of Persons (AOP)",
	"Company": "Company",
}


def _resolve_and_apply(doc, party_doctype, party_fieldname, amount_fieldname):
	party = doc.get(party_fieldname)
	if not party:
		return

	section = doc.get("tax_pk_income_tax_section")
	payment_nature = doc.get("tax_pk_payment_nature")

	if not section:
		section = frappe.db.get_value(party_doctype, party, "tax_pk_default_section")
		if section:
			doc.tax_pk_income_tax_section = section
	if not payment_nature:
		payment_nature = frappe.db.get_value(party_doctype, party, "tax_pk_default_payment_nature")
		if payment_nature:
			doc.tax_pk_payment_nature = payment_nature

	doc.tax_pk_resolved_wht_rate_percent = None
	doc.tax_pk_wht_treatment = None
	doc.tax_pk_wht_amount = None

	if not section:
		return

	filer_status, taxpayer_category = frappe.db.get_value(
		party_doctype, party, ["tax_pk_filer_status", "tax_pk_taxpayer_category"]
	) or (None, None)

	as_of_date = doc.get("posting_date")
	if not as_of_date:
		return

	rate = get_wht_rate(
		section,
		as_of_date,
		payment_nature=payment_nature,
		filer_status=filer_status,
		recipient_category=RECIPIENT_CATEGORY_MAP.get(taxpayer_category),
	)
	if not rate:
		return

	doc.tax_pk_resolved_wht_rate_percent = rate.get("rate_percent")
	doc.tax_pk_wht_treatment = rate.get("tax_treatment")

	base_amount = flt(doc.get(amount_fieldname) or 0)
	doc.tax_pk_wht_amount = base_amount * flt(rate.get("rate_percent")) / 100


def purchase_invoice_validate(doc, method=None):
	_resolve_and_apply(doc, "Supplier", "supplier", "grand_total")


def sales_invoice_validate(doc, method=None):
	_resolve_and_apply(doc, "Customer", "customer", "grand_total")


def payment_entry_validate(doc, method=None):
	party_doctype = doc.get("party_type")
	if party_doctype not in ("Supplier", "Customer"):
		return
	amount_field = "paid_amount" if doc.get("payment_type") == "Pay" else "received_amount"
	_resolve_and_apply(doc, party_doctype, "party", amount_field)
