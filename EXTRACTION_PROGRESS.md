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
Status: **Division I & II confirmed and encoded. Super tax (IIA/IIB) and
everything from Division III onward still open.** First Schedule as a
whole spans text lines 29404-34048 of `ito2001.txt` and is enormous
(Divisions I through XXVII+, most of Part IV alone covering the ~27
distinct withholding-tax divisions).

### Method note: flattened text was NOT reliable enough - visual PDF check was needed
Plain `pdftotext` flattening lost the typographic cues (bracket nesting,
red-highlighted current text) that make this document's amendment-diff
format parseable. Installed `pymupdf` (`pip install pymupdf`) and
rendered specific pages to PNG (`fitz.open(...).load_page(i).get_pixmap()`)
to view them directly - this resolved every ambiguity below. **For any
future page in this document, prefer this method over reading
`ito2001.txt` for anything with multiple overlapping amendments** - use
the .txt file to find approximate line/page locations via grep, then
render+view the actual page(s) to confirm. The manual highlights
currently-active text in red where it was touched by the latest Finance
Act, which is a strong visual signal once you can see it.

Rendered pages live in `backend/.scratch/pages/p<N>.png` (gitignored,
local only, regenerate on demand - see the script pattern above).

### CONFIRMED (visually verified against the actual PDF pages)
- **Individual - Salaried** (First Schedule Part I, Division I, para (2)
  - salary > 75% of taxable income, confirmed correct; the "50%" figure
  seen in early scans was itself old historical footnote text, not
  current) - pages 507-508 (PDF index 526-527):
  - TY2026 (Finance Act 2025 table): 0-600k 0%; 600k-1.2M 5%; 1.2M-2.2M
    Rs.30,000+15%; 2.2M-3.2M Rs.180,000+25%; 3.2M-4.1M Rs.430,000+30%;
    >4.1M Rs.700,000+35%.
  - TY2027 onwards (Finance Act 2026 table, shown in red = current):
    0-600k 0%; 600k-1.2M 1%; 1.2M-2.2M Rs.6,000+11%; 2.2M-3.2M
    Rs.116,000+23%; 3.2M-4.1M Rs.346,000+30%; >4.1M Rs.616,000+35%.
  - **Encoded correctly in `setup/install.py`** (both TY2026 and TY2027
    records).
- **Individual - Non-Salaried** (para (1), "subject to clause (2)" -
  AOP is explicitly carved OUT of this paragraph, it is NOT the same
  table as AOP) - page 505 (PDF index 523), Finance Act 2023 table, not
  further amended: 0-600k 0%; 600k-800k 5%; 800k-1.2M Rs.10,000+12.5%;
  1.2M-2.4M Rs.60,000+17.5%; 2.4M-3M Rs.270,000+22.5%; 3M-4M
  Rs.405,000+27.5%; 4M-6M Rs.680,000+32.5%; >6M Rs.1,330,000+35%.
  **Encoded correctly** (TY2026 and TY2027, identical - unchanged since
  FA2023).
- **Association of Persons (AOP)** (para (2), its own separate table -
  an earlier extraction pass incorrectly conflated this with "Individual
  - Non-Salaried"; they are different tables) - pages 505-506 (PDF index
  523-524), Finance Act 2024 table, not further amended: 0-600k 0%;
  600k-800k 7.5%; 800k-1.2M Rs.15,000+15%; 1.2M-2.4M Rs.75,000+20%;
  2.4M-3M Rs.315,000+25%; 3M-4M Rs.465,000+30%; >4M Rs.765,000+35%. Note:
  professional-firm AOPs prohibited from incorporating get a reduced top
  rate (40% instead of 45%) under the *previous* (FA2023) version of this
  table - not yet modelled as an exception, flagged for a future pass.
  **Encoded correctly** (TY2026 and TY2027, identical - unchanged since
  FA2024).
- **Company tax rates** (Division II) - pages 510-511 (PDF index
  528-529): Division II's own table (introduced by Finance Act 2022) set
  a TY2025/26/27-*phased* banking rate (44%/43%/42%), Small Company 20%,
  Any other company 29% - but that specific table was itself later
  replaced by **The Income Tax (Amendment) Act, 2025 (Act No. XIII of
  2025)** with a flat, non-phased rate: Banking 39%, Small 20%, Any other
  29%. This matches what was already seeded from memory in Milestone 2 -
  **confirmed correct, no number change needed**, only upgraded the
  remarks from UNVERIFIED to a proper citation and added TY2027 records.
  "Public Company" and "Private Company" both fall under "any other
  company" (29%) - the doctype's split between them is presentational,
  the source doesn't distinguish them.

