# Tax PK — Pakistan Income Tax Practice Management

A Frappe v16 app for tax consultants managing clients' Pakistani income tax
affairs: client profiling, a date-versioned Income Tax Ordinance 2001
law/rate engine, and (in later milestones) workings, statements and returns.

This is the **foundation build** — see `DATA_STATUS.md` for exactly what is
seeded vs. still pending, and the plan history in this repo's commits for the
phased roadmap (transactions/workings, returns/statements, reports, full
9-year data population are deliberately not built yet).

## Install (on your bench)

```bash
cd frappe-bench
git clone https://github.com/soulreaper767/tax_pk.git apps/tax_pk
bench --site <your-site> install-app tax_pk
bench --site <your-site> migrate
```

`after_install` seeds Tax Years (TY2019-TY2027), Finance Act headers
(2018-2026), core Income Tax Section identities, Tax Schedules, Industry
Sectors, and a small illustrative TY2026 rate/slab/withholding example.

## What to check after install

1. The **Tax Practice** workspace appears in the sidebar with shortcuts to
   Taxpayer, Tax Year, Income Tax Section, Withholding Tax Rate and Finance
   Act.
2. `bench --site <site> console`, then:
   ```python
   from tax_pk.law_engine import get_wht_rate
   get_wht_rate("153", "2026-01-15", payment_nature="Goods", filer_status="Filer")
   ```
   should return the seeded TY2026 rate record for section 153 (Goods,
   Filer) — confirming the as-of-date resolver works end to end.
3. **Every seeded rate figure (slabs, company rate, super tax, withholding
   rates) is marked `UNVERIFIED` in its Remarks field.** These are a
   structural proof-of-concept, not confirmed law — a Tax Manager must
   verify each one against the actual Finance Act / SRO text (or supply the
   correct figures) before any client-facing use.

## Architecture

Every law-derived fact (a section's text, a withholding rate, a slab, an
exemption...) is a record with `effective_from` / `effective_to`. A single
helper, `tax_pk.law_engine.get_effective_record(doctype, filters, as_of_date)`,
resolves "what applied on date X" for any of them — so a transaction dated
any day between 1 Jul 2018 and 30 Jun 2027 gets the treatment that actually
applied that day, not whatever is currently in force.

Modules:
- **Tax Law Library** — Tax Year, Income Tax Section, Section Provision
  Version, Finance Act, SRO, Circular, Case Law Reference, Tax Schedule
- **Tax Rates And Withholding** — Tax Rate Slab, Company Tax Rate, Super Tax
  Rate, Withholding Tax Rate, Tax Credit Rule, Exemption Rule, Penalty Rule,
  Default Surcharge Rate, Depreciation Rate, Property Valuation Table,
  Statutory Due Date
- **Client Management** — Taxpayer (with automated residential-status
  determination per s.82/83/84 and permanent-establishment tracking per
  s.2(41)), Taxpayer Questionnaire Template/Response (per-tax-year intake
  that resolves which sections apply to a given client), Industry Sector,
  Engagement
