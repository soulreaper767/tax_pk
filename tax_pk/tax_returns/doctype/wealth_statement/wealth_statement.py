import frappe
from frappe.model.document import Document
from frappe.utils import flt, now_datetime

from tax_pk.tax_computation import aggregate_income


class WealthStatement(Document):
	@frappe.whitelist()
	def compute_wealth_statement(self):
		self._populate_assets()
		self._populate_liabilities()

		self.net_worth_this_year = flt(self.total_assets) - flt(self.total_liabilities)
		self.net_worth_last_year = self._get_prior_year_net_worth()

		income = aggregate_income(self.taxpayer, self.tax_year)
		income_for_year = sum(v["gross"] for v in income.values())

		expected_closing = (
			flt(self.net_worth_last_year)
			+ income_for_year
			+ flt(self.other_inflows)
			- flt(self.personal_expenses)
		)

		self.reconciliation = []
		for particular, amount in [
			("Opening Net Worth (Prior Tax Year)", self.net_worth_last_year),
			("Add: Income for the Year (Gross, All Heads)", income_for_year),
			("Add: Other Inflows (Gifts, Inheritance, etc.)", self.other_inflows),
			("Less: Personal / Household Expenses", -flt(self.personal_expenses)),
			("Expected Closing Net Worth", expected_closing),
			("Actual Closing Net Worth (This Tax Year)", self.net_worth_this_year),
		]:
			self.append("reconciliation", {"particular": particular, "amount": amount})

		self.unexplained_amount = flt(self.net_worth_this_year) - expected_closing
		self.append(
			"reconciliation", {"particular": "Unexplained Difference (s.111)", "amount": self.unexplained_amount}
		)

		self.computed_on = now_datetime()
		self.save()
		return self.unexplained_amount

	def _populate_assets(self):
		rows = frappe.get_all(
			"Asset Register",
			filters={"taxpayer": self.taxpayer, "tax_year": self.tax_year, "still_held": 1},
			fields=["name", "asset_type", "description", "fair_market_value"],
		)
		self.assets = []
		for row in rows:
			self.append(
				"assets",
				{
					"asset_register_ref": row.name,
					"asset_type": row.asset_type,
					"description": row.description,
					"value": row.fair_market_value,
				},
			)
		self.total_assets = sum(flt(r.value) for r in self.assets)

	def _populate_liabilities(self):
		rows = frappe.get_all(
			"Liability Register",
			filters={"taxpayer": self.taxpayer, "tax_year": self.tax_year},
			fields=["name", "liability_type", "description", "amount"],
		)
		self.liabilities = []
		for row in rows:
			self.append(
				"liabilities",
				{
					"liability_register_ref": row.name,
					"liability_type": row.liability_type,
					"description": row.description,
					"amount": row.amount,
				},
			)
		self.total_liabilities = sum(flt(r.amount) for r in self.liabilities)

	def _get_prior_year_net_worth(self):
		prior_tax_year = frappe.db.get_value(
			"Tax Year", {"end_date": ["<", frappe.db.get_value("Tax Year", self.tax_year, "start_date")]}, "name"
		)
		if not prior_tax_year:
			return 0.0
		return (
			flt(
				frappe.db.get_value(
					"Wealth Statement", {"taxpayer": self.taxpayer, "tax_year": prior_tax_year}, "net_worth_this_year"
				)
			)
			or 0.0
		)
