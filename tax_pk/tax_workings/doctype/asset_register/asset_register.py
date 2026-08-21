from frappe.model.document import Document


class AssetRegister(Document):
	def validate(self):
		self.title = f"{self.taxpayer} - {self.asset_type} - TY{self.tax_year}"
