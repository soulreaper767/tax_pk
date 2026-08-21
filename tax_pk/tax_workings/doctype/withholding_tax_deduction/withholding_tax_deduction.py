from frappe.model.document import Document

from tax_pk.law_engine import get_effective_record


class WithholdingTaxDeduction(Document):
	def validate(self):
		self.expected_rate_percent = None
		self.tax_treatment = None

		if self.section and self.transaction_date:
			rate = get_effective_record(
				"Withholding Tax Rate",
				{"section": self.section, "payment_nature": self.payment_nature} if self.payment_nature else {"section": self.section},
				self.transaction_date,
			)
			if rate:
				self.expected_rate_percent = rate.rate_percent
				self.tax_treatment = rate.tax_treatment

		self.title = f"{self.taxpayer} - {self.section} - {self.transaction_date}"
