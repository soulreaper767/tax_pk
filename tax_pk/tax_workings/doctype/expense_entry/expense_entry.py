from frappe.model.document import Document


class ExpenseEntry(Document):
	def validate(self):
		if not self.is_admissible and not self.disallowance_reason:
			self.disallowance_reason = "Not specified"
		self.title = f"{self.taxpayer} - {self.expense_type or self.head_of_income} - {self.transaction_date}"
