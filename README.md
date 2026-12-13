# IFRS 17 managed close – proof of concept

Quarterly IFRS 17 (Premium Allocation Approach) close for small non-life insurers, on
synthetic data only. The full brief is in [CLAUDE.md](CLAUDE.md).

| Path | What it is |
|---|---|
| `prototype/IFRS17_PAA_prototype_FY2027.xlsx` | Formula-driven Excel prototype: 10 synthetic policies → measurement → journals → trial balance → P&L, balance sheet, roll-forward, 21 control checks |
| `prototype/build_prototype.py` | Generates the workbook (`python prototype/build_prototype.py`) |
| `prototype/verify_prototype.py` | Recalculates it with LibreOffice and checks it against independent figures and switch scenarios |
| `prototype/web/` | Static copies of the results page and the agents page |
| `.claude/agents/` | Claude Code subagents: `ifrs17-expert` (measurement), `insurance-accounting-expert` (bookkeeping), `project-manager` (plan, status, decisions, scope), `business-strategist` (business plan, pitch, venture financials) |
| `docs/PROJECT_PLAN.md` | Milestones, next actions, decisions waiting, risks, backlog (kept by `project-manager`) |
| `docs/business/` | Business plan, pitch outline, assumptions register (kept by `business-strategist`) |
| `docs/DECISIONS.md` | Methodology decisions (prototype defaults are marked DRAFT) |
| `docs/LATER.md` | Ideas outside the PoC scope |
