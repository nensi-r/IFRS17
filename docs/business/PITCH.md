# Pitch for the EXIST-Gründungsstipendium

Status: **draft 1, 2026-12-13.** Written from the founder's answers in
`docs/business/FOUNDER_ANSWERS.md` (rounds 1–4), the charter `CLAUDE.md` and
`docs/PROJECT_PLAN.md`. Every number and claim carries an ID from
`docs/business/ASSUMPTIONS.md`. Founder quotes are marked "founder:".

Product name: **[name]** (placeholder; the founder has no name yet).

---

## 0. How this pitch fits the EXIST application

**What EXIST is.** The EXIST-Gründungsstipendium (its official name today; often still
called "Gründerstipendium") is a federal grant from the Federal Ministry for Economic Affairs
and Energy (BMWE), co-funded by the EU (ESF Plus). It pays founders a monthly stipend
for one year, plus a budget for equipment and coaching, while they build the product
and the business plan at a German university. Facts and sources: EX-01 to EX-15.

**What the application is.** There is no pitch deck in the formal application. The
core document is the **Ideenpapier** (idea paper): max. 15 pages, Arial 12 pt, 1.5 line
spacing, in a fixed outline (EX-11). Letters of intent, mock-ups and video links may be
attached. The university files the application, not the founder (EX-09).

**What the slide deck is for.** Talks with the university's start-up service
(Gründungsnetzwerk) and a possible mentor, and the interim presentation during the
funding year (EX-14). The deck below follows the same A–B–C logic as the Ideenpapier.

**Language.** The Ideenpapier may be in English only if no team member speaks German
(EX-12). The founder is a DAV actuary, so the paper will most likely have to be
**in German**. This draft is in English, as agreed; translate before submission.
The deck has no language rule in the sources found.

### Map: pitch parts → Ideenpapier outline → assessment sheet

| Pitch part | Ideenpapier section (pages) | What the reviewers score (EX-13) |
|---|---|---|
| A. What it is | 1.1 Innovation (~3); 1.4 Stand der Umsetzung (~1); 1.5 Projektplanung (~1) | Innovation vs state of the art; clear product; protection of the lead; R&D groundwork, feasibility; realistic work plan |
| B. Why better | 1.1 Innovation; 1.2 Kundennutzen (~0.5); 3.1 Wettbewerb (~2) | Customer benefit and need; competitor analysis and advantages |
| C. Who needs it | 1.2 Kundennutzen; 3.2 Markteintritt (~1) | Entry segment plausible; partners, multipliers; pilot customers, LOI; market chances and barriers |
| Team | 1.3 Gründungsvorgeschichte (~0.5); 2 Team (~3) | Technical, business and industry skills; roles and availability; support (university, mentor) |
| Money | 3.3 Finanzplanung (~1.5); 4 Mittelplanung (~0.5) | Price model competitive; sales plan, P&L to break-even, financing plan plausible |
| Sustainability | 3.4 Nachhaltigkeit (~0.5) | Contribution to the federal sustainability goals (SDGs); team diversity; women in the team |

Sections 1.3, 2, 3.3, 3.4 and 4 are only outlined below. They need the founder's
answers (see "Open questions").

---

## Elevator pitch (3–4 sentences)

> Small German property and casualty insurers close their books on legacy policy and
> claims systems and spreadsheets that do not reconcile, so their finance teams spend
> the quarter fixing data instead of steering the business – and they cannot use AI
> on top of that: "Using AI without clean systems and data is like putting a band-aid
> on a bullet wound." [name] is a finance engine designed to turn an insurer's policy,
> premium and claims data into one reconciled, traceable set of numbers – reserves,
> journal entries, P&L and an audit trail – first under IFRS 17, with other reporting
> standards to follow on the same data. It is licensed as software, with
> implementation and testing for the first quarters and support on demand after
> that. Today it is an Excel prototype on synthetic data that runs the full chain and
> passes all 21 of its control checks; the EXIST year is to build the software engine
> and test the idea with insurers.

Claims used: FC-01, FC-02, BD-01, BD-02, BD-03, BD-04, PR-01, PR-02.

---

## Part A – What it is

