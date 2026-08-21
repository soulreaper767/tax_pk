from frappe.model.document import Document


class Engagement(Document):
	def validate(self):
		self.title = f"{self.taxpayer} - {self.engagement_type}"
