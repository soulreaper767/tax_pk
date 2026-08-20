import frappe
from frappe.model.document import Document
from frappe.utils import flt, now_datetime

from tax_pk.law_engine import get_effective_record


HEAD_OF_INCOME_FIELD_MAP = {
	"has_salary_income": "Salary",
	"has_property_income": "Income from Property",
	"has_business_income": "Income from Business",
	"has_capital_gains": "Capital Gains",
	"has_other_source_income": "Income from Other Sources",
}


class TaxpayerQuestionnaireResponse(Document):
	def validate(self):
		self.taxpayer_type = frappe.db.get_value("Taxpayer", self.taxpayer, "taxpayer_type")
		self.determine_residential_status()

	def determine_residential_status(self):
		"""Section 82 (individuals): tested fresh every tax year from day-count
		facts. Section 83/84 (company/AOP): pulled from the Taxpayer master,
		since incorporation/control-and-management facts rarely change year to
		year but are still nominally tested per year.
		"""
		if self.taxpayer_type == "Individual":
			days_this_year = flt(self.days_in_pakistan_this_year or 0)
			days_4y = flt(self.days_in_pakistan_preceding_4_years or 0)

			if self.govt_employee_posted_abroad:
				resident, basis = True, "Deemed resident: Federal Government employee/official posted abroad (Explanation to s.82)"
			elif days_this_year >= 183:
				resident, basis = True, f"Present in Pakistan {days_this_year:.0f} days this tax year (>=183 days, s.82(a))"
			elif days_this_year >= 120 and days_4y >= 365:
				resident, basis = True, (
					f"Present {days_this_year:.0f} days this year (>=120) and {days_4y:.0f} days in the "
					"preceding 4 tax years (>=365) - s.82(a) supplementary test"
				)
			else:
				resident, basis = False, (
					f"Present only {days_this_year:.0f} days this year and {days_4y:.0f} days in the "
					"preceding 4 tax years - below residency thresholds (s.82(a))"
				)

			self.residential_status_this_year = "Resident" if resident else "Non-Resident"
			self.residency_basis = basis

			frappe.db.set_value(
				"Taxpayer",
				self.taxpayer,
				{
					"current_residential_status": self.residential_status_this_year,
					"residency_basis": basis,
					"residency_last_reviewed_tax_year": self.tax_year,
				},
			)
		else:
			status, basis = frappe.db.get_value(
				"Taxpayer", self.taxpayer, ["current_residential_status", "residency_basis"]
			)
			self.residential_status_this_year = status
			self.residency_basis = basis

	@frappe.whitelist()
	def resolve_applicable_provisions(self):
		"""Given this year's income-source flags, residential status, and PE
		status, resolve which Income Tax Sections are relevant and which
		Section Provision Version was in force as of this tax year.

		This is a starting checklist for the consultant, not a final
		determination - specific transactions must still be resolved against
		their own dates (see tax_pk.law_engine.get_effective_record).
		"""
		heads = [head for field, head in HEAD_OF_INCOME_FIELD_MAP.items() if self.get(field)]

		filters = {}
		if heads:
			filters["head_of_income"] = ["in", heads]
		filters["status"] = "Active"

		sections = frappe.get_all(
			"Income Tax Section",
			filters=filters,
			fields=["name", "head_of_income", "applies_to_residents", "applies_to_non_residents", "applies_to_pe"],
		)

		if self.has_permanent_establishment:
			pe_sections = frappe.get_all(
				"Income Tax Section",
				filters={"applies_to_pe": 1, "status": "Active"},
				fields=["name", "head_of_income", "applies_to_residents", "applies_to_non_residents", "applies_to_pe"],
			)
			existing = {s.name for s in sections}
			sections += [s for s in pe_sections if s.name not in existing]

		as_of_date = frappe.db.get_value("Tax Year", self.tax_year, "end_date")

		self.applicable_provisions = []
		for section in sections:
			if self.residential_status_this_year == "Resident" and not section.applies_to_residents:
				continue
			if self.residential_status_this_year == "Non-Resident" and not section.applies_to_non_residents:
				continue

			reason = section.head_of_income if section.head_of_income in heads else "Permanent Establishment"

			provision = get_effective_record("Section Provision Version", {"section": section.name}, as_of_date)

			self.append(
				"applicable_provisions",
				{
					"section": section.name,
					"relevance_reason": reason,
					"provision_version": provision.name if provision else None,
				},
			)

		self.status = "Resolved"
		self.resolved_on = now_datetime()
		self.save()
		return len(self.applicable_provisions)
