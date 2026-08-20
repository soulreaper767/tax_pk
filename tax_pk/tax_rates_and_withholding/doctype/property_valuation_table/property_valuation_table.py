from frappe.model.document import Document


class PropertyValuationTable(Document):
	def validate(self):
		self.title = f"{self.city} - {self.effective_from}"
