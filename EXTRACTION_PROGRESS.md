# Source-document extraction progress (Income Tax Ordinance 2001 + Rules 2002)

Tracks work against the two source PDFs the user provided, so this doesn't
get re-read or re-derived from scratch in a future session. **Read this
file first** before touching either source document again.

## Source files
- `D:\Others\tax_pk\2026724177725705IncomeTaxOrdinanace2001.pdf` — FBR
  Income Tax Manual Part I, **Income Tax Ordinance 2001, amended upto 30
  June 2026** (includes Finance Act 2026 — postdates the assistant's
  training data). 840 pages. Full text extracted to
  `backend/.scratch/ito2001.txt` (gitignored, local only; regenerate with
  `pdftotext -layout "D:/Others/tax_pk/2026724177725705IncomeTaxOrdinanace2001.pdf" "d:/Others/tax_pk/backend/.scratch/ito2001.txt"`).
- `D:\Others\tax_pk\2023112416114319348IncomeTaxRules2002AmendedUpto24.11.2023.pdf`
  — Income Tax Rules 2002, amended upto 24 Nov 2023. 946 pages, 121MB,
  text-extractable (confirmed via a 20-page sample). **Not yet touched
  beyond that confirmation.**

## Extraction method and the resolution rule (read this before extracting anything else)
Plain `pdftotext` flattening loses this document's amendment-diff
typography (bracket nesting, red-highlighted current text). Use
`pymupdf` instead (`pip install pymupdf`) to render specific pages to
PNG and view them directly:
```python
import fitz
doc = fitz.open(r"D:\Others\tax_pk\2026724177725705IncomeTaxOrdinanace2001.pdf")
pix = doc[PAGE_INDEX].get_pixmap(matrix=fitz.Matrix(2.2, 2.2))
pix.save(r"d:\Others\tax_pk\backend\.scratch\pages\pN.png")
```
Use `ito2001.txt` (via grep) only to find approximate page locations,
then always confirm visually. Rendered pages live in
`backend/.scratch/pages/p<N>.png` (gitignored, regenerate on demand).

**Resolution rule for "which side of a substitution is current" (user-clarified):**
Ignore the "substituted by Finance Act X, the substituted text read as
follows" footnote framing as a signal — it's genuinely ambiguous
grammatically and was a dead end. Instead:
1. If the text is red-highlighted, it was touched by the latest Finance
   Act (2026) — treat it as current.
2. If a table explicitly self-labels which tax year(s) it covers (e.g.
   column headers "Tax Year 2026" / "and onwards"), trust that label
   over any other inference.
3. Otherwise, prefer the document's normal/plain body text over text
   that's inside a "the substituted text read as follows" quotation.

## Phase 1 — First Schedule, Division I/II/IIB/III (rates) — STATUS: core rates done
First Schedule spans `ito2001.txt` lines 29404-34048 (Divisions I through
XXVII+, Part IV alone covers ~25 more withholding divisions).

### CONFIRMED and encoded in `setup/install.py` (TY2026 and TY2027 both, unless noted)
- **Individual - Salaried** (Division I para (2), salary >75% of taxable
  income) — pages 507-508: TY2026 (FA2025) 0/5/15/25/30/35% at
  600k/1.2M/2.2M/3.2M/4.1M; TY2027 onwards (FA2026, red) 0/1/11/23/30/35%
  at the same thresholds.
