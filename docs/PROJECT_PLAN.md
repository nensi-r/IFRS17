# Project plan – finance engine for small non-life insurers (IFRS 17 managed close PoC)

Maintained by the `project-manager` agent. Last updated: 2026-12-13.
Built from the inputs of `ifrs17-expert` (actuarial modules 1–15) and
`insurance-accounting-expert` (finance modules F1–F12), both dated 2026-12-13.

## 1. Goal

One **finance engine** for a small non-life insurer, run end to end on synthetic data:
premium and claims data → reserving → IFRS 17 PAA → journal postings → trial balance,
P&L and balance sheet → controlling, plus an audit pack. All business events go into one
shared **event ledger** (an append-only list of dated events: premium billed, received,
claim paid, …), whether they come from the standard template or, later, from a thin
premium & claims admin module. The demo stays `close run --quarter 2027Q4` for insurers,
auditors and investors. The charter (`CLAUDE.md`) is unchanged; it needs an update only
if you approve the scope change in decision 1.

## 2. Milestones

Five phases. The numbers M1–M7 are the ones from the charter; M5 is split in two (5a, 5b)
because it is the largest step; M8 is new and depends on decision 1.

| # | Milestone | Phase | Size | Depends on | Status | Evidence | Date |
|---|---|---|---|---|---|---|---|
| 0 | Excel prototype (10 policies, PAA → journals → P&L) | – | – | – | done | Prototype workbook and its check script (`prototype/`): 21 checks pass in all scenarios, re-run 2026-12-13; commit a71de14 | 2026-12-12 |
| 1 | Data model, event ledger, synthetic generator, ingestion + validation report | A Foundation | L | decisions 1–8 | not started | – | – |
| 2 | Reserving: triangles, chain ladder, BF, bootstrap | B Actuarial core | M | M1 | not started | – | – |
| 3 | PAA: LRC, revenue, LIC with discounting, risk adjustment, IFIE/OCI | B Actuarial core | L | M2 | not started (logic prototyped) | – | – |
| 4 | Onerous test, loss component, reinsurance held (incl. its postings) | B Actuarial core | L | M3 | not started | – | – |
| 5a | Posting engine, period control, carry-forward, TB / P&L / balance sheet, export | C Finance | L | M3, M4 | not started (prototyped) | – | – |
| 5b | FX and IFRS 17 disclosure tables | C Finance | M | M5a | not started | – | – |
| 6 | Controlling pack, actuarial report, Streamlit dashboard | D Management & audit | M | M5a | not started | – | – |
| 7 | Reconciliations, close calendar + release gate, audit pack, end-to-end CLI | D Management & audit | M | M5–M6 | not started | – | – |
| 8 | Premium & claims admin module (thin: data capture, not a certified book of record) | E Front end | M–L | M7, **decision 1 = (c) or (a)** | not started | – | – |

Sizes are the experts' rough estimates (S/M/L), not dates. No calendar dates are set.

### What each milestone delivers and how we check it by hand

Module numbers: 1–15 = ifrs17-expert, F1–F12 = insurance-accounting-expert.

**M1 – Foundation** (modules 1, 2, F1)
- Delivers: versioned policies; premium, commission, claim and payment events with
  effective and booking date; quarter-end snapshots built from events and then frozen;
  treaty, curve and FX-rate inputs; validation report; synthetic generator (frequency–
  severity, reporting delays, bodily-injury tail, earthquake event, EUR share,
  cancellations, instalments, QS/XoL, plus injected exceptions such as unmatched receipts,
  late cancellations, overdue instalments).
- Checks: every template row becomes exactly one event, counts and totals reconcile;
  snapshots rebuilt from events tie to the template; same seed → same SHA-256 of every
  file; chain ladder on the generated data recovers the generator's "true" ultimates
  within a tolerance.

**M2 – Reserving** (modules 3, 4, 5)
- Delivers: paid / incurred / count triangles (accident quarter × development quarter,
  plus annual, at fixed FX); chain ladder, BF, tail factor, method per line; ODP bootstrap.
- Checks: 3-claim triangle built by hand. Chain ladder 3×3 cumulative paid
  [100, 150, 165 / 110, 165 / 120] → factors **1.5** and **1.1**, unpaid **94.50**.
  Bootstrap mean ≈ chain-ladder unpaid; reruns identical (fixed seed).

**M3 – PAA measurement** (modules 6, 7, 8, 9, 12)
- Delivers: payout pattern and discounting (curve per currency, rate locked per accident
  quarter, 17.59(b) test); risk adjustment from the bootstrap; LRC / revenue / IACF for
  many cohorts; LIC roll-forward (current vs past service, unwind, rate change, ULAE, FX);
  IFIE with the OCI option.
