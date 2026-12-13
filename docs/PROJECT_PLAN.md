# Project plan – IFRS 17 managed close PoC

Maintained by the `project-manager` agent. Last updated: 2026-12-13.

## 1. Goal

A credible end-to-end demo on synthetic data for insurers, auditors and investors:
`close run --quarter 2027Q4` produces the seven outputs of a quarterly close for a
small non-life insurer (validation report, reserving, IFRS 17 PAA results, journal
entries, disclosures, controlling pack, audit pack). Charter: `CLAUDE.md`.

## 2. Milestones

| # | Milestone | Status | Evidence | Date |
|---|---|---|---|---|
| 0 | Excel prototype (10 policies, PAA → journals → P&L) – not in the original plan | done | `prototype/IFRS17_PAA_prototype_FY2027.xlsx`, `prototype/verify_prototype.py` (21 checks pass, 4 scenarios), commit a71de14 | 2026-12-12 |
| 1 | Schema, synthetic data generator, ingestion + validation report | not started | – | – |
| 2 | Reserving (triangles, chain ladder, BF, bootstrap) | not started | – | – |
| 3 | PAA: LRC, revenue, LIC with discounting and risk adjustment | not started (logic prototyped in Excel) | – | – |
| 4 | Onerous test, loss component, reinsurance held | not started (onerous test prototyped; reinsurance not) | – | – |
| 5 | Journal entries and disclosure tables | not started (prototyped in Excel) | – | – |
| 6 | Controlling pack and Streamlit dashboard | not started | – | – |
| 7 | Audit pack and end-to-end CLI `close run --quarter <YYYYQn>` | not started | – | – |

## 3. Current focus and next actions

| # | Action | Owner |
|---|---|---|
| 1 | Decide the prototype defaults that shape Milestone 1 (template format, claims snapshot layout, company size, expense input) | user |
| 2 | Draft the Milestone 1 plan for approval | project-manager |
| 3 | Start Milestone 1 after the user's OK | main session |

## 4. Decisions waiting for the user

23 open questions in total: the `Open_Questions` sheet of the Excel prototype, and the
DRAFT rows D1–D15 in `docs/DECISIONS.md`. Ranked by what they block:

| # | Decision | Blocks | Who can brief |
|---|---|---|---|
| 1 | Template file format: folder of CSV files (recommended) or one Excel workbook | M1 | main session |
| 2 | Claims data layout: one row per claim per quarter-end (recommended) | M1, M2 | ifrs17-expert |
| 3 | Size of the fictional insurer (policies per year, premium volume) | M1, M2 | ifrs17-expert |
| 4 | Expense input in the template (attributable per line; non-attributable at entity level) and FX rate input | M1 | insurance-accounting-expert |
| 5 | Defer or expense acquisition cash flows (17.59(a)) | M3, M4 | ifrs17-expert |
| 6 | Year-to-date view with `accident_year` past-service basis (IAS 34.28 / 17.B137) | M3, M5 | both experts |
| 7 | Posting design: full posting incl. cash vs adjustment layer on the client's ledger | M5 | insurance-accounting-expert |
| 8 | Claims-handling cost (ULAE) provision in the LIC (B65) | M3 | ifrs17-expert |

## 5. Risks

| Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|
| Open methodology decisions stall milestones | medium | high | Rank decisions by milestone; decide M1 ones first | user / project-manager |
| Synthetic history too thin or too smooth for credible triangles and bootstrap | medium | high | Size the generator for 5 years of quarterly data per line; review with ifrs17-expert in M1 | main session |
| Auditor challenges raised by the experts (ULAE, RA method, onerous allocation) left open at demo time | medium | medium | Keep them visible in the demo as disclosed simplifications | project-manager |
| Work lost in the temporary cloud workspace | low (repo attached) | high | Commit and push at the end of each step | main session |

## 6. Backlog

| Item | Source |
|---|---|
| Export only non-zero journal lines | accounting review, 2026-12-12 |
| Cancellation true-up in the quarter the cancellation is processed | IFRS 17 review, 2026-12-12 |
| Discount curve chosen by currency of the cash flows (17.36) | IFRS 17 review, 2026-12-12 |
| Currency dimension, FX rates and FX postings on journals | accounting review, 2026-12-12 |
| Year-end closing entry and opening-TB control for FY2028 | accounting review, 2026-12-12 |

## 7. Change log

| Date | Change |
|---|---|
| 2026-12-13 | Plan created from the state after the Excel prototype (commit a71de14) |
