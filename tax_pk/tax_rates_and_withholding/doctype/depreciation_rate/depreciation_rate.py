from frappe.model.document import Document


class DepreciationRate(Document):
	def validate(self):
		self.title = f"{self.asset_class} - TY{self.tax_year or ''}"