- Checks: 100 paid at t = 1 and 100 at t = 2, flat 4% → PV **188.61**; open + incurred +
  unwind − paid = close; rate shift over 2 quarters → P&L at locked-in rate, difference
  in OCI. Prototype regression (prototype assumptions): revenue **3.6m / 5.46m / 7.59m /
  8.05m** (Q1–Q4), TPL PV **6,234,871**, RA **752,644**; RA formula of the prototype as test
  oracle.

**M4 – Onerous test and reinsurance held** (modules 10, 11, F9)
- Delivers: onerous test and loss component; reinsurance held (QS, XoL, loss-recovery
  component, non-performance, reinstatements); separate reinsurance asset accounts
  (1500/2500) and settlement balances.
- Checks: prototype ELR 85% → loss component **148,292**; one property policy under a 50%
  QS; one TPL claim through an XoL layer.

**M5a – Ledger and statements** (module 13, F2, F3, F4, F6, F7)
- Delivers: chart-of-accounts and mapping loader; movement-based posting engine into the
  engine's own GL; period lock, corrections in the open period, year-end close to
  retained earnings 3100, opening-TB control; quarter-to-quarter carry-forward (closing
  Q(n) = opening Q(n+1), locked) and transition; TB, P&L, balance sheet from CoA report
  lines; CSV/Excel export (non-zero lines, summary sheet with control totals).
- Checks: an unmapped, duplicate or unknown key fails the run (no suspense account);
  re-run gives a byte-identical export; one policy, premium 1,200 → Q1 revenue **295.89**
  (pro rata by days); FY profit **300** lands in 3100 and the FY2028 opening P&L accounts
  are zero.

**M5b – FX and disclosures** (F8, module 14)
- Delivers: IAS 21 / 17.30 retranslation at closing rate; 17.100 / 103 / 105
  reconciliations for issued and held; 17.117–120; 17.128 sensitivity; 17.130 claims
  development gross and net (undiscounted, reconciled to the LIC).
- Checks: EUR 1,000 LRC at rate 100, closing rate 98 → FX gain **2,000** (Dr LRC, Cr FX);
  roll-forwards tie to the balance sheet.

**M6 – Controlling** (F10, F11, module 15, dashboard)
- Delivers: expense allocation (controlling only, never the GL); plan vs actual by line
  and quarter, variance table, KPIs; actuarial report (actual vs expected, IBNR movement);
  Streamlit dashboard.
- Checks: overhead 300 allocated by revenue 600/300/100 → **180 / 90 / 30**; revenue 1,100,
  claims 770, expenses 220 → LR **70%**, ER **20%**, CR **90%**, ISR **110**; actuarial
  report movements tie.

**M7 – Close and audit pack** (F5, F12, audit pack, CLI)
- Delivers: sub-ledger-to-GL reconciliation; close checklist; journals released only when
  all checks pass; sign-off fields; run manifest (run id, git hash, parameters, SHA-256 of
  inputs, row counts, control totals, outputs); `close run --quarter <YYYYQn>`.
- Checks: the 21 prototype checks, plus clearing account = 0, event ledger cash = GL
  cash, opening TB = prior closing TB; premiums in template = premiums in results.

**M8 – Thin admin module** (only if decision 1 = (c) or (a))
- Delivers: simple screens or forms to capture policies, premiums and claims, writing the
  same events into the same event ledger.
- Checks: a policy and a claim captured in the module give the same results as the same
  data loaded through the template. Detailed plan to be drafted when M7 is done.

## 3. Current focus and next actions

| # | Action | Owner |
|---|---|---|
| 0 | **First priority (your instruction, 2026-12-13): business plan and pitch before any build work.** Draft them in `docs/business/` | business-strategist, user |
| 1 | Decide the first batch of decisions (section 4A, decisions 1–8) | user |
| 2 | Brief on any first-batch decision you want explained (see "Briefs" column) | ifrs17-expert / insurance-accounting-expert |
| 3 | If decision 1 changes scope: update the charter (`CLAUDE.md`) and the ideas-for-later list (`docs/LATER.md`); log decisions in the decision log (`docs/DECISIONS.md`) | main session |
| 4 | Draft the detailed M1 plan for your OK | project-manager |
| 5 | Start M1 only after your OK | main session |

## 4. Decisions waiting for the user

Nothing below is decided. "Covers" names the older items this replaces: D = DRAFT rows in
the decision log, Q = `Open_Questions` sheet of the prototype.

### 4A. First batch – needed before M1 can start

