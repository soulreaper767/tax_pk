import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class ExemptionRule(Document):
	def validate(self):
		if self.effective_to and getdate(self.effective_from) > getdate(self.effective_to):
			frappe.throw("Effective From cannot be after Effective To")