*Ideenpapier 1.1 Innovation, 1.4 Stand der Umsetzung, 1.5 Projektplanung.*

### A1. The product in one sentence

[name] is a **finance engine for small property and casualty insurers**: one data
layer for policies, premiums and claims, from which reserves, accounting results,
journal entries, statements, controlling figures and an audit pack are produced, with
every number traceable back to the source data.

### A2. The founder's design principle: data first

Founder: "data first, then one standard (IFRS 17), then others on top." (BD-04)

| Layer | What it does | Status |
|---|---|---|
| 1. Data | One standard template for policies, premiums, claims, reinsurance. Validation report: missing fields, impossible dates, duplicates, claims without policies, movement checks. Planned: every business event stored once in an append-only event ledger | Prototype: template and checks in Excel. Engine: **planned** (M1) |
| 2. First standard: IFRS 17 (PAA) | Reserving (chain ladder, Bornhuetter-Ferguson, bootstrap), premium allocation approach, discounting, risk adjustment, onerous test, reinsurance held | Prototype: simplified chain in Excel. Engine: **planned** (M2–M4) |
| 3. Accounting and reporting | Journal entries, trial balance, P&L, balance sheet, disclosure tables, controlling pack (plan vs actual, loss and combined ratios) | Prototype: journals, TB, P&L, balance sheet. Engine: **planned** (M5–M6) |
| 4. Audit pack | Run manifest, SHA-256 hash of every input file, parameters, code version, reconciliation checks; journals released only when all checks pass | **Planned** (M7) |
| 5. Other standards "on top" | E.g. German statutory accounts (HGB), Solvency II | **Idea only.** Not in the project plan; see open question 1 |

Who does what: the insurer sends data and keeps its decisions; [name] computes and
documents. The insurer's board, its actuary and its auditor keep their
responsibilities. [name] supports the close; it does not sign it.

### A3. What is new (innovation – to be sharpened with the founder)

The reviewers score "innovation compared with the state of the art" (EX-13). Candidate
points, each true of the design today, none yet compared against competitors:

1. **One reconciled data layer for every view.** Accounting, actuarial and controlling
   figures come from the same events, so they reconcile by construction instead of by
   month-end spreadsheet work.
2. **Reproducible close.** Same inputs and parameters give identical outputs (fixed
   seeds, deterministic journal ids). Planned: input hashes and a run manifest.
3. **Actuarial depth built in.** Reserving and the risk adjustment from a bootstrap
   distribution are part of the same run, not a separate consultant's spreadsheet.
4. **Sized for small insurers.** One standard template, one engine, a licence – not a
   large-company system that needs a long integration project.
5. **AI-ready data.** Clean, reconciled, documented data as the precondition for any
   later AI use. Note: [name] does **not** contain AI today, and none is planned in
   the project plan. This is an argument about data, not an AI feature.

**Weak spot to address.** A reviewer may see "IFRS 17 software" as existing technology.
The paper must show, with sourced facts about competing products, what is new.
Competitor research is still open (R-01).

**Protecting the lead (Innovationsschutz).** Software is hard to patent. Possible
alternatives: speed, know-how, the data model, trade secrets, client lock-in through
implementation. Founder to choose (open question 6).

### A4. What exists today (Stand der Umsetzung)

True today (PR-01, PR-02, PR-03):

- **Excel prototype, done 2026-12-12.** One fictional insurer, 10 synthetic policies,
  6 claims, three lines (motor third-party liability, motor own damage, property).
- It runs the whole chain in formulas: premiums → revenue and liability for remaining
  coverage → claims, simplified IBNR, discounting, risk adjustment at 75% → onerous
  test → journal entries → trial balance → P&L, balance sheet, liability roll-forward.
- **21 of 21 control checks pass** (re-run 2026-12-13).
- Simplifications: no reinsurance, fixed FX rate, approximate risk adjustment (no
  bootstrap yet), 23 method choices still draft defaults.
- **All data is synthetic. The insurer is fictional.** Its currency is the Albanian lek
  (from the earlier Western Balkans plan); a German EUR version is needed for German
  audiences (open question 4).
- **Not built yet:** the software engine (milestones M1–M7). No calendar dates set.

