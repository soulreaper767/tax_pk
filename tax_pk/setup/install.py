"""Seeds run once when the app is installed on a site (see hooks.after_install).

Confidence levels differ deliberately:
 - Tax Year boundaries are calendar facts -> seeded in full, high confidence.
 - Finance Act headers (year/title/nominal effective date) -> seeded in full,
   high confidence on the year/number, lower confidence on the exact assent
   date (flagged per record).
 - Law Chapter / Income Tax Section identities (number, title, head of income,
   section type) are stable facts independent of yearly rate changes ->
   seeded for the most commonly used sections, high confidence.
 - Actual RATES (slabs, company rate, super tax, withholding rates) change
   every Finance Act and are exactly the kind of figure that must not be
   trusted from a language model's memory. Only a small worked example for
   TY2026 is seeded, and every such record is explicitly flagged
   "UNVERIFIED" in its remarks field - a Tax Manager must confirm each one
   against the actual Finance Act / SRO text before relying on it for a
   real client.
"""

import frappe

UNVERIFIED = "UNVERIFIED - confirm against the Finance Act / SRO text before relying on this for a client."
SOURCED_ITO_2026 = (
	"Sourced from FBR Income Tax Manual Part I (Income Tax Ordinance 2001, amended upto 30 June 2026), "
	"First Schedule Part I Division I. See EXTRACTION_PROGRESS.md."
)


def after_install():
	seed_tax_years()
	seed_finance_acts()
	seed_law_chapters()
	seed_income_tax_sections()
	seed_tax_schedules()
	seed_industry_sectors()
	seed_payment_natures()
	seed_worked_example_ty2026()

	from tax_pk.setup.workspace import create_workspace

	create_workspace()
	frappe.db.commit()


def has_app_permission():
	"""Visibility check for the Desk apps/app-switcher tile (add_to_apps_screen
	in hooks.py) - anyone who can log into the Desk can see the app tile;
	the doctypes/reports behind it still enforce their own role permissions."""
	return True


def _get_or_insert(doctype, name, values):
	if frappe.db.exists(doctype, name):
		return frappe.get_doc(doctype, name)
	doc = frappe.get_doc({"doctype": doctype, **values})
	doc.insert(ignore_permissions=True)
	return doc


def seed_tax_years():
	# FBR convention: Tax Year N = 1 Jul (N-1) to 30 Jun N.
	for year in range(2019, 2028):
		_get_or_insert(
			"Tax Year",
			str(year),
			{
				"tax_year": str(year),
				"year_type": "Normal",
				"start_date": f"{year - 1}-07-01",
				"end_date": f"{year}-06-30",
			},
		)


def seed_finance_acts():
	# One Finance Act per year, 2018-2026, effective 1 July of the same year
	# (start of the tax year it introduces changes for).
	for year in range(2018, 2027):
		_get_or_insert(
			"Finance Act",
			str(year),
			{
				"year": str(year),
				"title": f"Finance Act, {year}",
				"effective_from": f"{year}-07-01",
				"act_date": f"{year}-06-30",
				"summary": "Header record only - section-by-section change log not yet populated. "
				+ UNVERIFIED,
			},
		)


LAW_CHAPTERS = [
	("I", "Preliminary"),
	("II", "Charge of Tax"),
	("III", "Tax on Taxable Income"),
	("IV", "Common Rules"),
	("V", "Provisions Governing Persons"),
	("VI", "Special Industries"),
	("VII", "International"),
	("VIII", "Anti-Avoidance"),
	("IX", "Procedure"),
	("X", "Penalty"),
	("XI", "Offences and Prosecution"),
	("XII", "Appeals"),
	("XIII", "Alternative Dispute Resolution and Miscellaneous"),
]


def seed_law_chapters():
	for number, title in LAW_CHAPTERS:
		_get_or_insert("Law Chapter", f"CH-{number}", {"chapter_number": number, "title": title})


