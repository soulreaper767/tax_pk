import frappe
from frappe.model.document import Document
from frappe.utils import getdate

from tax_pk.law_engine import assert_no_overlap


class SuperTaxRate(Document):
	def validate(self):
		if self.effective_to and getdate(self.effective_from) > getdate(self.effective_to):
			frappe.throw("Effective From cannot be after Effective To")

		assert_no_overlap("Super Tax Rate", self, ["taxpayer_category", "applicable_section"])
		self.title = f"Super Tax ({self.applicable_section or ''}) - {self.taxpayer_category} - TY{self.tax_year}"
