import frappe
from frappe.model.document import Document

from tax_pk.law_engine import get_wht_rate

RECIPIENT_CATEGORY_MAP = {
	"Individual": "Individual",
	"Association of Persons (AOP)": "Association of Persons (AOP)",
	"Company": "Company",
}


class WithholdingTaxDeduction(Document):
	def validate(self):
		self.expected_rate_percent = None
		self.tax_treatment = None

		if self.section and self.transaction_date:
			taxpayer_type, atl_status = frappe.db.get_value(
				"Taxpayer", self.taxpayer, ["taxpayer_type", "atl_status"]
			) or (None, None)

			rate = get_wht_rate(
				self.section,
				self.transaction_date,
				payment_nature=self.payment_nature,
				filer_status=atl_status,
				recipient_category=RECIPIENT_CATEGORY_MAP.get(taxpayer_type),
			)
			if rate:
				self.expected_rate_percent = rate.get("rate_percent")
				self.tax_treatment = rate.get("tax_treatment")

		self.title = f"{self.taxpayer} - {self.section} - {self.transaction_date}"
