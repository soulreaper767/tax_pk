# Tax PK — Pakistan Income Tax Practice Management

A Frappe v16 app for tax consultants managing clients' Pakistani income tax
affairs: client profiling, a date-versioned Income Tax Ordinance 2001
law/rate engine, and (in later milestones) workings, statements and returns.

See `DATA_STATUS.md` for exactly what is seeded vs. still pending. As of
Milestone 2, the app's structure and computation logic are functionally
complete end to end (client intake -> workings -> return/wealth statement
computation -> reports/dashboard); what remains is populating accurate rate
data, which the user is supplying separately.

## Before installing on a site that already has other apps

Frappe `Module Def` names are global per site, not scoped per app — two apps
cannot both register a module with the same name. This app originally used a
module called "Client Management", which collided with an existing module of
the same name from another installed app on one deployment and aborted the
install partway through. It's now namespaced as **Tax Client Management**.
The other four module names (`Tax Law Library`, `Tax Rates And Withholding`,
`Tax Workings`, `Tax Returns`) are unverified against any other apps already
on your site — if you have other custom apps installed, check their
`modules.txt` for a collision before running `install-app`.

If an install ever fails partway through (check for a "Duplicate entry ...
for key 'PRIMARY'" error on `Module Def`), **do not run `bench migrate`
afterward without first checking whether the failure left any other app's
doctypes/workspaces in an inconsistent state** — Frappe's migrate step
deletes doctypes/workspaces it considers "orphaned," and a partially-failed
install can make it misidentify data belonging to a different app as
orphaned. `bench migrate` takes an automatic backup before applying schema
changes unless you pass `--skip-backup`; check
`sites/<site>/private/backups/` if you need to confirm nothing else was
affected.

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
   Taxpayer, Income Tax Return, Wealth Statement, Tax Year, Income Tax
   Section, Withholding Tax Rate, Finance Act, and the Practice Dashboard.
2. `bench --site <site> console`, then:
   ```python
   from tax_pk.law_engine import get_wht_rate
   get_wht_rate("153", "2026-01-15", payment_nature="Goods", filer_status="Filer")
   ```
   should return the seeded TY2026 rate record for section 153 (Goods,
   Filer) — confirming the as-of-date resolver works end to end.
3. Create a Taxpayer, an Income Entry or two against it for TY2026, then a
   Taxpayer Questionnaire Response (Resolve Applicable Provisions) and an
   Income Tax Return (Compute Return) — confirms the workings-to-return
   pipeline runs without error even before real rate data is loaded.
4. **Every seeded rate figure (slabs, company rate, super tax, withholding
   rates) is marked `UNVERIFIED` in its Remarks field**, and several
   computations (minimum tax, final-tax-regime segregation) are documented
   simplifications — see `DATA_STATUS.md` before relying on a computed
   number for a real client.

## Architecture

Every law-derived fact (a section's text, a withholding rate, a slab, an
exemption...) is a record with `effective_from` / `effective_to`. A single
helper, `tax_pk.law_engine.get_effective_record(doctype, filters, as_of_date)`,
resolves "what applied on date X" for any of them — so a transaction dated
any day between 1 Jul 2018 and 30 Jun 2027 gets the treatment that actually
applied that day, not whatever is currently in force. `tax_pk.tax_computation`
holds the actual arithmetic (slab application, income aggregation, super/
minimum tax) built on top of that resolver, kept separate from doctype
controllers.

Modules:
- **Tax Law Library** — Tax Year, Income Tax Section, Section Provision
  Version, Finance Act, SRO, Circular, Case Law Reference, Tax Schedule,
  plus the **Law Explorer** report
- **Tax Rates And Withholding** — Tax Rate Slab, Company Tax Rate, Super Tax
  Rate, Withholding Tax Rate, Tax Credit Rule, Exemption Rule, Penalty Rule,
  Default Surcharge Rate, Depreciation Rate, Property Valuation Table,
  Statutory Due Date
- **Tax Client Management** — Taxpayer (with automated residential-status
  determination per s.82/83/84 and permanent-establishment tracking per
  s.2(41)), Taxpayer Questionnaire Template/Response (per-tax-year intake
  that resolves which sections apply to a given client), Industry Sector,
  Engagement
- **Tax Workings** — Income Entry, Expense Entry, Withholding Tax Deduction,
  Asset Register, Liability Register, Advance Tax Payment (s.147): the
  per-client, per-tax-year transactional records that feed a return
- **Tax Returns** — Income Tax Return (with a Compute Return engine and a
  Draft -> Under Review -> Filed -> Revised review workflow), Wealth
  Statement (with s.111 unexplained-income reconciliation), Withholding
  Statement (s.165/165A, for clients who are themselves withholding
  agents), plus the Tax Computation Summary / WHT Reconciliation / Filing
  Due Date Tracker reports, a practice Dashboard, and print formats for
  the Return and Wealth Statement
