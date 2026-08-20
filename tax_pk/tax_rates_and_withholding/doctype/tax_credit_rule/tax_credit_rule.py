import frappe
from frappe.model.document import Document
from frappe.utils import getdate

from tax_pk.law_engine import assert_no_overlap


class TaxCreditRule(Document):
	def validate(self):
		if self.effective_to and getdate(self.effective_from) > getdate(self.effective_to):
			frappe.throw("Effective From cannot be after Effective To")

		assert_no_overlap("Tax Credit Rule", self, ["credit_name", "taxpayer_category"])
		self.title = f"{self.credit_name} - {self.taxpayer_category} - TY{self.tax_year or ''}"
