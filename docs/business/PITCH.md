# Investor pitch – skeleton

Status: **skeleton, 2026-12-13.** Only statements that are true from the repository are
filled in. Everything else is a placeholder `[Qn: founder to answer]` (questions Q1–Q12,
put to the founder by the main session) or `[R: to research]` (public facts to source
later). No market figure, customer, price or date appears until it is answered or sourced.

Sources for what is filled in: `CLAUDE.md` (charter), `docs/PROJECT_PLAN.md`
(last updated 2026-12-13), `prototype/web/results.html` (prototype results page).

---

## Slide 1 – Title

- Company / product name: [Q-open: not asked yet; founder to name]
- One-line description: [Q1, Q4: founder to answer]

## Part A – What it is

### Slide 2 – What it is

- Headline: [Q1: founder to answer – managed service, software, or both]
- True today (from the charter): the concept is a quarterly "managed close" for small
  non-life insurers. The insurer sends policy, premium and claims data in one standard
  template. The planned outputs are: data validation report, reserving (triangles,
  ultimates, IBNR), IFRS 17 results under the Premium Allocation Approach (PAA), journal
  entries, IFRS 17 disclosure tables, controlling pack and audit pack.
- Who does what (insurer, the service, the insurer's actuary and auditor): [Q1: founder to answer]
- Turnaround per quarter: [Q1: founder to answer]

### Slide 3 – What exists today (demo)

True today:
- **Excel prototype, done (2026-12-12).** One fictional insurer ("DEMO-INS"), **10
  synthetic policies** and 6 claims, three lines (motor TPL, motor own damage,
  property), currency ALL with two EUR policies, financial year 2027.
- It runs the full chain in formulas: premium side (revenue, acquisition cash flows,
  LRC) → claims side (case reserves + simplified BF IBNR, discounting for motor TPL,
  risk adjustment at 75%) → onerous test → journal entries → trial balance → P&L,
  balance sheet and liability roll-forward.
- **21 of 21 control checks pass**, re-run on 2026-12-13 in all switch scenarios.
- Simplifications in the prototype: no reinsurance, a fixed FX rate, risk adjustment
  from an approximation (not yet a bootstrap), 23 methodology choices still draft
  defaults awaiting the founder's decision.
- **All data is synthetic; the insurer is fictional.**
- Not built yet: the Python finance engine (milestones M1–M7: data model and
  validation, reserving, PAA, onerous test and reinsurance, ledger and disclosures,
  controlling and dashboard, audit pack and the `close run` command). Status: not
  started. No calendar dates are set.
- Which demo to show at the pitch: [Q11: founder to answer]

## Part B – Why it is better than the status quo

### Slide 4 – The status quo and its pain

- What target insurers do today for IFRS 17 and the quarterly close: [Q2: founder to answer]
- What it costs or hurts (time, money, people, audit findings, Excel risk): [Q3: founder to answer]
- Evidence for the pain: [Q3: founder to answer; R: public evidence to research]

### Slide 5 – Why this is better

- The main advantage, in one sentence: [Q6: founder to answer]
- Comparison with the alternatives (in-house Excel, audit/advisory firms, actuarial
  consultants, IFRS 17 software): [Q2, Q6: founder to answer; R: competitor facts]
- Design features that are true of the prototype today: every figure in the workbook is
  a formula traceable to the input data; journals balance; ledger ties to measurement;
  cash ties to input data; journal ids are deterministic so a re-run gives identical
  output.
- Planned, not built: audit pack with run manifest and SHA-256 hashes of every input
  file; reconciliation checks; release of journals only when all checks pass (M7).

### Slide 6 – Why now

- [Q8: founder to answer; R: IFRS 17 adoption status per country to research]

## Part C – Who needs it

### Slide 7 – Who needs it and who buys

- Target insurers (size, ownership, countries): [Q4: founder to answer]
- First market named in the charter: Albania, Kosovo, North Macedonia (target, not
  customers).
- The buyer and the decision makers: [Q5: founder to answer]
- Influencers (auditors, supervisors, parent groups, reinsurers): [Q5: founder to answer]

---

## Other slides (headings only for now)

### Slide 8 – Market

- [R: number and size of non-life insurers per country; IFRS 17 status]
- [Q4: which part of the market is the target]

### Slide 9 – Business model

- [Q1: what is sold; pricing to be asked in the next round]

### Slide 10 – Traction and roadmap

- Traction beyond the synthetic demo: [Q9: founder to answer – only true statements]
- Roadmap (true today): Excel prototype done; Python engine M1–M7 not started; a thin
  premium and claims admin module (M8) depends on an open scope decision (decision 1 in
  the project plan). No dates set.

### Slide 11 – Team

- Founder (true from the charter): qualified actuary (DAV) with IFRS 17 implementation
  and insurance FP&A experience.
- Story and what can be said publicly: [Q7: founder to answer]
- Time commitment, co-founders, hires, advisers: [Q12: founder to answer]

### Slide 12 – The ask

- Amount, stage, use of funds: [Q10: founder to answer]

---

## Elevator pitch and one-page summary

To be written after Q1–Q12 are answered.

## Technical claims to have checked before use

Every IFRS 17 or accounting claim in the final pitch goes to `ifrs17-expert` /
`insurance-accounting-expert` via the main session before it is presented.
