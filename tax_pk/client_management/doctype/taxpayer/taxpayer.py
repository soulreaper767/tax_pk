from frappe.model.document import Document


class Taxpayer(Document):
	def validate(self):
		self.determine_residential_status()

	def determine_residential_status(self):
		"""Companies (s.83) and AOPs (s.84) can be tested from static incorporation/
		control-and-management facts held here. Individuals (s.82) must be tested
		per tax year from day-count facts entered on the Taxpayer Questionnaire
		Response, so their status is left alone here and refreshed from there.
		"""
		if self.taxpayer_type == "Company":
			resident = bool(self.incorporated_in_pakistan) or bool(self.control_management_wholly_in_pakistan)
			self.current_residential_status = "Resident" if resident else "Non-Resident"
			self.residency_basis = (
				"Incorporated/formed under Pakistani law (s.83(a))"
				if self.incorporated_in_pakistan
				else "Control & management wholly in Pakistan (s.83(c))"
				if self.control_management_wholly_in_pakistan
				else "Neither incorporated in Pakistan nor controlled/managed wholly from Pakistan (s.83)"
			)
		elif self.taxpayer_type == "Association of Persons (AOP)":
			resident = bool(self.control_management_wholly_or_partly_in_pakistan)
			self.current_residential_status = "Resident" if resident else "Non-Resident"
			self.residency_basis = (
				"Control & management wholly or partly in Pakistan (s.84)"
				if resident
				else "No control & management in Pakistan (s.84)"
			)
