# Project plan – finance engine for small P&C insurers (proof of concept)

Maintained by the `project-manager` agent. Last updated: 2026-12-13.
Built from the inputs of `ifrs17-expert` (actuarial modules 1–15) and
`insurance-accounting-expert` (finance modules F1–F12), both dated 2026-12-13, and from
the founder's answers (`docs/business/FOUNDER_ANSWERS.md`, rounds 1–4, 2026-12-13).

## 1. Goal

A **finance engine** for small property and casualty (P&C) insurers outside a group,
first in Germany, then in the EU, sold to the CFO as a **software licence** with
implementation and maintenance/testing for the first quarters, then support on demand.
Principle: **data first** (one reconciled, traceable data layer, built on an append-only
**event ledger** of dated business events), then one reporting standard (IFRS 17 PAA),
then others on top (HGB, Solvency II – later). The proof of concept runs end to end on a
fictional German-style P&C insurer in EUR: premium and claims data → reserving → IFRS 17
PAA → journal postings → trial balance, P&L and balance sheet → disclosures,
controlling, audit pack; the demo is `close run --quarter 2027Q4`. **First priority
(founder, 2026-12-13): business plan and pitch before any build work; first funding route
is the EXIST-Gründungsstipendium.**

## 2. Milestones

### 2A. Business track (first priority)

| # | Step | Status | Evidence | Date |
|---|---|---|---|---|
| B1 | Founder answers for the pitch, rounds 1–4 | done | Founder answers file (`docs/business/FOUNDER_ANSWERS.md`), commit 81a7567 | 2026-12-13 |
| B2 | Pitch draft 1 for EXIST and assumptions register | in progress (draft 1; open questions remain) | Pitch (`docs/business/PITCH.md`), assumptions register (`docs/business/ASSUMPTIONS.md`), commit 8154e7e. Still written partly for the old direction (e.g. its open question 4 on the lek prototype) | 2026-12-13 |
| B3 | EXIST eligibility settled (degree date, host university, employment) | blocked | Waiting for founder answers, section 4A | – |
| B4 | Ideenpapier (EXIST idea paper, max. 15 pages, most likely in German) | not started | Needs B3 and the business decisions in 4A | – |

### 2B. Build track (after the business track, and only on your OK)

Numbers M1–M7 are the charter's; M5 is split in two (5a, 5b); M8 depends on decision 1.

| # | Milestone | Phase | Size | Depends on | Status | Evidence | Date |
|---|---|---|---|---|---|---|---|
| 0 | Excel prototype (10 policies, PAA → journals → P&L). **Fictional Albanian-style insurer, currency ALL (lek), from the earlier Western Balkans plan; kept as it is** | – | – | – | done | Prototype workbook and its check script (`prototype/`): 21 checks pass in all scenarios, re-run 2026-12-13; commit a71de14 | 2026-12-12 |
| 1 | Data model, event ledger, synthetic generator (**German-style P&C insurer, EUR, storm/hail cat events**), ingestion + validation report | A Foundation | L | decisions 1–8, business track | not started | – | – |
| 2 | Reserving: triangles, chain ladder, BF, bootstrap | B Actuarial core | M | M1 | not started | – | – |
| 3 | PAA: LRC, revenue, LIC with discounting, risk adjustment, IFIE/OCI | B Actuarial core | L | M2 | not started (logic prototyped) | – | – |
| 4 | Onerous test, loss component, reinsurance held (incl. its postings) | B Actuarial core | L | M3 | not started | – | – |
| 5a | Posting engine, period control, carry-forward, TB / P&L / balance sheet, export | C Finance | L | M3, M4 | not started (prototyped) | – | – |
| 5b | IFRS 17 disclosure tables (FX only if non-EUR currencies are kept) | C Finance | M (smaller without FX) | M5a | not started | – | – |
| 6 | Controlling pack, actuarial report, Streamlit dashboard | D Management & audit | M | M5a | not started | – | – |
| 7 | Reconciliations, close calendar + release gate, audit pack, end-to-end CLI | D Management & audit | M | M5–M6 | not started | – | – |
| 8 | Premium & claims admin module (thin: data capture, not a certified book of record) | E Front end | M–L | M7, **decision 1 = (c) or (a)** | not started | – | – |

Sizes are the experts' rough estimates (S/M/L), not dates. No calendar dates are set.
The order of M3–M5 may change with decision B4 (HGB or IFRS 17 first).