# (section_number, title, chapter_number, head_of_income, section_type)
INCOME_TAX_SECTIONS = [
	("4", "Tax on taxable income", "III", "Not Head-Specific", "Charging"),
	("4B", "Super tax on high earning persons", "III", "Not Head-Specific", "Charging"),
	("4C", "Super tax on certain persons", "III", "Not Head-Specific", "Charging"),
	("5", "Tax on dividends", "III", "Income from Other Sources", "Charging"),
	("6", "Tax on certain payments to non-residents", "VII", "Income from Other Sources", "Charging"),
	("7", "Tax on shipping and air transport income of a non-resident", "VII", "Income from Business", "Charging"),
	("11", "Heads of income", "III", "Not Head-Specific", "Computation"),
	("12", "Salary", "III", "Salary", "Computation"),
	("15", "Income from property", "III", "Income from Property", "Computation"),
	("18", "Income from business", "III", "Income from Business", "Computation"),
	("37", "Capital gains", "III", "Capital Gains", "Computation"),
	("39", "Income from other sources", "III", "Income from Other Sources", "Computation"),
	("61", "Charitable donations", "IV", "Not Head-Specific", "Computation"),
	("68", "Fair market value", "IV", "Not Head-Specific", "Computation"),
	("81", "Resident and non-resident persons", "V", "Not Head-Specific", "Definition"),
	("82", "Resident individual", "V", "Not Head-Specific", "Definition"),
	("83", "Resident company", "V", "Not Head-Specific", "Definition"),
	("84", "Resident association of persons", "V", "Not Head-Specific", "Definition"),
	("105", "Taxation of a permanent establishment in Pakistan", "VII", "Income from Business", "Computation"),
	("113", "Minimum tax on income of certain persons", "III", "Not Head-Specific", "Charging"),
	("113C", "Alternative corporate tax", "III", "Not Head-Specific", "Charging"),
	("114", "Return of income", "IX", "Not Head-Specific", "Procedural / Administrative"),
	("116", "Wealth statement", "IX", "Not Head-Specific", "Procedural / Administrative"),
	("121", "Best judgement assessment", "IX", "Not Head-Specific", "Procedural / Administrative"),
	("122", "Amendment of assessments", "IX", "Not Head-Specific", "Procedural / Administrative"),
	("122C", "Provisional assessment", "IX", "Not Head-Specific", "Procedural / Administrative"),
	("127", "Appeal to the Commissioner (Appeals)", "XII", "Not Head-Specific", "Appeal / Dispute Resolution"),
	("130", "Appellate Tribunal Inland Revenue", "XII", "Not Head-Specific", "Appeal / Dispute Resolution"),
	("134A", "Alternative Dispute Resolution", "XIII", "Not Head-Specific", "Appeal / Dispute Resolution"),
	("147", "Advance tax paid by the taxpayer", "IX", "Not Head-Specific", "Withholding / Collection"),
	("148", "Imports", "IX", "Income from Business", "Withholding / Collection"),
	("149", "Salary", "IX", "Salary", "Withholding / Collection"),
	("150", "Dividends", "IX", "Income from Other Sources", "Withholding / Collection"),
	("151", "Profit on debt", "IX", "Income from Other Sources", "Withholding / Collection"),
	("152", "Payments to non-residents", "IX", "Not Head-Specific", "Withholding / Collection"),
	("153", "Payments for goods, services and contracts", "IX", "Income from Business", "Withholding / Collection"),
	("155", "Income from property", "IX", "Income from Property", "Withholding / Collection"),
	("156", "Prizes and winnings", "IX", "Income from Other Sources", "Withholding / Collection"),
	("165", "Statements", "IX", "Not Head-Specific", "Procedural / Administrative"),
	("177", "Audit", "IX", "Not Head-Specific", "Procedural / Administrative"),
	("182", "Offences and penalties", "X", "Not Head-Specific", "Penalty"),
	("205", "Default surcharge", "X", "Not Head-Specific", "Penalty"),
	("236C", "Advance tax on sale or transfer of immovable property", "IX", "Capital Gains", "Withholding / Collection"),
	("236K", "Advance tax on purchase or transfer of immovable property", "IX", "Not Head-Specific", "Withholding / Collection"),
]


def seed_income_tax_sections():
	for number, title, chapter, head, section_type in INCOME_TAX_SECTIONS:
		pe_relevant = number in ("2(41)", "81", "82", "83", "84", "105", "152")
		_get_or_insert(
			"Income Tax Section",
			number,
			{
				"section_number": number,
				"title": title,
				"chapter": f"CH-{chapter}",
				"head_of_income": head,
				"section_type": section_type,
				"status": "Active",
				"applies_to_residents": 1,
				"applies_to_non_residents": 1,
				"applies_to_pe": 1 if pe_relevant else 0,
			},
		)


