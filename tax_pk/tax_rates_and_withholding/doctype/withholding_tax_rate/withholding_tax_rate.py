import frappe
from frappe.model.document import Document
from frappe.utils import getdate

from tax_pk.law_engine import assert_no_overlap


class WithholdingTaxRate(Document):
	def validate(self):
		if self.effective_to and getdate(self.effective_from) > getdate(self.effective_to):
			frappe.throw("Effective From cannot be after Effective To")

		assert_no_overlap(
			"Withholding Tax Rate", self, ["section", "payment_nature", "recipient_category", "filer_status"]
		)
		self.title = (
			f"{self.section} - {self.payment_nature} - {self.recipient_category}/{self.filer_status}"
			f" - TY{self.tax_year or ''}"
		)
