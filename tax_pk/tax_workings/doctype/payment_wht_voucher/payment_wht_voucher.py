from frappe.model.document import Document
from frappe.utils import flt

from tax_pk.law_engine import get_wht_rate


class PaymentWHTVoucher(Document):
	def validate(self):
		self._resolve_rate()

		if not self.manual_override and self.resolved_rate_percent is not None:
			self.tax_to_withhold = flt(self.gross_amount) * flt(self.resolved_rate_percent) / 100

		self.net_payable = flt(self.gross_amount) - flt(self.tax_to_withhold or 0)
		self.title = f"{self.payee_name} - {self.payment_date}"

	def _resolve_rate(self):
		self.resolved_rate_percent = None
		self.tax_treatment = None

		if not (self.section and self.payment_date):
			return

		rate = get_wht_rate(
			self.section,
			self.payment_date,
			payment_nature=self.payment_nature,
			filer_status=self.payee_filer_status,
			recipient_category=self.payee_category,
		)
		if rate:
			self.resolved_rate_percent = rate.get("rate_percent")
			self.tax_treatment = rate.get("tax_treatment")