def seed_tax_schedules():
	schedules = [
		("First Schedule", "Rates of Tax"),
		("Second Schedule", "Exemptions and Tax Concessions"),
		("Third Schedule", "Depreciation, Initial Allowance and Amortization"),
		("Fourth Schedule", "Rules for Computation of Insurance Business Profits"),
		("Fifth Schedule", "Rules for Computation of Profits from Exploration and Production of Petroleum and Mineral Deposits"),
		("Sixth Schedule", "Rules for Recognized Provident Funds"),
		("Seventh Schedule", "Rules for Taxation of Banking Companies"),
	]
	for number, title in schedules:
		_get_or_insert("Tax Schedule", number, {"schedule_number": number, "title": title})


INDUSTRY_SECTORS = [
	("Manufacturing - General", "Manufacturing"),
	("Textile", "Textile"),
	("Trading / Distribution", "Trading"),
	("Professional Services", "Services"),
	("Construction", "Construction"),
	("Real Estate", "Real Estate"),
	("IT & IT-enabled Services (Export)", "IT & IT-enabled Services (Export)"),
	("Agriculture", "Agriculture"),
	("Banking & Financial Services", "Banking & Financial"),
	("Insurance", "Insurance"),
	("Non-Profit Organization", "Non-Profit / NPO"),
]


def seed_industry_sectors():
	for name, category in INDUSTRY_SECTORS:
		_get_or_insert("Industry Sector", name, {"sector_name": name, "category": category})


PAYMENT_NATURES = [
	("Salary", "Other"),
	("Profit on Debt - Bank/Financial Institution Deposit", "Financial"),
	("Profit on Debt - Government Securities", "Financial"),
	("Profit on Debt - Other Cases", "Financial"),
	("Goods", "Goods"),
	("Goods - Toll Manufacturing", "Goods"),
	("Services - Independent Professional", "Services"),
	("Services - Advertising (Electronic/Print Media)", "Services"),
	("Services - Terminal/Port Operating", "Services"),
	("Services - Other", "Services"),
	("Rent - Immovable Property", "Rent"),
	("Prizes and Winnings", "Other"),
	("Sale of Immovable Property", "Property"),
	("Purchase of Immovable Property", "Property"),
]


def seed_payment_natures():
	# A user-managed reference list (add/remove freely from the Payment
	# Nature list view) that Withholding Tax Rate and Payment WHT Voucher
	# both link to, so payment-nature spelling stays consistent across records.
	for name, category in PAYMENT_NATURES:
		_get_or_insert("Payment Nature", name, {"nature_name": name, "category": category})