| Feature | Today | During the EXIST year | Needed later for a first marketable version |
|---|---|---|---|
| Data template, validation | Excel | **to plan with founder** | – |
| Reserving, IFRS 17 PAA | Excel, simplified | **to plan** | – |
| Journals, statements | Excel | **to plan** | – |
| Audit pack | – | **to plan** | – |
| Other standards (HGB, Solvency II) | – | – | **to decide** |
| Hosting, security, user access | – | – | **to decide** (out of scope today) |

### A5. Work plan for the funding year (Projektplanung) – skeleton

The EXIST year is 12 months (EX-01). The project plan has milestones M1–M7 with sizes,
not dates. A 12-month split is the founder's decision, made with `project-manager`.
The founder is not a software engineer (CLAUDE.md), so the plan must say who builds
the engine (open question 3).

---

## Part B – Why it is better than the status quo

*Ideenpapier 1.1 Innovation, 1.2 Kundennutzen, 3.1 Wettbewerb.*

### B1. The status quo, in the founder's words

All of this is **the founder's view from experience (FC-01, FC-02)**, not yet backed
by public evidence or interviews:

> "These insurers have legacy systems in claims and policy handling; fractured data
> landscape, lack of ability to reconcile their own numbers, let alone make decisions
> using them."

> "They all want to use AI, but there is no way they can do so with the current
> landscape they have. Using AI without clean systems and data is like putting a
> band-aid on a bullet wound. This has to change."

### B2. Four reasons it is better (founder: "all of the above")

| # | Argument | What supports it today | What is still missing |
|---|---|---|---|
| 1 | **One reconciled truth.** Accounting, actuarial and controlling numbers from one data set | Prototype: ledger ties to measurement; cash ties to input data; 21 checks pass | Test on real-sized, messy data (engine M1, M7) |
| 2 | **Ready for AI.** Clean, documented, reconciled data is the base any AI use needs | Design: one template, validation report, planned event ledger | Evidence that insurers' AI plans stall on data (FC-02) |
| 3 | **Faster, cheaper close** | None measured yet | Time and cost of today's close at target insurers; time of a run on the engine (FC-07, FC-03) |
| 4 | **Traceable for auditors** | Prototype: every figure is a formula traceable to inputs; deterministic journal ids | Audit pack (M7, planned); feedback from auditors |

### B3. The cost argument – a hypothesis, not a fact

Founder: "They can cut at least half of their finance department with this." (FC-03)

- Status: **hypothesis to validate.** No measurement, no customer, no study behind it yet.
- How to test it in the EXIST year: interview CFOs on today's close (people, days,
  external fees); time the engine on synthetic data of realistic size; compare.
- Wording for the Ideenpapier until then: "We expect a substantial reduction in
  manual close effort; quantifying it is a goal of the funding year (hypothesis)."
- Note for the founder: section 3.4 scores sustainability against the federal SDGs.
  "Cutting half the finance department" may read badly there; "freeing finance staff
  from data repair for analysis and steering" says the same thing more safely
  (open question 5).

### B4. Competition (Wettbewerb) – to research

The Ideenpapier needs ~2 pages with named competitors and a comparison table.
Groups to cover, all **to research with public sources (R-01)**:

| Alternative | Compare on |
|---|---|
| In-house Excel and legacy systems | Effort, error risk, reconciliation, audit findings |
| Big 4 and mid-size audit/advisory firms | Price model, speed, independence (they may audit the same insurer) |
| Actuarial consultancies | Depth, recurring cost, data ownership |
| IFRS 17 and finance software vendors | Price, implementation length, fit for small insurers |
| Group-provided tools | Not relevant: target is non-group insurers (FC-05) |

No competitor is named or compared until sourced (rule: compare on observable facts).

### B5. Why now

| Driver (founder) | Status |
|---|---|
| **Cost pressure** – "cut at least half of their finance department" | Hypothesis (FC-03) |
| **AI pressure** – "They all want to use AI" | Founder's claim (FC-02); public evidence to find |
| **Legacy end of life** – old policy and claims systems must be replaced | Founder's claim (FC-04); to verify, e.g. vendor support end dates, industry surveys |

---

## Part C – Who needs it

