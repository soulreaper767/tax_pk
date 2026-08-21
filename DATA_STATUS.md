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

## Milestone 2 (Tax Workings, Returns & Statements, Reports/Dashboards)
Structure and computation logic are now fully built (Income Entry, Expense
Entry, Withholding Tax Deduction, Asset/Liability Register, Advance Tax
Payment, Income Tax Return, Wealth Statement, Withholding Statement, plus
`tax_pk/tax_computation.py`, 4 reports, a dashboard, 2 print formats, and a
review workflow on Income Tax Return). No new rate data was added — this
milestone is pure functionality per the user's instruction ("build the full
functions and modules first, then I will give you the latest rates").

Known gaps in the computation engine, to be aware of before relying on a
computed return:
- `compute_minimum_tax()` looks for a Withholding Tax Rate record filed
  under section "113" as a stand-in for a proper turnover-based minimum tax
  table — **no such record is seeded**, so minimum tax currently always
  computes as 0 / "not found" until one is added.
- `compute_super_tax()` and `compute_tax_liability()` will likewise return
  0 with a "no rate found" note for any tax year/category that has no
  matching Tax Rate Slab / Company Tax Rate / Super Tax Rate record — only
  the small TY2026 worked example from Milestone 1 currently resolves.
- Total taxable income is computed as the sum of **all** heads under the
  normal tax regime — the engine does not yet auto-detect and exclude
  income that is actually subject to a separate final-tax regime (e.g.
  certain capital gains, prizes, dividends already fully discharged via
  withholding). Flag such cases manually in the Return's Remarks field.
- Statutory Due Date has no seeded records for any tax year (filing
  deadlines are exactly the kind of figure the user will supply, since FBR
  routinely extends them by SRO/circular) — Filing Due Date Tracker will
  show blank due dates until these are added.
- Tax Credit Rule availability is listed automatically on Compute, but the
  actual claimable amount per credit still requires manual entry by the
  consultant — the engine does not compute donation/investment caps.

## Explicitly out of scope still
Compliance calendar / FBR notice tracker / appeal case tracker, any
FBR/IRIS API integration (ATL live lookup, e-filing), and the remaining
~195 Income Tax Sections not yet in the starter set.