- **Individual - Non-Salaried** (Division I para (1), "subject to clause
  (2)" — AOP is explicitly carved out, this is NOT the AOP table) — page
  505: FA2023 table, 0/5/12.5/17.5/22.5/27.5/32.5/35% at
  600k/800k/1.2M/2.4M/3M/4M/6M.
- **Association of Persons (AOP)** (Division I para (2), its own table)
  — pages 505-506: FA2024 table, 0/7.5/15/20/25/30/35% at
  600k/800k/1.2M/2.4M/3M/4M. Note: professional-firm AOPs prohibited from
  incorporating get 40% instead of 45% on the top slab under the
  *previous* (FA2023) version — not modelled as an exception yet.
- **Company Tax Rate** (Division II) — pages 510-511: Banking Company is
  phased per the table's own "Tax Year 2025/2026/2027 and onwards"
  columns — TY2026 43%, TY2027 42%. Small Company 20%, Any other company
  29% (both years, not phased). "Public Company"/"Private Company" both
  map to "any other company."
- **Super Tax** (s.4C, Division IIB) — pages 512-514: FA2026 table (red),
  "tax year 2026 and onwards" column: 0/1/1.5/2.5/3.5/5.5/7.5/10% at
  150/200/250/300/350/400/500M. Division IIA (banking-only, TY2018-2022)
  is closed/historical, not encoded. **Not modelled**: a separate
  flat-rate override in the source for banking companies / certain Fifth
  Schedule Part I persons / fertilizer sellers (10% once income exceeds
  150M) and other persons above 500M (8%) — Super Tax Rate has no
  per-sector dimension yet.
- **Section 151 - Profit on Debt** (Division IA) — page 538: bank/FI
  deposit yield 20%; Government securities paid to a non-individual
  (Company/AOP) 20%; all other cases 15%.
- **Section 153 - Goods** (Division III para (1)(b)) — page 543: Company
  5% (9% for toll manufacturing); Individual/AOP 5.5% (11% for toll
  manufacturing).
- **Section 153 - Services** (page 545, red-highlighted = FA2026,
  highest confidence of this batch): independent professional services
  (doctors/lawyers/architects/accountants/software engineers/developers
  working independently) 15%; advertising via electronic/print media
  1.5%; terminal and port operating services (companies) 12%; other
  services (catch-all) 14%. No filer/non-filer split found (an earlier
  Finance Act removed that distinction for these clauses per its own
  footnote).

### Still unverified placeholders (untouched this pass)
149 (salary — likely fine as-is, salary WHT is computed via the Division
I slabs directly, not a separate flat rate), 155 (rent), 156 (prizes),
236C/236K (property).

### Not yet read at all
Division III of Part I (dividend tax, s.5 — briefly seen, not fully
extracted) and ~20 more Part IV divisions covering imports, exports,
contracts, brokerage, electricity, telephone, cash withdrawal, vehicles,
etc. Budget as further focused passes, prioritizing whichever sections
the app's users actually need next.

## Phase 2 (not started) — Second Schedule (exemptions), `ito2001.txt`
lines 34048-43442 (~9,400 lines, the largest single chunk).

## Phase 3 (not started) — Third/Fourth/Fifth/Sixth/Seventh Schedules
(depreciation, insurance, petroleum, provident funds, banking) — lines
43442-45525, comparatively short, good follow-up target.

## Phase 4 (not started) — Eighth through Fifteenth Schedules — lines
~46235-49166. Includes the Tenth Schedule (persons not on ATL, relevant
to filer/non-filer modeling). Worth checking what's actually in each
before committing effort.

## Phase 5 (not started) — Main body section text, lines ~1590-29404
(~27,800 lines): rebuild the full `Income Tax Section` master list (all
~240+ sections, not just the ~45-section starter set) from section
headers in the body text (more reliable than the two-column ToC).

## Phase 6 (not started) — Income Tax Rules 2002 (second PDF, 946 pages):
computational/procedural mechanics (perquisite valuation, depreciation
particulars, capital gains on securities computation, specific forms,
and likely the source for "checklists" the user asked about — many
rules specify document/particulars checklists for claiming deductions).
Read the Rules' own table of contents first when this phase starts.

## Bookkeeping / WHT-on-payments features — DONE this session
- **Payment Nature** (doctype, module Tax Rates And Withholding) — new
  user-managed master list (add/remove freely from its list view).
  `Withholding Tax Rate.payment_nature` and `Withholding Tax Deduction.
  payment_nature` were both converted from free-text Data fields to Link
  fields against this, so payment-nature spelling stays consistent
  everywhere. Seeded with the 14 distinct natures already in use.
- **Payment WHT Voucher** (doctype, module Tax Workings) — the
  bookkeeping tool: given payee category/filer status + payment nature/
  section/date/gross amount, auto-resolves rate+treatment via
  `law_engine.get_wht_rate` and computes tax to withhold + net payable
  (with a manual-override checkbox for edge cases). Mirrors the existing
  `Withholding Tax Deduction` (client-as-recipient) from the agent side
  (client-as-payer).
- `law_engine.get_wht_rate` extended with a `recipient_category`
  parameter (falls back to "All" if no exact match) - needed since
  several of the newly-sourced rates differ by payee type.
  `Withholding Tax Deduction` updated to pass the taxpayer's own type/ATL
  status into this automatically.
- **WHT Rate Finder** (report, Tax Rates And Withholding) — pure lookup,
  no record required: filters on section/payment nature/recipient
  category/filer status/as-of date, optional gross amount to compute tax.
- **Payment WHT Summary** (report, Tax Workings) — aggregates Payment WHT
  Vouchers by taxpayer/tax year.
- **Tax Rule Compliance Check** (report, Tax Workings) — flags Income
  Entry / Withholding Tax Deduction / Payment WHT Voucher records where
  no rate/law record could be resolved as of their own date.

## ERPNext integration — DONE this session
Site already has ERPNext installed. Rather than keep bookkeeping fully
separate, added Pakistan-specific custom fields (fixtures/custom_field.json,
all `tax_pk_`-prefixed) to ERPNext's own Supplier, Customer, Purchase
Invoice, Sales Invoice, and Payment Entry: NTN/CNIC, taxpayer category,
filer status, and a default WHT section/payment nature per party. A new
`tax_pk/erpnext_integration.py`, wired via `hooks.py` `doc_events` on
`validate`, auto-resolves the rate/treatment/amount directly on those
native documents as of their posting date - informational only, doesn't
touch ERPNext's own Tax Withholding Category/apply_tds mechanism or post
any GL entry. Degrades silently (never blocks saving) if fields are
blank or ERPNext isn't installed.

## Workspace — root cause found and fixed (superseding the note below)
The fixture-based Workspace was being silently deleted by `bench
migrate`'s orphan-workspace cleanup on this site's Frappe version
(v16.31.0) - confirmed by comparing against `ca_firm`, whose workspaces
suffer the exact same deletion but get recreated every migrate via a
programmatic `ca_firm/setup/workspace.py:create_workspace()` function
(their own hooks.py: "created idempotently... on install and on every
migrate, instead of static fixtures"). Mirrored that exact pattern for
tax_pk in `setup/workspace.py`: a parent "Pakistan Income Tax" workspace
with 6 CHILD workspaces (one per module area, giving real sidebar
sub-navigation instead of one long page), rebuilt (delete then recreate)
on both `after_install` and a new `after_migrate` hook. Critically also
deletes stale `Workspace Sidebar` records for each workspace name after
recreating - the sidebar is "largely autogenerated" per Frappe's own
v16 docs but doesn't reliably refresh without that explicit cleanup.
Removed `fixtures/workspace.json` and dropped "Workspace" from `hooks.py`
fixtures entirely. Also added the documented `add_to_apps_screen` hook
so the app itself shows on v16's Desk apps/app-switcher screen (confirmed
real via Frappe's own docs at docs.frappe.io/framework/user/en/apps-page,
referencing a `has_app_permission` function now added to `setup/install.py`).
Every workspace shortcut's `link_to` was cross-checked programmatically
against real doctype/report names before committing - zero broken links.

## (superseded) Workspace — renamed and rebuilt this session
Renamed from "Tax Practice" to **"Pakistan Income Tax"** (matches the
app title exactly, more distinctive to search for) - `hooks.py`'s
fixture filter updated to match; the old "Tax Practice" record will be
cleaned up automatically by `bench migrate`'s orphan-workspace removal
once this is deployed, no manual deletion needed. Rebuilt with 6 card
groups (Client Management / Tax Law Library / Rates & Withholding / Tax
Workings / Tax Returns & Statements / Reports) covering all 51 doctypes
and all 7 reports, plus 11 top-level shortcuts. Every `link_to` was
cross-checked against actual doctype/report names before committing (a
script comparing the fixture against every doctype/report JSON in the
repo) - no broken links.
