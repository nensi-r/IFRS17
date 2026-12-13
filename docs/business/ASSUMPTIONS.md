# Assumptions register

One table feeds every number in the business plan, the pitch and the financial model.
The plan and the pitch refer to IDs; each number appears only here.

Status values: sourced / assumption / to verify / confirmed by user / founder's claim
(hypothesis to validate).

Abbreviations: EGS = EXIST-Gründungsstipendium; PtJ = Projektträger Jülich (runs EXIST
for the ministry); BMWE = Federal Ministry for Economic Affairs and Energy.

Main EXIST sources (all accessed 2026-12-13):
- [H] PtJ, *Handbuch exist Gründungsstipendium*, 7th updated edition 2026, "Stand
  01.12.2026": https://exist.de/wp-content/uploads/2026/06/260716_Handbuch_EGT_2026_barrierefrei.pdf
- [R] Förderrichtlinie EXIST-Gründungsstipendium of 11 April 2023, as shown in the
  federal funding database: https://www.foerderdatenbank.de/FDB/Content/DE/Foerderprogramm/Bund/BMWi/exist-gruendungsstipendium.html
- [O] BMWE one-pager EXIST-Gründungsstipendium, "Stand: November 2025":
  https://exist.de/wp-content/uploads/2025/11/BMWE_Onepager_EXIST-Gruendungsstipendium_2025-DE_web-bf.pdf
- [G] "Anlage 2 – Ideenpapier", outline template:
  https://exist.de/wp-content/uploads/2026/09/Gliederung_Ideenpapier_exist_Gruendungsstipendium.docx

## EXIST programme rules

| ID | Assumption | Value | Unit | Basis / source | Status | Date |
|---|---|---|---|---|---|---|
| EX-01 | Funding period | 12 | months | [H] s.05 "Die Förderlaufzeit beträgt immer 1 Jahr"; [R] s.5 "bis zu einem Jahr"; one extension of up to 3 months only for the birth of a child | sourced | 2026-12-13 |
| EX-02 | Monthly stipend, university degree | 2,500 | EUR / month | [H] s.012; [R] s.5; [O]. Students 1,000; vocational training 2,000; child supplement 150 per child | sourced | 2026-12-13 |
| EX-03 | Monthly stipend, doctorate | 3,000 | EUR / month | [H] s.012; [R] s.5 | sourced | 2026-12-13 |
| EX-04 | Equipment and other costs (Sachausgaben) | 10,000 solo; 30,000 team | EUR | [H] s.05, s.018; [O] | sourced | 2026-12-13 |
| EX-05 | Coaching budget | 5,000 | EUR | [H] s.05, s.018; [O] | sourced | 2026-12-13 |
| EX-06 | Team size | 1 to 3 | persons | [H] s.05, s.012; [O] | sourced | 2026-12-13 |
| EX-07 | Graduate time limit | max. 5 years since degree (or since leaving a research post), degree completed at start of funding. One exception per team (vocational training or older degree); team should be mostly graduates | years | [H] s.012; [R] s.4.1; [O]. Whether the exception can apply to a solo founder: not stated; ask the EXIST hotline | sourced (solo case: to verify) | 2026-12-13 |
| EX-08 | Other work during funding | No active employment and no other living-cost stipend; dormant employment ("Gründungssabbatical") allowed; paid side work max. 20 hours per month | – | [H] s.07, s.012; [R] s.4.1. No explicit "full-time" wording found; the rules achieve it through these limits | sourced | 2026-12-13 |
| EX-09 | Host institution | Applicant is a German university or research institution in a start-up network (Gründungsnetzwerk); a professor employed there is mentor and signs a statement; the host provides a workplace and should give the start-up access to needed IP and transfer prototypes and IP after the project | – | [H] s.05, s.013–015; [O]. Degree may be from anywhere ([H] s.012) | sourced | 2026-12-13 |
| EX-10 | Company not yet founded | Founding during the funding year is allowed; not before project start | – | [H] s.012; [R] s.4.1 | sourced | 2026-12-13 |
| EX-11 | Ideenpapier format | Max. 15 pages, Arial 12 pt, 1.5 spacing; outline: 1 Business idea (1.1 Innovation, 1.2 Customer benefit, 1.3 History, 1.4 Status, 1.5 Project plan), 2 Team, 3 Implementation (3.1 Competition, 3.2 Market entry, 3.3 Financial plan, 3.4 Sustainability), 4 Budget; LOIs, mock-ups, video links may be attached | pages | [G]; [H] s.011 | sourced | 2026-12-13 |
| EX-12 | Language | Ideenpapier may be in English only if no team member speaks German | – | [H] s.012 (Praxistipps) | sourced | 2026-12-13 |
| EX-13 | Assessment | Formal check, then expert review in four areas: innovation and technology; market and business model; team and implementation; economics and sustainability. Votes: funding recommended / revise and resubmit / not recommended. Assessment sheet items listed in PITCH.md section 0 | – | [H] s.019 (Begutachtung, Bewertungsblatt) | sourced | 2026-12-13 |
| EX-14 | Timeline | Contact the start-up network about 6 months before start, Ideenpapier about 4 months before; decision 1–2 months after a complete application; interim presentation and business plan are milestones during funding. Applications possible at any time | months | [H] s.04, s.06, s.023 (averages, "können individuell variieren") | sourced | 2026-12-13 |
| EX-15 | Excluded work | Product development on behalf of, or in the direct interest of, third parties | – | [H] s.012 | sourced | 2026-12-13 |
| EX-16 | Stipend total for a solo graduate | 30,000 | EUR | = EX-02 × EX-01 (2,500 × 12); plus EX-04 and EX-05 budgets held by the university | derived | 2026-12-13 |