### What each milestone delivers and how we check it by hand

Module numbers: 1–15 = ifrs17-expert, F1–F12 = insurance-accounting-expert.

**M1 – Foundation** (modules 1, 2, F1)
- Delivers: versioned policies; premium, commission, claim and payment events with
  effective and booking date; quarter-end snapshots built from events and then frozen;
  treaty and curve inputs (FX-rate input only if other currencies are kept); validation
  report; synthetic generator for a **fictional German-style P&C insurer in EUR**
  (frequency–severity, reporting delays, bodily-injury tail on motor TPL, natural-
  catastrophe events such as storm or hail on property and own damage, cancellations,
  instalments, QS on property, XoL on motor TPL, plus injected exceptions such as
  unmatched receipts, late cancellations, overdue instalments).
- Checks: every template row becomes exactly one event, counts and totals reconcile;
  snapshots rebuilt from events tie to the template; same seed → same SHA-256 of every
  file; chain ladder on the generated data recovers the generator's "true" ultimates
  within a tolerance.

**M2 – Reserving** (modules 3, 4, 5)
- Delivers: paid / incurred / count triangles (accident quarter × development quarter,
  plus annual); chain ladder, BF, tail factor, method per line; ODP bootstrap.
- Checks: 3-claim triangle built by hand. Chain ladder 3×3 cumulative paid
  [100, 150, 165 / 110, 165 / 120] → factors **1.5** and **1.1**, unpaid **94.50**.
  Bootstrap mean ≈ chain-ladder unpaid; reruns identical (fixed seed).

**M3 – PAA measurement** (modules 6, 7, 8, 9, 12)
- Delivers: payout pattern and discounting (EUR risk-free curve, rate locked per accident
  quarter, 17.59(b) test); risk adjustment from the bootstrap; LRC / revenue / IACF for
  many cohorts; LIC roll-forward (current vs past service, unwind, rate change, ULAE);
  IFIE with the OCI option.
- Checks: 100 paid at t = 1 and 100 at t = 2, flat 4% → PV **188.61**; open + incurred +
  unwind − paid = close; rate shift over 2 quarters → P&L at locked-in rate, difference
  in OCI. Prototype regression (prototype assumptions, amounts in ALL): revenue **3.6m /
  5.46m / 7.59m / 8.05m** (Q1–Q4), TPL PV **6,234,871**, RA **752,644**; RA formula of the
  prototype as test oracle.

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

**M5b – Disclosures** (module 14; F8 only if FX is kept)
- Delivers: 17.100 / 103 / 105 reconciliations for issued and held; 17.117–120; 17.128
  sensitivity; 17.130 claims development gross and net (undiscounted, reconciled to the
  LIC). IAS 21 retranslation only if non-EUR policies stay in scope (decision 16).
- Checks: roll-forwards tie to the balance sheet; claims development ties to the LIC.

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

Focus: **business plan and pitch for EXIST.** No build work until the business track
allows it and you give your OK.

| # | Action | Owner |
|---|---|---|
| 1 | Answer the EXIST eligibility questions: degree date (5-year limit), host university / start-up network, how you leave or pause your job (check with a lawyer) – decisions B1–B3 | user |
| 2 | Decide HGB vs IFRS 17 first for German targets (B4); ask for a brief first if useful | user; brief: insurance-accounting-expert (HGB), ifrs17-expert (IFRS 17), business-strategist (sources RP-01 to RP-04) |
| 3 | Decide who builds the software (B5), then prices (B6) and the name (B7) | user; options: business-strategist |
| 4 | Update the pitch to the new direction (German EUR demo insurer settled; prototype labelled as ALL); then draft the Ideenpapier once B1–B5 are answered | business-strategist |
| 5 | Update the ideas-for-later list (`docs/LATER.md`): Albania/Kosovo/North Macedonia bridge → HGB / Solvency II on the same data; FX items now optional | main session |

## 4. Decisions waiting for the user

Sources: D = DRAFT rows in the decision log (`docs/DECISIONS.md`), Q = `Open_Questions`
sheet of the prototype. Nothing in 4A–4C is decided.

### 4A. Business and EXIST decisions – first priority

