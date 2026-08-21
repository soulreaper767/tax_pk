from frappe.model.document import Document
from frappe.utils import flt


class WithholdingStatement(Document):
	def validate(self):
		self.total_gross = sum(flt(r.gross_amount) for r in self.rows)
		self.total_tax_deducted = sum(flt(r.tax_deducted) for r in self.rows)
		period = self.period_month if self.period_type == "Monthly" else "Annual"
		self.title = f"{self.withholding_agent} - {self.statement_type} - {period} TY{self.tax_year}"
