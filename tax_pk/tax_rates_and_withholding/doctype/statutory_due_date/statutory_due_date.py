from frappe.model.document import Document


class StatutoryDueDate(Document):
	def validate(self):
		self.title = f"{self.compliance_type} - TY{self.tax_year}"