## Market (Germany, EU)

| ID | Assumption | Value | Unit | Basis / source | Status | Date |
|---|---|---|---|---|---|---|
| MK-01 | P&C insurers (Schaden-/Unfallversicherer) under BaFin supervision, 2025 | 193 | insurers | BaFin, Jahresbericht 2025, Tabelle 1, https://www.bafin.de/DE/die-bafin/publikationen-daten/jahresbericht/jahresbericht-2025/unternehmensaufsicht/versicherungsunternehmen/versicherungsunternehmen_node.html (accessed 2026-12-13). Footnote: figures preliminary | sourced (preliminary) | 2026-12-13 |
| MK-02 | Of MK-01: small and outside a group | ? | insurers | To derive from the BaFin statistics table for P&C insurers 2024 (xlsx, published 2025-11-17, bafin.de) plus group membership from annual reports; define "small" first | to verify | 2026-12-13 |
| MK-03 | Small insurers under federal-state (Länder) supervision, not in MK-01 | ? | insurers | State supervisory authorities' publications | to verify | 2026-12-13 |
| MK-04 | Non-life insurers in the EU, number and size | ? | insurers | EIOPA insurance statistics | to verify | 2026-12-13 |

## Reporting basis in Germany

| ID | Assumption | Value | Unit | Basis / source | Status | Date |
|---|---|---|---|---|---|---|
| RP-01 | IFRS group accounts mandatory for capital-market-oriented parents (§315e(1) HGB, Art. 4 Regulation (EC) 1606/2002); optional for other parents (§315e(3) HGB) | – | – | Official text: https://www.gesetze-im-internet.de/hgb/__315e.html (not reachable from here on 2026-12-13; content read from secondary law sites) | to verify (primary text) | 2026-12-13 |
| RP-02 | Individual statutory accounts of German insurers are under HGB with insurance rules (§§341 ff. HGB, RechVersV), whatever the group reporting | – | – | Strategist's understanding; not checked against the text | to verify | 2026-12-13 |
| RP-03 | Solvency II applies to German insurers except "small insurers" under §211 VAG; §211 excludes, among others, liability business and cross-border activity | – | – | §211 VAG, https://www.gesetze-im-internet.de/vag_2016/__211.html (not reachable on 2026-12-13; read from secondary law sites) | to verify | 2026-12-13 |
| RP-04 | The Solvency II review changed the Art. 4 thresholds that §211 VAG refers to | ? | EUR | Directive (EU) 2025/2; amounts and German application date not checked | to verify | 2026-12-13 |

## Founder's claims (hypotheses until evidence exists)