- **Super Tax (s.4C, Division IIB)** - pages 512-514 (PDF index 530-532):
  Division IIA (banking-company-only super tax, TY2018-2022) is fully
  closed/historical (`]]` closing bracket, page 512) - not current, not
  encoded. Division IIB "Super Tax on high earning persons" (s.4C) is the
  regime that matters now - Finance Act 2026 table (red = current),
  "for tax year 2026 and onwards" column: <=150M 0%; 150-200M 1%;
  200-250M 1.5%; 250-300M 2.5%; 300-350M 3.5%; 350-400M 5.5%; 400-500M
  7.5%; >500M 10%. **Encoded correctly** (TY2026 and TY2027, identical -
  the table's own column header already says "and onwards", not
  inferred). Note: the source ALSO has a separate flat-rate override
  table for banking companies / certain Fifth Schedule Part I persons /
  fertilizer sellers (flat 10% once income exceeds Rs.150M) and any other
  person exceeding Rs.500M (flat 8%) - **not modelled**, since Super Tax
  Rate has no per-sector dimension yet. Flagged in the seed remarks.

### Still open - Part II/III/IV withholding divisions (sections 148-236)
Attempted section 151 (profit on debt) and 153 (goods/services) this
pass and hit a **genuine interpretive limit worth understanding before
continuing**, documented here so it isn't re-discovered the hard way:

**The "which side of a substitution is current" question doesn't have
one universal answer in this document.** For Division I salaried rates,
red highlighting settled it unambiguously. For Non-Salaried/AOP, there
was exactly one footnote with nothing after it, so "last mentioned wins"
settled it regardless of direction. For company rates, chronology (a
named 2025 Amendment Act postdating the 2022 Finance Act table) plus
independent prior knowledge (39% flat banking rate is well-established)
converged on one answer. **For s.153 goods (First Schedule Part III,
Division III, pages 542-543) and s.151 profit on debt (Division IA, page
538), neither red highlighting nor a clean single-footnote chain nor
strong independent corroboration was available** - there's a single
footnote number shared between visible main-body text and its own
footnote block, and "Clause substituted by Finance Act X. The
substituted clause read as follows: [text]" is genuinely ambiguous
grammatically: it could mean "[text] is what FA-X introduced" (my
working assumption elsewhere) or "[text] is what existed before FA-X
replaced it." Both readings produced plausible-looking numbers for
s.153, so **neither was encoded** - the app's existing UNVERIFIED
placeholder figures for 151 and 153 were left untouched rather than
overwritten with an unconfirmed guess dressed up as "sourced."

Two candidate readings found for section 153 goods (for the record, not
encoded): (a) company 5% / other 5.5% flat (matches a well-established
public figure and an FA2015 footnote's own stated 4%/4.5% predecessor,
which is a sane progression), or (b) company 9% (toll)/5% (other),
non-company 11% (toll)/5.5% (other) - a toll-manufacturing carve-out on
top of (a)'s base rates. (b) is plausible as the more recent/complete
version since it's a strict refinement of (a) rather than a contradiction
of it, but this is a guess, not a finding.

**Recommended way to actually resolve this class of ambiguity**: open
the source PDF directly (not through this pipeline) and look at the
ACTUAL bracket nesting depth and any color/strikethrough Adobe Reader
renders that `pymupdf`'s flat pixmap capture may still be losing, or
cross-reference a live FBR withholding tax rate card / a current IRIS
"tax rates" publication for section 153 specifically, which will settle
it in one lookup instead of drafting-archaeology.

Sections not yet attempted at all: 149 salary (likely fine as-is - salary
WHT is computed via the Division I slabs directly, not a separate flat
rate, matching what's already in the seed), 155 rent, 156 prizes, 236C/
236K property, and the ~20 remaining Part IV divisions (imports, exports,
dividends already partially seen at Division III of Part I, contracts,
brokerage, electricity, telephone, cash withdrawal, vehicles, etc).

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
