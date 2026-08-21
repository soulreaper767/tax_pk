"""Tax computation arithmetic, kept separate from doctype controllers so it's
independently reusable/testable.

Every function resolves rates through tax_pk.law_engine as of the relevant
date, and fails gracefully (returns 0.0 plus an explanatory note) when no
rate record exists yet for a given year/category - that is the *expected*
state until real rate data is supplied (see DATA_STATUS.md), not a bug to
crash on. Several computations below (minimum tax, super tax bracketing)
are deliberately simplified first passes - see the notes on each function.
"""

import frappe
from frappe.utils import flt

from tax_pk.law_engine import get_effective_record

HEADS_OF_INCOME = [
	"Salary",
	"Income from Property",
	"Income from Business",
	"Capital Gains",
	"Income from Other Sources",
]

EXPENSE_ELIGIBLE_HEADS = {"Income from Property", "Income from Business"}


def aggregate_income(taxpayer, tax_year):
	"""Per-head gross/exempt/expense/taxable totals from Income Entry, less
	admissible Expense Entry for the heads that allow a deduction against
	gross receipts (Property s.15A, Business s.20-21)."""
	result = {head: {"gross": 0.0, "exempt": 0.0, "expense": 0.0, "taxable": 0.0} for head in HEADS_OF_INCOME}

	for row in frappe.get_all(
		"Income Entry",
		filters={"taxpayer": taxpayer, "tax_year": tax_year},
		fields=["head_of_income", "gross_amount", "exempt_amount"],
	):
		if row.head_of_income not in result:
			continue
		result[row.head_of_income]["gross"] += flt(row.gross_amount)
		result[row.head_of_income]["exempt"] += flt(row.exempt_amount)

	for row in frappe.get_all(
		"Expense Entry",
		filters={"taxpayer": taxpayer, "tax_year": tax_year, "is_admissible": 1},
		fields=["head_of_income", "amount"],
	):
		if row.head_of_income not in EXPENSE_ELIGIBLE_HEADS or row.head_of_income not in result:
			continue
		result[row.head_of_income]["expense"] += flt(row.amount)

	for values in result.values():
		values["taxable"] = max(0.0, values["gross"] - values["exempt"] - values["expense"])

	return result


def apply_slab(slab_doc, taxable_income):
	"""Standard progressive-slab formula: fixed_amount + rate% x (income -
	slab_from), using the row whose [slab_from, slab_to] window contains the
	income (unbounded top row has slab_to = None)."""
	if not slab_doc or not slab_doc.slabs:
		return 0.0

	taxable_income = flt(taxable_income)
	rows = sorted(slab_doc.slabs, key=lambda r: flt(r.slab_from))

	applicable_row = None
	for row in rows:
		if taxable_income >= flt(row.slab_from) and (not row.slab_to or taxable_income <= flt(row.slab_to)):
			applicable_row = row
			break
	if applicable_row is None and rows:
		applicable_row = rows[-1]
	if not applicable_row:
		return 0.0

	excess = max(0.0, taxable_income - flt(applicable_row.slab_from))
	return flt(applicable_row.fixed_amount) + excess * flt(applicable_row.rate_percent_on_excess) / 100


def resolve_taxpayer_category_for_slab(taxpayer_doc, is_salaried_individual=False):
	"""Maps a Taxpayer to the Tax Rate Slab.taxpayer_category options."""
	if taxpayer_doc.taxpayer_type == "Association of Persons (AOP)":
		return "Association of Persons (AOP)"
	if taxpayer_doc.taxpayer_type == "Individual":
		return "Individual - Salaried" if is_salaried_individual else "Individual - Non-Salaried"
	return None


