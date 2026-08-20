from frappe.model.document import Document


class DefaultSurchargeRate(Document):
	def validate(self):
		self.title = f"{self.section} Default Surcharge - TY{self.tax_year or ''}"