*Ideenpapier 1.2 Kundennutzen, 3.2 Markteintritt.*

### C1. Target customer

- **Germany first, then the EU** (BD-02).
- **Small property and casualty (P&C) insurers outside a group** (BD-03). Founder's
  reason: "usually group gives tools and guidelines, which are not necessarily good,
  but are constraints." (FC-05)
- **Buyer: the CFO** (FC-06).

### C2. Market size – what is sourced so far

| Fact | Value | Status |
|---|---|---|
| P&C insurers under BaFin supervision, 2025 | 193 | Sourced, preliminary (MK-01) |
| Of these: small and outside a group | ? | To verify (MK-02) |
| Small insurers under federal-state (Länder) supervision | ? | To verify (MK-03) |
| Non-life insurers in the EU | ? | To verify (MK-04) |

No market value (TAM/SAM/SOM) is given until MK-02 and a price exist. TAM (total
addressable market) = all spend on the problem; SAM (serviceable addressable market) =
the part [name] can reach; SOM (serviceable obtainable market) = the part it can
realistically win in the first years.

### C3. Market entry (Markteintritt)

- Entry segment: small non-group P&C insurers in Germany (BD-03).
- Customers spoken to so far: **none yet** (PR-04). The reviewers ask for pilot
  customers or letters of intent (LOI); these are optional attachments (EX-11).
- Possible multipliers, none contacted: audit firms, reinsurers, industry associations,
  the DAV network. To decide with the founder.
- Certifications or standards needed for market entry: to research (e.g. insurers'
  rules on outsourcing and IT; to check with a lawyer, see checklist below).

### C4. Reporting basis of the target – open question for the founder

The founder's choice stands: data first, then IFRS 17, then others (BD-04). The
evidence below bears on it and is presented for the founder's decision only:

- IFRS group accounts are **mandatory for capital-market-oriented parent companies**
  (§315e(1) HGB with Art. 4 of the IAS Regulation 1606/2002) and **optional for
  others** (§315e(3) HGB) (RP-01).
- German insurers' own statutory accounts follow HGB with the insurance-specific rules
  (§§341 ff. HGB, RechVersV) (RP-02, to verify).
- Supervisory reporting is Solvency II, except for "small insurers" under §211 VAG,
  which in turn excludes liability business (RP-03, to verify).

So a small, non-listed, non-group German P&C insurer is probably **not required** to
report under IFRS 17. If so, IFRS 17 as the first standard needs a reason the CFO
accepts (e.g. a future buyer, a capital-market plan, IFRS as a management view), or
HGB / Solvency II moves forward. See open question 1.

---

## Team, history, money, sustainability (outlines only)

**1.3 History of the idea.** Founder chose "credentials + story": qualified actuary
(DAV), IFRS 17 implementation and insurance FP&A experience, plus why they saw the
problem first-hand. The story text is still to be written by the founder; it must
contain nothing about the employer (rule 4). Link to the host university: open.

**2. Team.** Solo founder, possibly a sales co-founder (BD-05). The reviewers score
technical, business and industry skills (EX-13). Strong: industry and actuarial skill.
Gap: software engineering (founder is not a software engineer). A sales co-founder
fills a different gap. Open question 3.

**3.3 Financial plan.** Needs prices, a sales plan and a simple P&L to break-even.
Prices: not set (BD-07). Financing: EXIST stipend and budgets (EX-02 to EX-05), then
to decide (bootstrapping, loans, investors).

**3.4 Sustainability.** To draft: e.g. SDG 8 (decent work, productivity) and SDG 9
(industry, innovation). Founder to confirm.

**4. Budget for the funding year.** Coaching EUR 5,000; equipment and other costs up to
EUR 10,000 solo or EUR 30,000 as a team (EX-04, EX-05). Line items to plan.

---

## Slide outline (9 slides)

