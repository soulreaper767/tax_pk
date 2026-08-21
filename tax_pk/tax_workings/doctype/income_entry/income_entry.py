from frappe.model.document import Document
from frappe.utils import flt

from tax_pk.law_engine import get_effective_record

HEAD_SECTION_MAP = {
	"Salary": "12",
	"Income from Property": "15",
	"Income from Business": "18",
	"Capital Gains": "37",
	"Income from Other Sources": "39",
}


class IncomeEntry(Document):
	def validate(self):
		if not self.applicable_section and self.head_of_income in HEAD_SECTION_MAP:
			self.applicable_section = HEAD_SECTION_MAP[self.head_of_income]

		self.taxable_amount = flt(self.gross_amount) - flt(self.exempt_amount)

		self.resolved_provision = None
		if self.applicable_section and self.transaction_date:
			provision = get_effective_record(
				"Section Provision Version", {"section": self.applicable_section}, self.transaction_date
			)
			self.resolved_provision = provision.name if provision else None

		self.title = f"{self.taxpayer} - {self.head_of_income} - {self.transaction_date}"