| # | Decision | Options → experts' recommendation | Briefs | Covers |
|---|---|---|---|---|
| 1 | **SCOPE CHANGE: premium & claims system.** The charter lists the policy & claims admin module as "Later (NOT in this PoC)" and "policy admin UI" as out of scope; your new goal includes it | (a) admin module only; (b) template import only; (c) template + event ledger first, end-to-end close through M7, then a thin admin module (M8) writing into the same event ledger → **both experts independently: (c)**. Admin module = data capture, not a certified book of record. Charter must be updated once you decide | both | – |
| 2 | Shared data model | Event ledger (events in, snapshots built from them and frozen) vs posting straight from template tables → **both: event ledger**; also accept a snapshot-style claims template for clients who only have snapshots | both | Old #2 (claim snapshot per quarter-end) |
| 3 | Template file format | Folder of CSV files vs one Excel workbook → **CSV folder** | main session | Old #1 |
| 4 | Insurer profile, size, start of history | Start-up vs mature; volume → ifrs17-expert: **mature, about 40k policies a year, plus an opening load of the legacy LIC** (accident years before the data starts). See decision 13: accounting wants balances built from inception, so the two must be reconciled | ifrs17-expert | Old #3 |
| 5 | Expense and FX-rate inputs in the template | → **attributable expenses per line; non-attributable per entity; quarter-end and average FX rates** (both agree) | insurance-accounting-expert | Old #4, D13, Q16 |
| 6 | Claim-cost detail to capture | → **capture indemnity, ALAE, ULAE data, salvage/subrogation**, BI vs PD, cat-event code. (Whether ULAE goes into the LIC is decision 12) | ifrs17-expert | D12 (data part) |
| 7 | Reinsurance treaty terms in the template | → **QS on a losses-occurring basis** (cover ≤ 1 year, PAA-eligible); XoL layers and reinstatements on motor TPL | ifrs17-expert | Q23 |
| 8 | Premium receivable | (i) inside the LRC, no account; (ii) GL sub-account ICL_LRC_DUE shown within insurance contract balances; (iii) separate receivable → accounting: **(ii)**. **ifrs17-expert must still confirm the LRC amount is unchanged.** M1 captures "premium due" events either way, so this could also wait until M5a | both | D4, Q15 |

### 4B. Later decisions – ranked by the milestone they block

| # | Decision | Options → experts' recommendation | Blocks | Briefs | Covers |
|---|---|---|---|---|---|
| 9 | Reserving set-up | Triangle granularity, method per line, BF prior, TPL tail → **quarterly triangles; chain ladder for OD and property; BF for recent TPL years** | M2 | ifrs17-expert | D5, Q6 |
| 10 | Bootstrap set-up | Gross/net, paid/incurred, simulations, discounted → **gross, paid, 10k simulations, discounted**; RA on reinsurance held = gross RA × ceded share (17.64) | M2, M3 | ifrs17-expert | – |
| 11 | Risk adjustment | Percentile, diversification, allocation, 17.81 split → **75%, no diversification, allocate in proportion to PV, no 17.81 split** | M3 | ifrs17-expert | D7, Q8, Q9 |
| 12 | Discounting and ULAE | Curve, illiquidity premium, lines; ULAE in LIC → **risk-free curve per currency, no illiquidity premium, discount TPL only after the 17.59(b) test; include ULAE in the LIC** | M3 | ifrs17-expert | D6, D12, Q7, Q12, Q17 |
| 13 | Opening balances | Build from inception vs load an opening TB → accounting: **both** (inception for the demo, load for real clients). Ties to decision 4 and the transition date | M3, M5a, M7 | both | – |
| 14 | IACF, year-to-date view, OCI | → **defer IACF; year-to-date view (B137); OCI off but store locked-in rates** | M3 | ifrs17-expert | D2, D8, Q2, Q10 |
| 15 | Premium-side details | Revenue pattern; overdue instalments; cancellation refund and timing → prototype defaults: **pro rata by days; overdue still expected; pro-rata refund in the cancellation-date quarter, no clawback** | M3 | ifrs17-expert | D3, Q3, Q4, Q5, Q18 |
| 16 | FX policy | Rate type and where FX on insurance balances is shown. **Experts differ in wording and timing:** accounting: separate FX line, can wait until after the first demo; ifrs17-expert: retranslate at closing rate, FX in IFIE as a separate line, blocks M3 | M3, M5b | both | D11, Q13 |
| 17 | Groups and onerous test | → **keep D1 (one group per line and cohort) and D9 (indicator + loss component recomputed each quarter), disclosed as simplifications** | M4 | ifrs17-expert | D1, D9, Q1, Q11 |
| 18 | Reinsurer settlement balances | Inside the reinsurance asset vs separate → **inside, sub-account per treaty** | M4 | insurance-accounting-expert | – |
| 19 | Posting design | Full posting vs adjustment layer on the client's ledger → **full posting; cash via a clearing account for clients, bank for the demo** | M5a | insurance-accounting-expert | D10, D14, Q14 |
| 20 | Year-end close and corrections | → **engine posts year-end close to 3100 with opening-TB control; closed periods never reopened, corrections posted in the open period** | M5a, M7 | insurance-accounting-expert | Q20 |
| 21 | Chart of accounts and minor settings | Generic CoA vs client mapping CSV; share capital; rounding → **generic CoA plus mapping CSV; keep D15 rounding** | M5a | insurance-accounting-expert | D15, Q21, Q22 |
| 22 | Controlling definitions | Loss ratio on IFRS 17 revenue or on GWP; plan granularity; allocation key → **show both ratios, clearly labelled; allocate by revenue** | M6 | insurance-accounting-expert | – |
| 23 | Admin module content | Which screens, which events, which checks | M8 | both | – |