| # | Headline (the point) | Bullets | Evidence |
|---|---|---|---|
| 1 | **[name]: one reconciled truth for small insurers' numbers** | Finance engine for small P&C insurers · Germany first, then EU · Founder: qualified actuary (DAV), IFRS 17 and FP&A | BD-02, BD-03 |
| 2 | **Small insurers cannot reconcile their own numbers** | Legacy policy and claims systems · Fractured data landscape · "lack of ability to reconcile their own numbers, let alone make decisions using them" | Founder's view (FC-01) |
| 3 | **AI on bad data does not work** | "They all want to use AI" · "Using AI without clean systems and data is like putting a band-aid on a bullet wound." · "This has to change." | Founder's view (FC-02) |
| 4 | **[name] puts the data first, then the standards** | One template, one data layer · Then IFRS 17 (PAA): reserving, journals, P&L, disclosures · Then other standards on top · Every number traced to source | BD-04; PROJECT_PLAN M1–M7 (planned) |
| 5 | **Four reasons it beats today's close** | One reconciled truth · Ready for AI · Faster, cheaper close (to be measured) · Traceable for auditors | B2 table; FC-03, FC-07 hypotheses |
| 6 | **The prototype runs the full chain today** | Excel, 10 synthetic policies, fictional insurer · Premiums → reserves → IFRS 17 → journals → P&L · 21 of 21 checks pass · Engine planned, no dates | PR-01, PR-02; demo: prototype workbook |
| 7 | **Who needs it: small, independent P&C insurers – and their CFO** | 193 P&C insurers under BaFin supervision (2025, preliminary) · Target: small, outside a group · Buyer: CFO | MK-01; MK-02 to verify; FC-05, FC-06 |
| 8 | **Why now: cost, AI, legacy** | Cost pressure (hypothesis: at least half of the finance team's effort) · AI pressure · Legacy systems at end of life | FC-02, FC-03, FC-04 – all to validate |
| 9 | **The EXIST year turns the prototype into software and tests it with insurers** | Build engine M1–M7 (plan to set) · Interview CFOs, measure today's close · Licence + implementation + support model, prices to set · Team: solo, sales co-founder possible | EX-01; BD-01, BD-05, BD-07 |

Speaker notes: say "synthetic data" and "planned" every time slides 4 and 6 come up.
Say "hypothesis" on slide 8.

---

## Legal and regulatory points – to check with a lawyer or adviser

- Founder's current employment: EXIST excludes an active job; a dormant one
  (sabbatical) is allowed; paid side work max. 20 hours per month (EX-08). Also check
  the employment contract for side-activity, non-compete and IP clauses.
- IP: the host university should grant the start-up access to needed IP and transfer
  prototypes and IP after the project (EX-09). Clarify who owns the existing prototype
  and the code built during EXIST.
- Company must not be founded before the project starts (EX-10).
- Product development "on behalf of or in the direct interest of third parties" is
  excluded (EX-15): pilots with insurers must not turn into contract work.
- Insurers' outsourcing and IT rules (VAG, BaFin guidance, EU DORA), data protection
  (GDPR): affect how insurers can buy and use [name].
- Professional liability insurance; company form and location; tax.

## Technical claims to check before use

To `ifrs17-expert` / `insurance-accounting-expert` via the main session: "PAA",
"risk adjustment from bootstrap", "traceable for auditors", "audit pack",
"reconciles by construction", and the reporting-basis points RP-01 to RP-04.

## Open questions for the founder (ranked by what they block)

1. **EXIST eligibility** (blocks the whole application): date of your university
   degree (must be within 5 years at the start of funding, EX-07); how you would leave
   or pause your current job (EX-08); which German university's start-up service you
   will approach (EX-09).
2. **Reporting basis for German targets** (blocks Part A and the demo): keep
   IFRS 17 first, or move HGB / Solvency II forward? (C4, RP-01 to RP-04)
3. **Who builds the engine** (blocks the work plan and Team section): solo with
   tools, a technical co-founder, or freelancers paid from the equipment budget?
4. **Demo for German audiences:** keep the Albanian-lek prototype, or ask the main
   session for a EUR, German-style synthetic insurer?
5. **Wording of the cost claim** (FC-03): keep "cut at least half of their finance
   department", or "free at least half of the close effort for analysis"
   (hypothesis either way)?
6. **Innovation protection:** which lead do you defend (speed, know-how, data model,
   trade secrets)?
7. **Prices** (blocks 3.3): licence, implementation and support fees.
8. **Name** for [name].

Last updated: 2026-12-13.
