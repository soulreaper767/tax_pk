# Source-document extraction progress (Income Tax Ordinance 2001 + Rules 2002)

Tracks work against the two source PDFs the user provided, so this doesn't
get re-read or re-derived from scratch in a future session. **Read this
file first** before touching either source document again.

## Source files
- `D:\Others\tax_pk\2026724177725705IncomeTaxOrdinanace2001.pdf` — FBR
  Income Tax Manual Part I, **Income Tax Ordinance 2001, amended upto 30
  June 2026** (i.e. includes Finance Act 2026 — postdates the assistant's
  training data, this is the authoritative current text). 840 pages.
  Full text extracted to `backend/.scratch/ito2001.txt` (49,166 lines,
  via `pdftotext -layout`). **That .scratch file is gitignored/local only
  — regenerate with the command below if it's missing:**
  ```
  pdftotext -layout "D:/Others/tax_pk/2026724177725705IncomeTaxOrdinanace2001.pdf" "d:/Others/tax_pk/backend/.scratch/ito2001.txt"
  ```
- `D:\Others\tax_pk\2023112416114319348IncomeTaxRules2002AmendedUpto24.11.2023.pdf`
  — Income Tax Rules 2002, amended upto 24 Nov 2023. 946 pages, 121MB,
  text-extractable (confirmed via a 20-page sample). **Not yet touched
  beyond that confirmation.**

## Important caveat about this extraction method
`pdftotext` flattens the PDF's legislative-diff typography (superscript
footnote markers, strikethrough for repealed text, bracket nesting) into
plain text. Pakistani statute drafting shows amendment history inline —
e.g. "1[TABLE...]" is current text, followed later by "1 Table substituted
by the Finance Act, 2025. The substituted Table read as follows: [old
table]" documenting what it replaced. This is normally unambiguous when
you can SEE the formatting, but in flattened text, footnote reference
numbers reset per section/block, so two different "1"s in different
tables are unrelated - it's easy to misattribute which table is current
when a provision has been amended by *multiple* overlapping instruments
(e.g. company tax rate below, which a Finance Act change AND a separate
"Income Tax (Amendment) Act, 2025" both touched). **Where this ambiguity
exists, it's flagged below as UNRESOLVED rather than guessed at** - do
not fill these in without visually checking the actual PDF pages (open
the PDF directly and look at the real typography) or asking the user.

## Phase 1 — First Schedule, Division I-IIB (individual/AOP/company/super tax)
Status: **partially done, stopped here**. First Schedule as a whole spans
text lines 29404-34048 of `ito2001.txt` and is enormous (Divisions I
through XXVII+, most of Part IV alone covering the ~27 distinct
withholding-tax divisions) - only Divisions I-IIB were read this pass.

### CONFIRMED (high confidence, cleanly dated, no conflicting later footnote)
- **Individual - Salaried** (income tax manual's own threshold language:
  salary > 75% of taxable income - confirms the app's existing
  assumption, the "50%" figure seen at line ~29445 was itself older
  historical footnote text, not current):
  - TY2026 (Finance Act 2025 table, source line 29740-29768): 0-600k 0%;
    600k-1.2M 5%; 1.2M-2.2M Rs.30,000+15%; 2.2M-3.2M Rs.180,000+25%;
    3.2M-4.1M Rs.430,000+30%; >4.1M Rs.700,000+35%.
  - TY2027 onwards (Finance Act 2026 table, source line 29770-29796):
    0-600k 0%; 600k-1.2M 1%; 1.2M-2.2M Rs.6,000+11%; 2.2M-3.2M
    Rs.116,000+23%; 3.2M-4.1M Rs.346,000+30%; >4.1M Rs.616,000+35%.
  - **These exact figures were already seeded in `setup/install.py` under
    "TY2026"** - they are correct numbers but WRONG YEAR. They belong to
    TY2027, not TY2026. TY2026 should carry the FA2025 table above
    instead. **Not yet fixed in code - do this first in Phase 1
    continuation.**

### UNRESOLVED / needs visual PDF check before encoding
- **Individual - Non-Salaried vs Association of Persons**: the source
  text around lines 29470-29600 has (at least) two candidate tables and
  it's not yet cleanly established which is "individual non-salaried
  current", which is "AOP current", and which are historical. Needs a
  re-read with the ambiguity above in mind, or a visual check.
- **Company tax rates (Division II, ~line 29935-30037)**: found a table
  with columns for TY2025/TY2026/TY2027-onwards showing Banking Company
  at 44%/43%/42%, Small Company 20%, Any other company 29% - but ALSO
  found (line 30023) a table explicitly labeled as superseded by "The
  Income Tax (Amendment) Act, 2025 (Act No. XIII of 2025)" showing
  Banking 39%, Small 20%, Any other 29%. Can't determine from flattened
  text which one is actually in force as of 30 June 2026 - the amendment
  act might have come AFTER and reverted the Finance-Act-2022 forward
  schedule, or the reverse. **Needs visual confirmation.**
- **Super Tax (Division IIA/IIB, line ~30040-30268)**: skimmed only,
  table structure garbled by column extraction (banking vs non-banking
  rows, TY2018-2022+ columns). Not yet reliably parsed.

### Not yet read at all
- Rest of First Schedule: Division III onwards through Division XXVII+
  (source lines ~30268-34048) - this is where almost all of Chapter X's
  withholding-tax rates live (sections 148-236, dividends, profit on
  debt, contracts, imports/exports, property, prizes, brokerage,
  electricity, telephone, cash withdrawal, vehicles, etc.) It's the
  single largest and most valuable remaining chunk, and the biggest
  effort - budget a dedicated phase for it, probably split further by
  Division range rather than attempted in one sitting.

## Phase 2 (not started) — Second Schedule (exemptions), source lines
34048-43442 (~9,400 lines - the largest single chunk in the document).

## Phase 3 (not started) — Third/Fourth/Fifth/Sixth/Seventh Schedules
(depreciation, insurance, petroleum, provident funds, banking) - source
lines 43442-45525, comparatively short and self-contained, good
follow-up target.

## Phase 4 (not started) — Eighth through Fifteenth Schedules (source
lines ~46235-49166): includes the Tenth Schedule (persons not on ATL,
relevant to filer/non-filer modeling) and others - worth checking what's
actually in each before committing effort.

## Phase 5 (not started) — Main body section text (source lines
~1590-29404, ~27,800 lines): rebuilding the full accurate
`Income Tax Section` master list (all ~240+ sections, not just the ~45
in the current starter set) from section headers in the body text
(more reliable than the two-column, harder-to-parse Table of Contents at
the very start of the document).

## Phase 6 (not started) — Income Tax Rules 2002 (second PDF, 946 pages):
computational/procedural mechanics referenced by the Ordinance (perquisite
valuation, depreciation particulars, capital gains on securities
computation, specific forms). Not yet scoped in detail - read the Rules'
own table of contents first when this phase starts.

## "Checklists" (user's original ask, not yet addressed)
User asked for "various checklists" - not yet clear whether this means a
new Compliance Checklist doctype, or content within Rules 2002 (many
rules specify document/particulars checklists for claiming deductions,
e.g. depreciation particulars). Clarify scope when this phase starts.
