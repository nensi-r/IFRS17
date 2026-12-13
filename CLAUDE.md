# CLAUDE.md – Finance engine for small P&C insurers: Proof of Concept

## What we are building
A proof of concept (PoC) for a finance engine for small non-life (P&C) insurers outside a
group (first market: Germany, then the EU). Principle: data first – one reconciled,
traceable data layer – then one reporting standard (IFRS 17), then others on top. Each
quarter an insurer's policy, premium and claims data come in through ONE standard
template; the system returns finished numbers:

1. Data validation report
2. Reserving (claims triangles, ultimate losses, IBNR)
3. IFRS 17 results under the Premium Allocation Approach (PAA)
4. Journal entries for the insurer's accounting system, trial balance, P&L and balance sheet
5. IFRS 17 disclosure tables (reconciliations of insurance contract liabilities)
6. Controlling pack (plan vs actual, loss ratios, combined ratio, KPIs)
7. Audit pack (run log, input hashes, parameters, versions)

Later (NOT in this PoC): a policy & claims administration module that writes into the
same data model (scope under review: decision 1 in `docs/PROJECT_PLAN.md`), HGB and
Solvency II reporting on the same data, multi-client hosting. Design the data model so
these can be added without rework.

Business model (founder's decision, 2026-12-13): the engine is licensed as software, with
implementation and maintenance/testing for the first quarters, then support on demand.
Buyer: the CFO. The first funding route is the EXIST-Gründungsstipendium. Business plan and
pitch live in `docs/business/` (kept by the `business-strategist` agent).

The goal of the PoC is a credible end-to-end demo on synthetic data that I can show to
insurers, auditors and investors: `close run --quarter 2027Q4` produces all outputs.

## Who I am / how to work with me
- I am a qualified actuary (DAV) with IFRS 17 implementation and insurance FP&A
  experience. I am NOT a software engineer.
- Keep code simple, readable and well commented. Actuarial logic must be transparent and
  traceable – prefer clear pandas code over clever abstractions.
- Before each milestone: propose a short plan and wait for my OK.
- When an actuarial or accounting choice is ambiguous, ASK me instead of guessing.
- Log every methodology choice in `docs/DECISIONS.md` (date, decision, reason, alternatives).
- Write tests with small hand-checkable examples (I will verify numbers by hand).
- Explain what you built at the end of each step in plain language.

## Hard constraints
- Synthetic data only. Never use real client data, and never anything from my employer
  (no templates, data, system names or internal methods).
- Runs locally. No cloud services, no external APIs, no telemetry.
- Deterministic: same inputs + same parameters = identical outputs (fixed random seeds).

## Tech stack
- Python 3.12, pandas, numpy
- `chainladder` (chainladder-python) for reserving
- `pydantic` for the data template schema and validation
- DuckDB as local storage of loaded data and results
- `typer` for the CLI
- Streamlit for a simple demo dashboard
- `openpyxl` for Excel outputs; HTML/PDF for reports
- pytest for tests; ruff for formatting

Suggested structure:
```
closeengine/
  schema/        # data template definitions (pydantic)
  ingest/        # load + validate client files
  synthetic/     # synthetic data generator
  reserving/     # triangles, chain ladder, BF, bootstrap
  ifrs17/        # PAA: LRC, LIC, discounting, RA, onerous test, reinsurance held
  accounting/    # journal entries, chart-of-accounts mapping
  disclosures/   # reconciliation tables
  controlling/   # plan vs actual, KPIs
  audit/         # run manifest, hashing, logs
  cli.py
dashboard/       # Streamlit app
data/            # synthetic inputs, curves, plans (gitignored outputs)
docs/DECISIONS.md
tests/
```

## Domain specification

### Data template (one standard format for every client)
- **Policies:** policy_id, product, line_of_business (motor_tpl, motor_own_damage,
  property), inception_date, expiry_date, currency (EUR; other currencies optional), sum_insured,
  written_premium, acquisition_costs, cancellation_date (optional).
- **Premium transactions:** policy_id, transaction_date, amount, type (written,
  received, refunded).
- **Claims:** claim_id, policy_id, accident_date, report_date, status, and per
  valuation date: paid_to_date, case_reserve.
- **Reinsurance treaties:** treaty_id, type (quota_share, excess_of_loss), lines covered,
  cession %, retention / limit, reinsurance premium, commission.
- **Plan:** quarterly plan by line of business (premium, claims, expenses, result).
- **Yield curves:** risk-free spot curves per currency per valuation date (input file).

Validation must produce a readable report: missing fields, impossible dates, duplicates,
claims without policies, premium vs policy mismatches, movement checks vs prior quarter.

### Reserving
- Accident-year triangles (paid and incurred), quarterly or annual development.
- Methods: chain ladder and Bornhuetter-Ferguson; selected method per line is a parameter.
- Bootstrap (ODP) to get a claims distribution for the risk adjustment.

### IFRS 17 – PAA
- Level of aggregation: portfolio = line of business; annual cohorts; groups split into
  onerous / not onerous (ask me before simplifying).
- PAA eligibility: coverage period ≤ 1 year (flag anything longer).
- Liability for remaining coverage (LRC): premiums received – insurance revenue
  recognised – acquisition cash flows (option to expense acquisition costs as incurred is a
  parameter).
- Insurance revenue: by passage of time (pro rata), with an option for an uneven pattern.
- Liability for incurred claims (LIC): present value of future cash flows for incurred
  claims (from reserving) + risk adjustment. Discounting with the input curve; option not
  to discount where claims settle within one year.
- Risk adjustment: confidence level from the bootstrap distribution (parameter, e.g. 75%);
  disclose the confidence level.
- Onerous contracts test: based on expected combined ratio per group; loss component
  calculation and its release.
- Reinsurance contracts held: mirrored PAA treatment, including loss-recovery component.
- Insurance finance income/expense: unwinding of discount, with OCI option as parameter.

### Accounting
- Journal entries per quarter with a configurable chart-of-accounts mapping (CSV),
  balanced debit/credit, export to CSV and Excel.

### Disclosures
- Reconciliation of LRC (excl. loss component), loss component and LIC (PV of cash flows
  and risk adjustment) from opening to closing balance, by portfolio.
- Insurance revenue, insurance service expense, insurance service result, reinsurance result.

### Controlling
- Plan vs actual by line of business and quarter: premium, claims, loss ratio, expense
  ratio, combined ratio, IFRS 17 insurance service result; variance explanations table.

### Audit pack
- Run manifest: run id, timestamp, code version (git hash), parameter file, SHA-256 of
  every input file, row counts, control totals, all outputs listed.
- Reconciliation checks: premiums in template = premiums in results; claims paid tie out.

### Synthetic data
- Generator for a fictional German-style P&C insurer: motor TPL (longer-tailed, bodily
  injury), motor own damage and property (short-tailed, occasional large natural-
  catastrophe event such as storm or hail); currency EUR; 5 years of history, quarterly
  valuations;
  quota share on property, excess of loss on motor TPL. Fixed seed. Realistic but
  clearly fictional.

## Milestones
1. Schema, synthetic data generator, ingestion + validation report
2. Reserving (triangles, chain ladder, BF, bootstrap)
3. PAA: LRC, revenue, LIC with discounting and risk adjustment
4. Onerous test, loss component, reinsurance held
5. Journal entries and disclosure tables
6. Controlling pack and Streamlit dashboard
7. Audit pack and end-to-end CLI `close run --quarter <YYYYQn>`

## Out of scope for the PoC
Life insurance (GMM/VFA), Solvency II, policy admin UI, user accounts, multi-tenancy,
hosting, security hardening. Note ideas for these in `docs/LATER.md`.
