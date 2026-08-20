import frappe
from frappe.model.document import Document
from frappe.utils import getdate

from tax_pk.law_engine import assert_no_overlap


class SectionProvisionVersion(Document):
	def validate(self):
		if self.effective_to and getdate(self.effective_from) > getdate(self.effective_to):
			frappe.throw("Effective From cannot be after Effective To")

		assert_no_overlap("Section Provision Version", self, ["section"])

		date_label = f"{self.effective_from}" + (f" to {self.effective_to}" if self.effective_to else " onwards")
		self.title = f"{self.section} ({date_label})"
