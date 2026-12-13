**Finance, accounting and controlling workstream input for the project plan** (from insurance-accounting-expert; no files edited; memory was empty, so nothing here comes from memory)

## 1. Answer

The finance engine should be built around one shared operational **event ledger**. Every business event goes into it as an append-only row, whether it arrives through the template or later through an admin module. Posting, reconciliation and controlling all read from that ledger. My recommendation is option **(c)**: first build the template route all the way through M7, then add a thin admin module that writes into the same event ledger. Most of the prototype's chart of accounts, posting patterns and checks can be reused. Multi-year operation needs four additions: opening balances, a year-end close, period locking, and FX.

## 2. Premium and claims system from a finance view

| Event | Posted to GL? | Posting (keys) |
|---|---|---|
| Policy issued / endorsed (written premium) | Memo only (D4) | Feeds measurement and gross written premium (GWP) KPIs |
| Premium billed | Depends on Q4 | Dr ICL_LRC_DUE, Cr ICL_LRC (nets to zero inside the LRC) |
| Premium received / refunded | Yes | M01 / M02 |
| Cancellation | Yes (through measurement) | Revenue true-up, IACF write-off |
| Commission accrued / paid | Yes | M03, or M03E if expensed |
| Claim reported, case reserve set or changed | Memo only | Input to reserving. **Never posted directly**: the LIC comes from reserving |
| Claim paid; salvage/subrogation received | Yes | M12 (recoveries are a negative paid) |
| Reinsurance premium, ceding commission, recoveries, settlements | Yes | New reinsurance-held movements (M4) |
| Expenses incurred / paid, by type | Yes | M15A/B, M16 |

**Design**
- **Event ledger (operational sub-ledger):** event_id, type, policy/claim/treaty id, effective date, booking date, period, amount, currency and source row hash.
- **Measurement sub-ledger:** the IFRS 17 results.
- **Posting engine:** writes into the engine's own GL (journal store in DuckDB) and exports it.
- **Link to the client's own ledger:** the client posts its own bank entries against a **clearing account**. The engine's CASH_SETTLEMENT key maps to that same clearing account, so the clearing balance must come to zero.

**Options**

| | Pro | Con |
|---|---|---|
| (a) Admin module only | Full control of the data | Large build. The module becomes the book of record, so auditors will test its IT general controls (user access, segregation of duties), and those are out of scope |
| (b) Template only | Fast; fits clients that already have a policy system | Does not meet the new goal |
| **(c) Template first, then admin module** | Close engine is demo-ready early; the admin module plugs into the same event ledger with no rework | Two input routes to test |

## 3. Modules in build order

| # | Module | Deliverable / acceptance criteria (hand-check) | Depends on | Size |
|---|---|---|---|---|
| F1 | Event ledger + template-to-event conversion | Every template row becomes exactly one event; counts and totals reconcile | M1 schema | M |
| F2 | Chart-of-accounts and mapping CSV loader | An unmapped, duplicate or unknown key fails the run (no suspense account) | – | S |
| F3 | Posting engine | Movement-based; deterministic IDs; a re-run gives a byte-identical export. Test: one policy, 1,200 premium, check Q1 revenue = 295.89 (pro rata by days) | F1, F2, M3 | L |
| F4 | Period control | Period lock; corrections posted in the open period (IAS 8); year-end close to 3100; opening TB control. Test: FY profit 300 lands in 3100 and the FY2028 opening P&L accounts are zero | F3 | M |
| F5 | Sub-ledger-to-GL reconciliation | The 21 prototype checks, plus: clearing account = 0, event ledger = GL cash, opening TB = prior closing TB | F3 | M |
| F6 | Trial balance, P&L, balance sheet | Built only from CoA report lines; ties to the disclosures | F3 | S |
| F7 | Export (CSV/Excel) | Non-zero lines only; summary sheet with control totals, run_id and input hashes | F3 | S |
| F8 | FX (IAS 21, 17.30) | Retranslation at the closing rate. Test: EUR 1,000 LRC at rate 100, closing rate 98 → FX gain 2,000 (Dr LRC, Cr FX) | F3, FX-rate input | M |
| F9 | Reinsurance-held postings | Separate asset accounts (1500/2500); loss-recovery component; settlement balances | M4 | M |
| F10 | Expense allocation (controlling only, never the GL; D13) | Test: 300 overhead allocated by revenue 600/300/100 → 180/90/30 | expense input | S |
| F11 | Controlling pack | Plan vs actual by line and quarter; variance table; KPIs. Test: revenue 1,100, claims 770, expenses 220 → LR 70%, ER 20%, CR 90%, ISR 110 | F6, F10, plan input | M |
| F12 | Close calendar and release gate | Step checklist; journals released only when all checks pass; sign-off fields in the manifest | F5, M7 | S |

