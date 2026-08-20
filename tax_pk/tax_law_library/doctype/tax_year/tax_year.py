import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class TaxYear(Document):
	def validate(self):
		if getdate(self.start_date) >= getdate(self.end_date):
			frappe.throw("Start Date must be before End Date")
