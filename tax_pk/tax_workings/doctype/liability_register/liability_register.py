from frappe.model.document import Document


class LiabilityRegister(Document):
	def validate(self):
		self.title = f"{self.taxpayer} - {self.liability_type} - TY{self.tax_year}"