| ID | Claim | Value | Unit | Basis / source | Status | Date |
|---|---|---|---|---|---|---|
| FC-01 | Target insurers run legacy policy and claims systems, have a fractured data landscape and cannot reconcile their own numbers | – | – | Founder, round 1 (FOUNDER_ANSWERS.md, Q3) | founder's claim | 2026-12-13 |
| FC-02 | Target insurers all want to use AI but cannot with their current landscape ("band-aid on a bullet wound") | – | – | Founder, round 1 (Q3) and round 3 (R3.2 "AI pressure") | founder's claim | 2026-12-13 |
| FC-03 | With [name], insurers can "cut at least half of their finance department" | ≥ 50 | % of finance staff | Founder, round 3 (R3.2). No measurement or customer evidence | hypothesis to validate | 2026-12-13 |
| FC-04 | Legacy systems are reaching end of life | – | – | Founder, round 3 (R3.2) | founder's claim | 2026-12-13 |
| FC-05 | Group insurers are constrained by group tools and guidelines, so non-group insurers are the better target | – | – | Founder, round 1 (Q4) | founder's claim | 2026-12-13 |
| FC-06 | The CFO decides and can block | – | – | Founder, round 2 (R2.3) | founder's claim | 2026-12-13 |
| FC-07 | [name] makes the close faster and cheaper | – | – | Founder, round 2 (R2.4); nothing measured | hypothesis to validate | 2026-12-13 |

## Product status

| ID | Assumption | Value | Unit | Basis / source | Status | Date |
|---|---|---|---|---|---|---|
| PR-01 | Excel prototype done: 1 fictional insurer, 10 synthetic policies, 6 claims, 3 lines; 21 of 21 checks pass | 21/21 | checks | docs/PROJECT_PLAN.md milestone 0 (done 2026-12-12, re-run 2026-12-13) | sourced | 2026-12-13 |
| PR-02 | Software engine M1–M7 not started; no calendar dates | – | – | docs/PROJECT_PLAN.md section 2 | sourced | 2026-12-13 |
| PR-03 | Prototype data is in Albanian lek (ALL) with two EUR policies | – | – | CLAUDE.md, PITCH.md (earlier skeleton) | sourced | 2026-12-13 |
| PR-04 | Customers, pilots, LOIs, interviews | none | – | Founder, round 3 (R3.3 "None yet") | confirmed by user | 2026-12-13 |

## Founder's business decisions

| ID | Decision | Value | Unit | Basis / source | Status | Date |
|---|---|---|---|---|---|---|
| BD-01 | Offer: software licence + implementation + maintenance/testing for the first quarters, then support on demand | – | – | Founder, round 1 (Q1) | confirmed by user | 2026-12-13 |
| BD-02 | Market: Germany first, then the EU | – | – | Founder, round 1 (Q3, Q4) | confirmed by user | 2026-12-13 |
| BD-03 | Target: small non-life (P&C) insurers outside a group | – | – | Founder, rounds 1–2 (Q4, R2.2) | confirmed by user | 2026-12-13 |
| BD-04 | Reporting sequence: data first, then IFRS 17, then other standards on top | – | – | Founder, round 2 (R2.1) | confirmed by user (evidence RP-01–04 to review) | 2026-12-13 |
| BD-05 | Team: solo, possibly a sales co-founder | 1 | founders | Founder, round 4 (R4.2) | confirmed by user | 2026-12-13 |
| BD-06 | Product name | none | – | Founder, round 4 (R4.4); placeholder "[name]" | confirmed by user | 2026-12-13 |
| BD-07 | Prices (licence, implementation, support) | ? | EUR | Not asked yet | open | 2026-12-13 |
| BD-08 | Funding route: EXIST-Gründungsstipendium (not equity investors) | – | – | Founder, round 3 (R3.4) | confirmed by user | 2026-12-13 |

## Founder's eligibility

| ID | Assumption | Value | Unit | Basis / source | Status | Date |
|---|---|---|---|---|---|---|
| FE-01 | Founder is a recent graduate (degree within 5 years of funding start) | ? | date of degree | Founder, round 4 (R4.1 "Recent graduate"); degree date not given | to verify | 2026-12-13 |
| FE-02 | Founder is currently employed | yes (implied) | – | CLAUDE.md refers to "my employer"; leave or exit plan not given | to verify | 2026-12-13 |
| FE-03 | Host university / start-up network | ? | – | Not yet discussed | to verify | 2026-12-13 |

## Research still open

| ID | Item | Where to look | Status |
|---|---|---|---|
| R-01 | Competitors for small-insurer IFRS 17 / finance close in Germany: products, price models, implementation times | Vendor websites, public tenders, trade press | to verify |
| R-02 | Public evidence for FC-01, FC-02, FC-04 | BaFin publications, GDV, EIOPA, industry surveys | to verify |