def compute_tax_liability(taxpayer, tax_year, taxable_income):
	"""Resolve the right slab (individual/AOP) or flat rate (company) as of
	the tax year's start date and apply it. Returns (amount, basis_note)."""
	taxpayer_doc = frappe.get_doc("Taxpayer", taxpayer)
	as_of_date = frappe.db.get_value("Tax Year", tax_year, "start_date")

	if taxpayer_doc.taxpayer_type == "Company":
		rate_doc = get_effective_record(
			"Company Tax Rate", {"company_type": taxpayer_doc.taxpayer_subtype or "Private Company"}, as_of_date
		)
		if not rate_doc:
			return 0.0, "No Company Tax Rate found for this tax year - supply rate data."
		return (
			flt(taxable_income) * flt(rate_doc.rate_percent) / 100,
			f"{rate_doc.rate_percent}% flat (s.4, {rate_doc.name})",
		)

	is_salaried = frappe.db.get_value(
		"Taxpayer Questionnaire Response", {"taxpayer": taxpayer, "tax_year": tax_year}, "is_salaried_individual"
	)
	category = resolve_taxpayer_category_for_slab(taxpayer_doc, bool(is_salaried))
	if not category:
		return 0.0, "Could not determine taxpayer category for slab lookup."

	slab_doc = get_effective_record("Tax Rate Slab", {"taxpayer_category": category}, as_of_date)
	if not slab_doc:
		return 0.0, f"No Tax Rate Slab found for {category} in this tax year - supply rate data."

	return apply_slab(slab_doc, taxable_income), f"Slab {slab_doc.name} ({category})"


def compute_super_tax(taxpayer, tax_year, taxable_income):
	"""Section 4B/4C super tax: unlike ordinary income tax, once income falls
	in a bracket the WHOLE income is taxed at that bracket's single rate (not
	marginal). Returns (amount, basis_note)."""
	taxpayer_doc = frappe.get_doc("Taxpayer", taxpayer)
	as_of_date = frappe.db.get_value("Tax Year", tax_year, "start_date")

	rate_doc = get_effective_record(
		"Super Tax Rate", {"taxpayer_category": taxpayer_doc.taxpayer_type}, as_of_date
	) or get_effective_record("Super Tax Rate", {"taxpayer_category": "All"}, as_of_date)

	if not rate_doc or not rate_doc.slabs:
		return 0.0, "No Super Tax Rate found for this tax year."

	taxable_income = flt(taxable_income)
	rows = sorted(rate_doc.slabs, key=lambda r: flt(r.slab_from))
	applicable_row = None
	for row in rows:
		if taxable_income >= flt(row.slab_from) and (not row.slab_to or taxable_income <= flt(row.slab_to)):
			applicable_row = row
			break
	if applicable_row is None and rows and taxable_income >= flt(rows[-1].slab_from):
		applicable_row = rows[-1]

	if not applicable_row:
		return 0.0, f"Below Super Tax threshold ({rate_doc.name})"

	return taxable_income * flt(applicable_row.rate_percent) / 100, f"Super Tax {rate_doc.name} @ {applicable_row.rate_percent}%"


def compute_minimum_tax(taxpayer, tax_year, turnover):
	"""Simplified s.113 minimum tax check: turnover x rate. Real law has
	several turnover-based rate variations, sector exclusions and carry-
	forward rules not modelled yet - this is a first-pass placeholder.
	Looks for a Withholding Tax Rate record filed under section "113" as a
	stand-in until a dedicated Minimum Tax Rate doctype is warranted.
	Returns (amount, basis_note)."""
	if not turnover:
		return 0.0, "No turnover supplied."

	as_of_date = frappe.db.get_value("Tax Year", tax_year, "start_date")
	rate_doc = get_effective_record("Withholding Tax Rate", {"section": "113"}, as_of_date)
	if not rate_doc:
		return 0.0, "No Minimum Tax rate found for this tax year - supply rate data."

	return flt(turnover) * flt(rate_doc.rate_percent) / 100, f"Minimum Tax {rate_doc.name} @ {rate_doc.rate_percent}%"


def aggregate_withholding(taxpayer, tax_year):
	"""Sum Withholding Tax Deduction rows for a taxpayer/tax year, split by
	tax_treatment, for netting off against the computed liability."""
	totals = {"Final Tax": 0.0, "Minimum Tax": 0.0, "Adjustable / Advance Tax": 0.0, "Unclassified": 0.0}
	for row in frappe.get_all(
		"Withholding Tax Deduction",
		filters={"taxpayer": taxpayer, "tax_year": tax_year},
		fields=["tax_treatment", "tax_deducted"],
	):
		key = row.tax_treatment if row.tax_treatment in totals else "Unclassified"
		totals[key] += flt(row.tax_deducted)
	return totals


def aggregate_advance_tax(taxpayer, tax_year):
	return flt(
		frappe.db.sql(
			"""select sum(amount_paid) from `tabAdvance Tax Payment`
			where taxpayer=%s and tax_year=%s""",
			(taxpayer, tax_year),
		)[0][0]
		or 0
	)
