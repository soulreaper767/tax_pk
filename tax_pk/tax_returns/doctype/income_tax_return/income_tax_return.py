import frappe
from frappe.model.document import Document
from frappe.utils import flt, now_datetime

from tax_pk.tax_computation import (
	aggregate_advance_tax,
	aggregate_income,
	compute_minimum_tax,
	compute_super_tax,
	compute_tax_liability,
)


class IncomeTaxReturn(Document):
	def validate(self):
		self.residential_status = (
			frappe.db.get_value(
				"Taxpayer Questionnaire Response",
				{"taxpayer": self.taxpayer, "tax_year": self.tax_year},
				"residential_status_this_year",
			)
			or frappe.db.get_value("Taxpayer", self.taxpayer, "current_residential_status")
		)

	@frappe.whitelist()
	def compute_return(self):
		"""Pulls all Tax Workings for this taxpayer/tax_year and computes the
		return end to end. Re-runnable: income/WHT/credit-availability tables
		are rebuilt from source data each time, but manually-entered
		Tax Credit "amount claimed" values are preserved across a recompute.
		"""
		income = aggregate_income(self.taxpayer, self.tax_year)

		self.income_summary = []
		total_taxable = 0.0
		for head, values in income.items():
			self.append(
				"income_summary",
				{
					"head_of_income": head,
					"gross_amount": values["gross"],
					"exempt_amount": values["exempt"],
					"expense_amount": values["expense"],
					"taxable_amount": values["taxable"],
				},
			)
			total_taxable += values["taxable"]
		self.total_taxable_income = total_taxable

		self.tax_on_taxable_income, self.tax_basis_note = compute_tax_liability(
			self.taxpayer, self.tax_year, total_taxable
		)

		business_turnover = income["Income from Business"]["gross"]
		self.minimum_tax_amount, self.minimum_tax_basis_note = compute_minimum_tax(
			self.taxpayer, self.tax_year, business_turnover
		)

		self.super_tax_amount, self.super_tax_basis_note = compute_super_tax(
			self.taxpayer, self.tax_year, total_taxable
		)

		self.applicable_tax_amount = max(flt(self.tax_on_taxable_income), flt(self.minimum_tax_amount))

		self._refresh_available_tax_credits()
		self._populate_wht_summary()

		self.advance_tax_paid = aggregate_advance_tax(self.taxpayer, self.tax_year)

		adjustable_wht = next(
			(flt(r.total_tax_deducted) for r in self.wht_summary if r.tax_treatment == "Adjustable / Advance Tax"),
			0.0,
		)

		self.net_tax_payable_or_refundable = (
			flt(self.applicable_tax_amount)
			+ flt(self.super_tax_amount)
			- flt(self.total_tax_credits)
			- adjustable_wht
			- flt(self.advance_tax_paid)
		)

		self.computed_on = now_datetime()
		self.save()
		return self.net_tax_payable_or_refundable

	def _refresh_available_tax_credits(self):
		as_of_date = frappe.db.get_value("Tax Year", self.tax_year, "start_date")
		taxpayer_type = frappe.db.get_value("Taxpayer", self.taxpayer, "taxpayer_type")

		existing = {row.credit_rule: flt(row.amount_claimed) for row in self.tax_credits if row.credit_rule}

		rules = frappe.get_all(
			"Tax Credit Rule",
			filters={"effective_from": ["<=", as_of_date]},
			or_filters=[{"taxpayer_category": taxpayer_type}, {"taxpayer_category": "All"}],
			fields=["name", "effective_from", "effective_to"],
		)
		active_rule_names = []
		for rule in rules:
			if rule.effective_to and str(rule.effective_to) < str(as_of_date):
				continue
			active_rule_names.append(rule.name)

		self.tax_credits = []
		for rule_name in active_rule_names:
			self.append("tax_credits", {"credit_rule": rule_name, "amount_claimed": existing.get(rule_name, 0)})

		self.total_tax_credits = sum(flt(r.amount_claimed) for r in self.tax_credits)

	def _populate_wht_summary(self):
		rows = frappe.get_all(
			"Withholding Tax Deduction",
			filters={"taxpayer": self.taxpayer, "tax_year": self.tax_year},
			fields=["tax_treatment", "gross_amount", "tax_deducted"],
		)
		buckets = {}
		for row in rows:
			key = row.tax_treatment or "Unclassified"
			b = buckets.setdefault(key, {"gross": 0.0, "tax": 0.0})
			b["gross"] += flt(row.gross_amount)
			b["tax"] += flt(row.tax_deducted)

		self.wht_summary = []
		for treatment, totals in buckets.items():
			self.append(
				"wht_summary",
				{"tax_treatment": treatment, "total_gross": totals["gross"], "total_tax_deducted": totals["tax"]},
			)