| # | Decision | Options | Blocks | Briefs |
|---|---|---|---|---|
| B1 | Date of your university degree | Must be within 5 years at the start of funding (EX-07); the exception rule for a solo founder is unclear – ask the EXIST hotline | The whole EXIST application | business-strategist |
| B2 | Host university / start-up network (Gründungsnetzwerk) and a professor as mentor | Which German university to approach; the university files the application (EX-09); contact about 6 months before start (EX-14) | The whole EXIST application | business-strategist |
| B3 | Your employment during funding | Leave ("Gründungssabbatical", dormant contract) or resignation; side work max. 20 h/month (EX-08). **Check with a lawyer** (employment contract, notice, non-compete) | Start of funding | business-strategist (programme rules only; not legal advice) |
| B4 | Reporting basis first for German targets: HGB or IFRS 17 | (a) IFRS 17 first, as your round-2 answer says; (b) HGB first, since small non-group German insurers file HGB (RP-02, to verify); (c) data layer first, then decide. Your words: "i think data first, then one standard (IFRS 17), then others on top." | Pitch Part A; order of M3–M5; demo story | insurance-accounting-expert, ifrs17-expert |
| B5 | Who builds the software | Technical co-founder; freelancers (EXIST equipment budget 10,000 EUR solo, EX-04); you with AI tools | Work plan, Team section, realistic scope of M1–M7 | business-strategist |
| B6 | Prices | Licence, implementation, maintenance/testing, support on demand | Financial plan (Ideenpapier 3.3) | business-strategist |
| B7 | Name | – | Final pitch and Ideenpapier (placeholder until then) | business-strategist |
| B8 | Wording of the cost claim (FC-03) | Keep "cut at least half of their finance department", or "free at least half of the close effort for analysis" – a hypothesis either way | Pitch credibility | business-strategist |
| B9 | Innovation protection | Speed, know-how, data model, trade secrets, client lock-in | Ideenpapier 1.1 | business-strategist |

### 4B. Settled by your own words (2026-12-13)

| Topic | Decision | Your words |
|---|---|---|
| Market | Germany first, then the EU | "lets just talk about insurers in germany, cause I will start with them." / "EU first." |
| Target | Small insurers outside a group | "small insurers, outside a group." |
| Lines | P&C (non-life) only | "Non-life (P&C)" |
| Buyer | The CFO | "CFO" |
| Product | Software licence + implementation + maintenance/testing for the first quarters, then support on demand (replaces "managed close") | "i licence the software but I also offer implementation + maintenance/testing for the first quarters. After that, just support on demand along licencing" |
| Funding route | EXIST-Gründungsstipendium, as a recent graduate | "pitcch would be for the exist stipendium"; "Recent graduate" |
| What the pitch shows | Excel prototype + roadmap, engine clearly labelled as planned | "Prototype + roadmap" |
| Direction, charter, synthetic insurer | New direction, charter update, German-style EUR insurer with storm/hail | "ok" (as relayed by the main session) |

Not settled: team ("solo, unless i found a sales cofounder, lets ee") – see B5.

### 4C. Build decisions – first batch, needed before M1 can start

| # | Decision | Options → experts' recommendation | Briefs | Covers |
|---|---|---|---|---|
| 1 | **SCOPE: premium & claims admin module.** The charter lists it as later and "under review" | (a) admin module only; (b) template import only; (c) template + event ledger first, end-to-end close through M7, then a thin admin module (M8) writing into the same event ledger → **both experts: (c)**. Admin module = data capture, not a certified book of record | both | – |
| 2 | Shared data model | Event ledger (events in, snapshots built and frozen) vs posting straight from template tables → **both: event ledger**; also accept a snapshot-style claims template | both | Old #2 |
| 3 | Template file format | Folder of CSV files vs one Excel workbook → **CSV folder** | main session | Old #1 |
| 4 | Insurer profile, size, start of history (now a German-style P&C insurer) | Start-up vs mature; volume → ifrs17-expert: **mature, about 40k policies a year, plus an opening load of the legacy LIC**. Must be reconciled with decision 13 | ifrs17-expert | Old #3 |
| 5 | Expense inputs in the template | → **attributable expenses per line; non-attributable per entity**. FX rates (quarter-end and average) only if non-EUR currencies are kept | insurance-accounting-expert | Old #4, D13, Q16 |
| 6 | Claim-cost detail to capture | → **indemnity, ALAE, ULAE data, salvage/subrogation**, bodily injury vs property damage, cat-event code (storm, hail) | ifrs17-expert | D12 (data part) |
| 7 | Reinsurance treaty terms | → **QS on property, losses-occurring basis** (cover ≤ 1 year); XoL layers and reinstatements on motor TPL | ifrs17-expert | Q23 |
| 8 | Premium receivable | (i) inside the LRC; (ii) GL sub-account ICL_LRC_DUE within insurance contract balances; (iii) separate receivable → accounting: **(ii)**; ifrs17-expert must confirm the LRC is unchanged. Could wait until M5a | both | D4, Q15 |

