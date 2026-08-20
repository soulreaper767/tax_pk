import frappe
from frappe.model.document import Document
from frappe.utils import getdate

from tax_pk.law_engine import assert_no_overlap


class CompanyTaxRate(Document):
	def validate(self):
		if self.effective_to and getdate(self.effective_from) > getdate(self.effective_to):
			frappe.throw("Effective From cannot be after Effective To")

		assert_no_overlap("Company Tax Rate", self, ["company_type"])
		self.title = f"{self.company_type} - TY{self.tax_year}"