## 4. Reuse from the Excel prototype

**Reuse:**
- the 21-account chart of accounts and the posting-key mapping
- the rule that reports select on CoA report lines (D14)
- movements M01–M16
- the journal column layout and the ID pattern JE-period-movement-line-cohort
- the 21 checks
- the D15 rounding rule

**Change for multi-year operation:**
- **Opening balances:** the prototype starts empty on 1.1.2027. Generate opening balances by running all synthetic quarters from 2023Q1, and add an opening-TB load (migration journal) for onboarding real clients.
- **Cohort dimension:** must cover multiple years (2023–2027), including the LIC of older cohorts.
- **Year-end close:** P&L to 3100, with the OCI reserve left untouched.
- **Opening-TB control:** opening TB per account × portfolio × cohort = prior closing TB.
- **Multi-currency:** currency dimension, EUR bank account, FX accounts.
- **Journal IDs:** must include entity and a correction sequence.
- **Zero lines:** drop them from the export.

## 5. Decisions for the user, ranked by what they block

| # | Decision | Blocks | Options → recommendation |
|---|---|---|---|
| 1 | Admin-module scope | Plan, M1 | (a), (b) or (c) → **(c)**, with a thin admin module after M7 |
| 2 | Event ledger as the shared data model | M1 | Yes, or post directly from template tables → **yes** |
| 3 | Expense and FX-rate inputs in the template (existing #4) | M1 | → attributable expenses per line; non-attributable per entity; quarter-end and average rates |
| 4 | Premium receivable (D4) | M1 events, M5 | (i) inside the LRC with no account; (ii) separate GL sub-account ICL_LRC_DUE, presented within insurance contract balances; (iii) separate receivable → **(ii)**: traceable billing, and it prepares the local-GAAP bridge. Ask ifrs17-expert to confirm the LRC amount is unchanged |
| 5 | Full posting vs adjustment layer (D10) | M5 | → full posting; cash on a clearing account for clients, bank for the demo |
| 6 | Opening balances | M5, M7 | Build from inception, or load an opening TB → **both** (inception for the demo, load for clients) |
| 7 | Year-end close by the engine | M5 | → **yes**, plus the opening-TB control |
| 8 | Closed-period corrections | M5, M7 | → never reopen; post corrections in the open period |
| 9 | FX policy (D11): rate type, where FX on insurance balances is presented | FX part of M5 | → separate FX line; can wait until after the first demo |
| 10 | Reinsurer settlement balances: inside the reinsurance asset or separate | M4 | → inside, with a sub-account per treaty |
| 11 | Controlling definitions: loss ratio on IFRS 17 revenue or on GWP; plan granularity; allocation key | M6 | → show both ratios, labelled; allocate by revenue |

## 6. Risks to a credible demo for CFOs and auditors

- **Double counting of cash** against the client's own ledger. Mitigation: the clearing-account design and its zero-balance check.
- **Plugged opening balances.** Auditors will ask where they come from. Mitigation: build them from inception.
- **No correction or period-lock story.** This is the first thing an auditor tests.
- **Admin module becomes the book of record without IT general controls** (access, segregation of duties). Present it as data capture, not as a certified system.
- **Local statutory and tax accounts not produced.** CFOs in the region may need them; I have not verified local requirements. Put this in LATER.md and say it openly in the demo.
- **Synthetic data too clean.** The generator should inject exceptions (unmatched receipts, late cancellations, overdue instalments) so the controls visibly catch something.
- **KPI confusion** between GWP-based and IFRS 17-based ratios.
- **Reinsurance missing** from the GL in the demo.

**Suggested LATER.md items:** local GAAP/tax bridge; a full admin module with user access controls; Solvency II feed from the event ledger.