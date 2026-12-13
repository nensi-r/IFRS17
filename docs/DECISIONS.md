# Methodology decisions

Format: date – decision – reason – alternatives. Entries marked **DRAFT** are prototype
defaults that still need the user's approval.

## 2026-12-12 – Excel prototype (FY2027, 10 policies)

All entries below are **DRAFT – prototype defaults, need user approval**. Each one is a
switch or parameter on the `Parameters` sheet of
`prototype/IFRS17_PAA_prototype_FY2027.xlsx`, unless stated otherwise. Proposed by the
ifrs17-expert (measurement) and insurance-accounting-expert (bookkeeping) agents.

| # | Decision (DRAFT) | Reason | Alternatives |
|---|---|---|---|
| D1 | One group per line and 2027 cohort, assessed not onerous under 17.18 unless the onerous indicator fires | 10 policies; keeps the demo readable | Full 17.16 three-way split |
| D2 | Defer acquisition cash flows (IACF) and amortise them like revenue; the remainder is written off on cancellation; no clawback | Shows the LRC mechanics; 17.59(a) expensing stays available as a switch per line | Expense when paid (17.59(a)); clawback input |
| D3 | Revenue by passage of time (pro rata by days, both ends inclusive); true-up of revenue in the cancellation quarter | B126 default; no hindsight in earlier quarters | Uneven pattern (seasonal / catastrophe exposure) |
| D4 | LRC built from premiums **received**; no premium receivable; unpaid / not-yet-due instalments sit inside the LRC | 17.55(a) | Separate receivable (local GAAP bridge) |
| D5 | IBNR by Bornhuetter-Ferguson per accident quarter: ELR × revenue of the accident quarter × % unreported at that age | No triangle with 10 policies; same logic as the milestone-2 BF method | ELR minus reported (rejected: acts as a plug); chain ladder later |
| D6 | Discount the LIC of motor_tpl only (flat 4% ALL, T = 2 years, settlement date locked per accident quarter); OD and property not discounted (17.59(b)) | The locked date makes the unwind explain the whole time effect | Input yield curve; payment pattern from the paid triangle |
| D7 | RA = lognormal approximation: RA% = exp(−s²/2 + z·s) − 1, s² = ln(1+CV²); 75% confidence level; CV 20/10/15%; no diversification; no 17.81 split | Gives a confidence level that can be disclosed (17.119) without a bootstrap | ODP bootstrap (milestone 2); entity-level RA with diversification |
| D8 | Interim reporting and past-service classification as ONE decision: year-to-date view (IAS 34.28 / 17.B137) with past-service basis `accident_year` (every accident of the reporting year = current service); journals still posted as discrete quarterly movements | The quarters add up to the annual disclosure. The agents first disagreed; after review both treat it as the B137 choice | Discrete quarters with basis `accident_quarter` (switch) |
| D9 | Onerous indicator = ELR × (1+RA%) + forward expense ratio (+ commission rate if IACF is deferred) > 100%; loss component = max(0, FCF for remaining coverage − LRC carrying amount), recomputed every quarter | Simple, traceable; it fires in the ELR-85% scenario (LC 148,292) | Systematic allocation of FCF changes under 17.49–52 |
| D10 | Full posting including cash (Bank 1000), movement-based journals, discrete quarters, quarter-end posting date, portfolio × cohort granularity, functional currency only | 1:1 trace from the GL to the roll-forward; the template does not contain the client's GL | Adjustment layer on top of the client's ledger; balance true-up; reversing entries |
| D11 | Constant EUR/ALL rate 100 → no FX differences | Keeps v1 hand-checkable; the rate table already exists | Quarter-end rates and IAS 21 retranslation |
| D12 | Attributable expenses incurred = paid in the quarter (no ULAE provision) | No expense data in the template yet | ULAE % of unpaid claims in the LIC (B65) |
| D13 | Non-attributable expenses captured and posted at entity level ("unallocated"), not by portfolio | B66(d): by definition not attributable to portfolios; any allocation belongs in controlling | Input and post by line of business |
| D14 | Reports (P&L, balance sheet) and checks select on CoA "report line" / measurement component, never on account numbers; posting key CASH_SETTLEMENT (not CASH_BANK) | A new client only needs new CoA + Mapping; cash key can point to a clearing account | Fixed account numbers in report formulas |
| D15 | Round to 2 decimals once, on Results: closing balances rounded, current-service movements absorb the residual (max residual checked ≤ 0.05) | Journals, roll-forward and balance sheet agree to the cent | Tolerance of 1 ALL between GL and disclosures (rejected in review) |