def seed_worked_example_ty2026():
	"""A small, explicitly-flagged proof-of-concept slice for TY2026
	(1 Jul 2025 - 30 Jun 2026) so the as-of-date engine has something to
	resolve. Every figure here needs Tax Manager sign-off before real use.
	"""
	if not frappe.db.exists("Tax Year", "2026"):
		return

	tax_year = "2026"
	efrom, eto = "2025-07-01", "2026-06-30"

	# Individual - Salaried slab, TY2026 (Finance Act 2025 table - confirmed
	# from the Ordinance's First Schedule, see EXTRACTION_PROGRESS.md Phase 1)
	if not frappe.db.exists("Tax Rate Slab", {"taxpayer_category": "Individual - Salaried", "tax_year": tax_year}):
		doc = frappe.get_doc(
			{
				"doctype": "Tax Rate Slab",
				"taxpayer_category": "Individual - Salaried",
				"tax_year": tax_year,
				"effective_from": efrom,
				"effective_to": eto,
				"section_reference": "12",
				"remarks": SOURCED_ITO_2026,
				"slabs": [
					{"slab_from": 0, "slab_to": 600000, "fixed_amount": 0, "rate_percent_on_excess": 0},
					{"slab_from": 600000, "slab_to": 1200000, "fixed_amount": 0, "rate_percent_on_excess": 5},
					{"slab_from": 1200000, "slab_to": 2200000, "fixed_amount": 30000, "rate_percent_on_excess": 15},
					{"slab_from": 2200000, "slab_to": 3200000, "fixed_amount": 180000, "rate_percent_on_excess": 25},
					{"slab_from": 3200000, "slab_to": 4100000, "fixed_amount": 430000, "rate_percent_on_excess": 30},
					{"slab_from": 4100000, "slab_to": None, "fixed_amount": 700000, "rate_percent_on_excess": 35},
				],
			}
		)
		doc.insert(ignore_permissions=True)

	# Individual - Salaried slab, TY2027 onwards (Finance Act 2026 table -
	# confirmed; these are the figures that were previously mislabeled as TY2026)
	if frappe.db.exists("Tax Year", "2027") and not frappe.db.exists(
		"Tax Rate Slab", {"taxpayer_category": "Individual - Salaried", "tax_year": "2027"}
	):
		doc = frappe.get_doc(
			{
				"doctype": "Tax Rate Slab",
				"taxpayer_category": "Individual - Salaried",
				"tax_year": "2027",
				"effective_from": "2026-07-01",
				"effective_to": None,
				"section_reference": "12",
				"remarks": SOURCED_ITO_2026,
				"slabs": [
					{"slab_from": 0, "slab_to": 600000, "fixed_amount": 0, "rate_percent_on_excess": 0},
					{"slab_from": 600000, "slab_to": 1200000, "fixed_amount": 0, "rate_percent_on_excess": 1},
					{"slab_from": 1200000, "slab_to": 2200000, "fixed_amount": 6000, "rate_percent_on_excess": 11},
					{"slab_from": 2200000, "slab_to": 3200000, "fixed_amount": 116000, "rate_percent_on_excess": 23},
					{"slab_from": 3200000, "slab_to": 4100000, "fixed_amount": 346000, "rate_percent_on_excess": 30},
					{"slab_from": 4100000, "slab_to": None, "fixed_amount": 616000, "rate_percent_on_excess": 35},
				],
			}
		)
		doc.insert(ignore_permissions=True)

	# Individual - Non-Salaried slab, TY2026 & TY2027 (Finance Act 2023 table;
	# First Schedule Part I, Division I, para (1) - unchanged by FA2025/2026,
	# confirmed via visual PDF check, see EXTRACTION_PROGRESS.md)
	# AOP is explicitly carved out of para (1) by "Subject to clause (2)" and
	# has its OWN separate table (below) - it is not the same as non-salaried
	# individuals, correcting an earlier seed that conflated the two.
	non_salaried_slabs = [
		{"slab_from": 0, "slab_to": 600000, "fixed_amount": 0, "rate_percent_on_excess": 0},
		{"slab_from": 600000, "slab_to": 800000, "fixed_amount": 0, "rate_percent_on_excess": 5},
		{"slab_from": 800000, "slab_to": 1200000, "fixed_amount": 10000, "rate_percent_on_excess": 12.5},
		{"slab_from": 1200000, "slab_to": 2400000, "fixed_amount": 60000, "rate_percent_on_excess": 17.5},
		{"slab_from": 2400000, "slab_to": 3000000, "fixed_amount": 270000, "rate_percent_on_excess": 22.5},
		{"slab_from": 3000000, "slab_to": 4000000, "fixed_amount": 405000, "rate_percent_on_excess": 27.5},
		{"slab_from": 4000000, "slab_to": 6000000, "fixed_amount": 680000, "rate_percent_on_excess": 32.5},
		{"slab_from": 6000000, "slab_to": None, "fixed_amount": 1330000, "rate_percent_on_excess": 35},
	]
	for ty, ef, et in [(tax_year, efrom, eto), ("2027", "2026-07-01", None)]:
		if frappe.db.exists("Tax Year", ty) and not frappe.db.exists(
			"Tax Rate Slab", {"taxpayer_category": "Individual - Non-Salaried", "tax_year": ty}
		):
			frappe.get_doc(
				{
					"doctype": "Tax Rate Slab",
					"taxpayer_category": "Individual - Non-Salaried",
					"tax_year": ty,
					"effective_from": ef,
					"effective_to": et,
					"section_reference": "18",
					"remarks": SOURCED_ITO_2026 + " Table dates to Finance Act 2023, not further amended.",
					"slabs": non_salaried_slabs,
				}
			).insert(ignore_permissions=True)

	# Association of Persons (AOP) slab, TY2026 & TY2027 (Finance Act 2024
	# table; First Schedule Part I, Division I, para (2) - its own table,
	# separate from the non-salaried individual table above)
	aop_slabs = [
		{"slab_from": 0, "slab_to": 600000, "fixed_amount": 0, "rate_percent_on_excess": 0},
		{"slab_from": 600000, "slab_to": 800000, "fixed_amount": 0, "rate_percent_on_excess": 7.5},
		{"slab_from": 800000, "slab_to": 1200000, "fixed_amount": 15000, "rate_percent_on_excess": 15},
		{"slab_from": 1200000, "slab_to": 2400000, "fixed_amount": 75000, "rate_percent_on_excess": 20},
		{"slab_from": 2400000, "slab_to": 3000000, "fixed_amount": 315000, "rate_percent_on_excess": 25},
		{"slab_from": 3000000, "slab_to": 4000000, "fixed_amount": 465000, "rate_percent_on_excess": 30},
		{"slab_from": 4000000, "slab_to": None, "fixed_amount": 765000, "rate_percent_on_excess": 35},
	]
	for ty, ef, et in [(tax_year, efrom, eto), ("2027", "2026-07-01", None)]:
		if frappe.db.exists("Tax Year", ty) and not frappe.db.exists(
			"Tax Rate Slab", {"taxpayer_category": "Association of Persons (AOP)", "tax_year": ty}
		):
			frappe.get_doc(
				{
					"doctype": "Tax Rate Slab",
					"taxpayer_category": "Association of Persons (AOP)",
					"tax_year": ty,
					"effective_from": ef,
					"effective_to": et,
					"section_reference": "18",
					"remarks": SOURCED_ITO_2026 + " Table dates to Finance Act 2024, not further amended.",
					"slabs": aop_slabs,
				}
			).insert(ignore_permissions=True)

	# Company rates: First Schedule Division II's own table explicitly
	# self-labels "Tax Year 2025 / Tax Year 2026 / Tax Year 2027 and onwards"
	# columns for the banking company rate - that explicit year-labelling is
	# trusted over the "Income Tax (Amendment) Act, 2025 ... read as
	# follows: 39%" footnote quote (see EXTRACTION_PROGRESS.md for the
	# resolution rule). "Public Company" and "Private Company" both fall
	# under "any other company" (29%, not year-phased).
	company_remark = SOURCED_ITO_2026 + (
		" Banking rate is phased by tax year per Division II's own table "
		"(explicit Tax Year 2025/2026/2027-onwards columns)."
	)
	company_rates_by_year = {
		tax_year: [("Public Company", 29), ("Private Company", 29), ("Small Company", 20), ("Banking Company", 43)],
		"2027": [("Public Company", 29), ("Private Company", 29), ("Small Company", 20), ("Banking Company", 42)],
	}
	for ty, rows in company_rates_by_year.items():
		if not frappe.db.exists("Tax Year", ty):
			continue
		ef, et = (efrom, eto) if ty == tax_year else ("2026-07-01", None)
		for company_type, rate in rows:
			if not frappe.db.exists("Company Tax Rate", {"company_type": company_type, "tax_year": ty}):
				frappe.get_doc(
					{
						"doctype": "Company Tax Rate",
						"company_type": company_type,
						"tax_year": ty,
						"effective_from": ef,
						"effective_to": et,
						"rate_percent": rate,
						"section_reference": "4",
						"remarks": company_remark,
					}
				).insert(ignore_permissions=True)

	# Super tax (s.4C) - First Schedule Part I, Division IIB, "for tax year
	# 2026 and onwards" column of the Finance Act 2026 table (visually
	# confirmed, red-highlighted = current - see EXTRACTION_PROGRESS.md).
	# The source also carries a SEPARATE flat-10% override for specific
	# categories (banking companies, certain Fifth Schedule Part I persons,
	# fertilizer sellers) once they exceed Rs.150M, and a flat 8% for any
	# other person exceeding Rs.500M NOT in those categories - that override
	# is not modelled here (Super Tax Rate has no per-sector dimension yet),
	# only the general bracket table below.
	super_tax_remark = SOURCED_ITO_2026 + (
		" General bracket table only - does not yet model the separate flat-rate "
		"override for banking companies / Fifth Schedule Part I persons / fertilizer "
		"sellers (10% once income exceeds Rs.150M) or other persons above Rs.500M (8%)."
	)
	for ty, ef, et in [(tax_year, efrom, eto), ("2027", "2026-07-01", None)]:
		if frappe.db.exists("Tax Year", ty) and not frappe.db.exists(
			"Super Tax Rate", {"taxpayer_category": "All", "tax_year": ty}
		):
			frappe.get_doc(
				{
					"doctype": "Super Tax Rate",
					"applicable_section": "4C",
					"taxpayer_category": "All",
					"tax_year": ty,
					"effective_from": ef,
					"effective_to": et,
					"remarks": super_tax_remark,
					"slabs": [
						{"slab_from": 0, "slab_to": 150000000, "rate_percent": 0},
						{"slab_from": 150000000, "slab_to": 200000000, "rate_percent": 1},
						{"slab_from": 200000000, "slab_to": 250000000, "rate_percent": 1.5},
						{"slab_from": 250000000, "slab_to": 300000000, "rate_percent": 2.5},
						{"slab_from": 300000000, "slab_to": 350000000, "rate_percent": 3.5},
						{"slab_from": 350000000, "slab_to": 400000000, "rate_percent": 5.5},
						{"slab_from": 400000000, "slab_to": 500000000, "rate_percent": 7.5},
						{"slab_from": 500000000, "slab_to": None, "rate_percent": 10},
					],
				}
			).insert(ignore_permissions=True)

	# Withholding tax rates.
	# 151 (Division IA, page 538) and 153 (Division III, pages 542-545) are
	# sourced from the Ordinance (see EXTRACTION_PROGRESS.md) and apply to
	# both TY2026 and TY2027 (neither table is year-phased). Everything else
	# below is still an unverified placeholder pending further extraction.
	wht_rows_sourced = [
		# section, payment_nature, recipient, filer, treatment, rate
		("151", "Profit on Debt - Bank/Financial Institution Deposit", "All", "Not Applicable", "Final Tax", 20),
		("151", "Profit on Debt - Government Securities", "Company", "Not Applicable", "Final Tax", 20),
		("151", "Profit on Debt - Government Securities", "Association of Persons (AOP)", "Not Applicable", "Final Tax", 20),
		("151", "Profit on Debt - Other Cases", "All", "Not Applicable", "Final Tax", 15),
		("153", "Goods", "Company", "Not Applicable", "Minimum Tax", 5),
		("153", "Goods", "Individual", "Not Applicable", "Minimum Tax", 5.5),
		("153", "Goods", "Association of Persons (AOP)", "Not Applicable", "Minimum Tax", 5.5),
		("153", "Goods - Toll Manufacturing", "Company", "Not Applicable", "Minimum Tax", 9),
		("153", "Goods - Toll Manufacturing", "Individual", "Not Applicable", "Minimum Tax", 11),
		("153", "Goods - Toll Manufacturing", "Association of Persons (AOP)", "Not Applicable", "Minimum Tax", 11),
		("153", "Services - Independent Professional", "All", "Not Applicable", "Minimum Tax", 15),
		("153", "Services - Advertising (Electronic/Print Media)", "All", "Not Applicable", "Minimum Tax", 1.5),
		("153", "Services - Terminal/Port Operating", "Company", "Not Applicable", "Minimum Tax", 12),
		("153", "Services - Other", "All", "Not Applicable", "Minimum Tax", 14),
	]
	wht_rows_unverified = [
		("149", "Salary", "All", "Not Applicable", "Adjustable / Advance Tax", 0),
		("155", "Rent - Immovable Property", "All", "Filer", "Adjustable / Advance Tax", 10),
		("156", "Prizes and Winnings", "All", "Filer", "Final Tax", 20),
		("236C", "Sale of Immovable Property", "All", "Filer", "Adjustable / Advance Tax", 3),
		("236K", "Purchase of Immovable Property", "All", "Filer", "Adjustable / Advance Tax", 3),
	]

	for section, nature, recipient, filer, treatment, rate in wht_rows_sourced:
		for ty, ef, et in [(tax_year, efrom, eto), ("2027", "2026-07-01", None)]:
			if not frappe.db.exists("Tax Year", ty):
				continue
			if not frappe.db.exists(
				"Withholding Tax Rate",
				{"section": section, "payment_nature": nature, "recipient_category": recipient, "filer_status": filer, "tax_year": ty},
			):
				frappe.get_doc(
					{
						"doctype": "Withholding Tax Rate",
						"section": section,
						"payment_nature": nature,
						"recipient_category": recipient,
						"filer_status": filer,
						"tax_year": ty,
						"effective_from": ef,
						"effective_to": et,
						"rate_percent": rate,
						"tax_treatment": treatment,
						"remarks": SOURCED_ITO_2026,
					}
				).insert(ignore_permissions=True)

	for section, nature, recipient, filer, treatment, rate in wht_rows_unverified:
		if not frappe.db.exists(
			"Withholding Tax Rate",
			{"section": section, "payment_nature": nature, "recipient_category": recipient, "filer_status": filer, "tax_year": tax_year},
		):
			frappe.get_doc(
				{
					"doctype": "Withholding Tax Rate",
					"section": section,
					"payment_nature": nature,
					"recipient_category": recipient,
					"filer_status": filer,
					"tax_year": tax_year,
					"effective_from": efrom,
					"effective_to": eto,
					"rate_percent": rate,
					"tax_treatment": treatment,
					"remarks": UNVERIFIED,
				}
			).insert(ignore_permissions=True)