## 5. Risks

| Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|
| Open decisions stall milestones | medium | high | First batch only before M1; rest ranked by milestone | user / project-manager |
| Scope creep: admin module built early delays the close engine | medium | high | Decision 1 option (c): admin module only after M7 | project-manager |
| Generator and engine share assumptions, so chain ladder looks perfect (circularity) | high | high | Generator uses different mechanics: claims inflation, a year of reserve strengthening, earthquake, large BI losses | main session / ifrs17-expert |
| Synthetic data too clean: controls never catch anything | high | medium | Inject exceptions: unmatched receipts, late cancellations, overdue instalments | main session |
| Bootstrap unstable on thin triangles (negative increments), RA jumps between quarters | medium | medium | Documented fallback and a stability check | ifrs17-expert |
| Re-running a closed quarter changes its numbers | medium | high | Frozen snapshots, locked closes, byte-identical re-runs | main session |
| 17.130 claims development needs prior estimates | high (if ignored) | medium | Store year-end ultimates from the first run on | main session |
| Cash double counted against the client's own ledger | medium | high | Clearing account with a zero-balance check | insurance-accounting-expert |
| Opening balances look plugged | medium | high | Build them from inception for the demo; reconcile decisions 4 and 13 | both experts |
| No correction / period-lock story (first thing an auditor tests) | medium | high | Period lock and correction rule in M5a | insurance-accounting-expert |
| Admin module seen as book of record without IT general controls (access, segregation of duties) | medium | high | Present it as data capture only; full controls in later list | project-manager |
| Local statutory and tax accounts not produced (requirements not verified) | high | medium | Say so openly in the demo; local bridge in the later list | project-manager |
| KPI confusion: GWP-based vs IFRS 17-based ratios | medium | medium | Show both, clearly labelled | insurance-accounting-expert |
| Reinsurance missing from the GL in the demo | low (now in M4) | medium | Reinsurance postings built with M4 | main session |
| Model governance: the insurer's actuary owns the numbers, auditors ask for documentation | medium | medium | Methodology in the decision log; model documentation and validation pack (backlog) | ifrs17-expert |
| Simplifications (ULAE, RA method, onerous allocation) challenged at demo time | medium | medium | Show them as disclosed simplifications | project-manager |
| Work lost in the temporary cloud workspace | low | high | Commit and push at the end of each step | main session |

## 6. Backlog (not in this plan)

| Item | Source |
|---|---|
| Model documentation and validation pack (candidate for M7 in a light form) | ifrs17-expert, 2026-12-13 |
| Opening-TB load ("migration journal") for onboarding real clients, if decision 13 = both | insurance-accounting-expert, 2026-12-13 |
| Cancellation true-up in the quarter the cancellation is processed (late notification) | IFRS 17 review, 2026-12-12 |
| Local GAAP / tax bridge (already in the later list) | insurance-accounting-expert, 2026-12-13 |
| Full admin module with user access controls; Solvency II feed from the event ledger | insurance-accounting-expert, 2026-12-13 |

Moved from the backlog into milestones on 2026-12-13: zero journal lines (M5a), discount
curve by currency (M3), currency dimension and FX postings (M5b), year-end close and
opening-TB control (M5a).

## 7. Change log

| Date | Change |
|---|---|
| 2026-12-13 | Plan created from the state after the Excel prototype (commit a71de14) |
| 2026-12-13 | Plan rewritten as the finance engine plan from both expert inputs: event ledger, merged milestones (M5 split into 5a/5b, new conditional M8), 23 merged decisions with a first batch of 8 (scope change = decision 1, open), merged risk list, backlog cleaned up |
| 2026-12-13 | New first priority: business plan and pitch before any milestone work (user instruction); `business-strategist` agent added |