### 4D. Later build decisions – ranked by the milestone they block

| # | Decision | Options → experts' recommendation | Blocks | Briefs | Covers |
|---|---|---|---|---|---|
| 9 | Reserving set-up | → **quarterly triangles; chain ladder for OD and property; BF for recent TPL years** | M2 | ifrs17-expert | D5, Q6 |
| 10 | Bootstrap set-up | → **gross, paid, 10k simulations, discounted**; RA on reinsurance held = gross RA × ceded share | M2, M3 | ifrs17-expert | – |
| 11 | Risk adjustment | → **75%, no diversification, allocate in proportion to PV, no 17.81 split** | M3 | ifrs17-expert | D7, Q8, Q9 |
| 12 | Discounting and ULAE | → **EUR risk-free curve (source to decide), no illiquidity premium, discount TPL only after the 17.59(b) test; ULAE in the LIC** | M3 | ifrs17-expert | D6, D12, Q7, Q12, Q17 |
| 13 | Opening balances | Build from inception vs load an opening TB → accounting: **both**. Ties to decision 4 | M3, M5a, M7 | both | – |
| 14 | IACF, year-to-date view, OCI | → **defer IACF; year-to-date view (B137); OCI off but store locked-in rates** | M3 | ifrs17-expert | D2, D8, Q2, Q10 |
| 15 | Premium-side details | → **pro rata by days; overdue still expected; pro-rata refund in the cancellation quarter, no clawback** | M3 | ifrs17-expert | D3, Q3, Q4, Q5, Q18 |
| 16 | FX policy (**simpler with EUR**) | Keep non-EUR policies at all? If yes: closing-rate retranslation, FX as a separate line. If no: no FX logic in the PoC | M5b | both | D11, Q13 |
| 17 | Groups and onerous test | → **keep D1 and D9, disclosed as simplifications** | M4 | ifrs17-expert | D1, D9, Q1, Q11 |
| 18 | Reinsurer settlement balances | → **inside the reinsurance asset, sub-account per treaty** | M4 | insurance-accounting-expert | – |
| 19 | Posting design | → **full posting; cash via a clearing account for clients, bank for the demo** | M5a | insurance-accounting-expert | D10, D14, Q14 |
| 20 | Year-end close and corrections | → **year-end close to 3100 with opening-TB control; corrections in the open period** | M5a, M7 | insurance-accounting-expert | Q20 |
| 21 | Chart of accounts and minor settings | → **generic CoA plus mapping CSV (later: HGB/RechVersV-style mapping if B4 says so); keep D15 rounding** | M5a | insurance-accounting-expert | D15, Q21, Q22 |
| 22 | Controlling definitions | → **show loss ratio on IFRS 17 revenue and on GWP, clearly labelled; allocate by revenue** | M6 | insurance-accounting-expert | – |
| 23 | Admin module content | Which screens, events, checks | M8 | both | – |

Removed on 2026-12-13: the Western Balkans local statutory/tax bridge question (replaced
by B4); EUR/ALL rate questions now fall under decision 16.

## 5. Risks

| Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|
| **EXIST eligibility fails** (degree older than 5 years at start, no host university, employment not paused in time) | unknown until B1–B3 | high | Answer B1–B3 first; ask the EXIST hotline about the solo case; contact a start-up network early (about 6 months ahead) | user |
| **Solo founder, no developer**: the engine (M1–M7, several L-sized steps) is too much for one person in the funding year | high | high | Decide B5; cut the EXIST work plan to what one person can show; keep the prototype as the proof today | user / project-manager |
| **IFRS 17 may not matter to German targets**: small non-group insurers file HGB and Solvency II; IFRS 17 is mandatory mainly for capital-market groups (RP-01 to RP-03, to verify) | high | high | Decide B4; verify the legal sources; pitch the data layer as standard-neutral | user / business-strategist / insurance-accounting-expert |
| **Unproven claim** "cut at least half of their finance department" undermines credibility with reviewers and CFOs | high | high | Label as hypothesis (FC-03), soften the wording (B8), test it in interviews | user / business-strategist |
| No customer evidence yet ("None yet"); EXIST reviewers score pilots and letters of intent | high | medium | Talk to German CFOs, aim for a letter of intent before the Ideenpapier | user |
| Demo mismatch: the Excel prototype is in ALL (lek) while the pitch targets Germany | medium | low | Label the prototype clearly as the earlier lek version; EUR insurer comes with M1 | business-strategist |
| Open decisions stall milestones | medium | high | Business decisions first; build first batch only before M1 | user / project-manager |
| Scope creep: admin module built early delays the engine | medium | high | Decision 1 option (c): admin module only after M7 | project-manager |
| Generator and engine share assumptions, so chain ladder looks perfect | high | high | Generator uses different mechanics: claims inflation, reserve strengthening, storm/hail events, large bodily-injury losses | main session / ifrs17-expert |
| Synthetic data too clean: controls never catch anything | high | medium | Inject exceptions: unmatched receipts, late cancellations, overdue instalments | main session |
| Bootstrap unstable on thin triangles; RA jumps between quarters | medium | medium | Documented fallback and a stability check | ifrs17-expert |
| Re-running a closed quarter changes its numbers | medium | high | Frozen snapshots, locked closes, byte-identical re-runs | main session |
| 17.130 claims development needs prior estimates | high (if ignored) | medium | Store year-end ultimates from the first run on | main session |
| Cash double counted against the client's own ledger | medium | high | Clearing account with a zero-balance check | insurance-accounting-expert |
| Opening balances look plugged | medium | high | Build them from inception for the demo; reconcile decisions 4 and 13 | both experts |
| No correction / period-lock story | medium | high | Period lock and correction rule in M5a | insurance-accounting-expert |
| Admin module seen as book of record without IT general controls | medium | high | Present it as data capture only | project-manager |
| HGB statutory accounts not produced, though German targets must file them | high | medium | Say so openly in the demo; HGB on the same data in the later list; decision B4 | project-manager |
| KPI confusion: GWP-based vs IFRS 17-based ratios | medium | medium | Show both, clearly labelled | insurance-accounting-expert |
| Model governance: auditors ask for documentation | medium | medium | Methodology in the decision log; model documentation pack (backlog) | ifrs17-expert |
| Simplifications challenged at demo time | medium | medium | Show them as disclosed simplifications | project-manager |
| Work lost in the temporary cloud workspace (charter and plan changes not yet committed on 2026-12-13) | low | high | Commit and push at the end of each step | main session |

## 6. Backlog (not in this plan)

| Item | Source |
|---|---|
| Model documentation and validation pack (candidate for M7 in a light form) | ifrs17-expert, 2026-12-13 |
| Opening-TB load ("migration journal") for onboarding real clients, if decision 13 = both | insurance-accounting-expert, 2026-12-13 |
| Cancellation true-up in the quarter the cancellation is processed | IFRS 17 review, 2026-12-12 |
| HGB (§§341 ff., RechVersV) and Solvency II on the same data – replaces the Western Balkans local GAAP/tax bridge | founder direction, 2026-12-13 |
| Full admin module with user access controls | insurance-accounting-expert, 2026-12-13 |
| Decision log rows D6, D11, D15 mention ALL: valid for the prototype only; engine versions to be drafted in EUR when M3/M5a start | project-manager, 2026-12-13 |
| Ideas-for-later list still names Albania, Kosovo, North Macedonia (see next action 5) | project-manager, 2026-12-13 |

## 7. Change log

| Date | Change |
|---|---|
| 2026-12-13 | Plan created from the state after the Excel prototype (commit a71de14) |
| 2026-12-13 | Plan rewritten as the finance engine plan from both expert inputs: event ledger, M5 split into 5a/5b, conditional M8, 23 merged decisions, merged risk list |
| 2026-12-13 | New first priority: business plan and pitch before any milestone work (user instruction); `business-strategist` agent added |
| 2026-12-13 | New direction (founder "ok"): Germany then EU, small P&C insurers outside a group, CFO buyer, software licence model, EUR, EXIST first. Goal rewritten; business track added (B1–B4); M1 generator now German-style EUR with storm/hail; prototype labelled as ALL; business/EXIST decisions B1–B9 added; settled items recorded with the founder's words; FX decisions simplified; reporting-basis question is now HGB vs IFRS 17; Western Balkans items removed; four risks added |
