from frappe.model.document import Document


class TaxScheduleEntry(Document):
	def validate(self):
		self.title = f"{self.schedule} {self.part or ''} {self.clause or ''}".strip()
