# Data population status

Tracks what's actually populated vs. still a structural placeholder, so a
future session (or a future you) knows where to resume. Update this file as
data gets filled in.

## Seeded (high confidence — calendar/structural facts)
- Tax Year: TY2019 - TY2027, correct 1 Jul-30 Jun boundaries
- Finance Act: header records for 2018-2026 (year/title/nominal effective
  date only — **no section-by-section change log yet**; exact assent dates
  are placeholders, need verification)
- Law Chapter: the 13 ITO 2001 chapters (I-XIII)
- Income Tax Section: ~45 of the most commonly used sections (charging,
  heads of income, residency, PE, withholding, procedure, penalty, appeal)
  with correct number/title/head-of-income/section-type. **Not exhaustive**
  — ITO 2001 has ~240 sections; this is a starter set for the sections a
  practice will touch most often.
- Tax Schedule: First-Seventh Schedule (headers only, no entries yet)
- Industry Sector: 11 common sectors

## Seeded but UNVERIFIED (flagged in each record's Remarks field)
Only for TY2026 (1 Jul 2025 - 30 Jun 2026), as a proof-of-concept that the
as-of-date engine resolves correctly end to end:
- Tax Rate Slab: Individual - Salaried, Individual - Non-Salaried
- Company Tax Rate: Public/Private/Small/Banking Company
- Super Tax Rate (s.4C): 8-bracket structure
- Withholding Tax Rate: 149, 151, 153, 155, 156, 236C, 236K (10 rows total)

**Every one of these needs a Tax Manager to confirm the actual figures
against the Finance Act 2025/2026 text (and any amending SROs) before use
with a real client.** These figures were recalled from training data, not
looked up live, and Finance Act 2026 in particular postdates the assistant's
training cutoff.

## Not yet populated (empty structure, ready for data entry)
- Section Provision Version — no dated text/treatment records yet for any
  section across any year
- SRO, Circular, Case Law Reference — no records
- Tax Schedule Entry — no entries under any schedule
- Tax Credit Rule, Exemption Rule, Penalty Rule, Default Surcharge Rate,
  Depreciation Rate, Property Valuation Table, Statutory Due Date — no
  records for any year
- TY2019-TY2025 and TY2027 — none of the above rate doctypes populated at
  all for these years (only TY2026 has the small worked example)

## Explicitly out of scope for this milestone (see project plan)
Transactions/workings, Income Tax Return / Wealth Statement / Withholding
Statement doctypes, reports/print formats/dashboards beyond the workspace,
and the remaining ~200 Income Tax Sections.
