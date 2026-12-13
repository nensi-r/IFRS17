"""
Build the IFRS 17 PAA Excel prototype (FY2027, 10 synthetic policies).

The workbook is FORMULA-DRIVEN: every calculated number is a live Excel formula, so each
figure can be traced cell by cell and assumptions on the 'Parameters' sheet can be changed.
This script only writes the synthetic inputs and the formulas; Excel / LibreOffice does
the arithmetic.

Run:   python prototype/build_prototype.py
Output: prototype/IFRS17_PAA_prototype_FY2027.xlsx

All data is synthetic and fictional ("DEMO-INS").
"""

import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).parent / "IFRS17_PAA_prototype_FY2027.xlsx"

# --------------------------------------------------------------------------------------
# Styles (colour legend is explained on the README sheet)
# --------------------------------------------------------------------------------------
F_TITLE = Font(bold=True, size=14)
F_H = Font(bold=True)
F_INPUT = Font(color="1F4E9E")  # blue = input
F_NOTE = Font(italic=True, color="666666")
FILL_INPUT = PatternFill("solid", fgColor="FFF7D6")  # light yellow = input cell
FILL_HEAD = PatternFill("solid", fgColor="DDE5F0")
FILL_TOTAL = PatternFill("solid", fgColor="F2F2F2")
FILL_DERIVED = PatternFill("solid", fgColor="EEEEEE")  # grey = helper column on an input sheet
FILL_OK = PatternFill("solid", fgColor="C6EFCE")
FILL_BAD = PatternFill("solid", fgColor="FFC7CE")
THIN = Side(style="thin", color="999999")
B_TOP = Border(top=THIN)

NUM = "#,##0;[Red]-#,##0"
NUM2 = "#,##0.00;[Red]-#,##0.00"
PCT = "0.00%"
DATE = "dd.mm.yyyy"

QUARTERS = [1, 2, 3, 4]
QCODES = ["2027Q1", "2027Q2", "2027Q3", "2027Q4"]
QSTART = [date(2027, 1, 1), date(2027, 4, 1), date(2027, 7, 1), date(2027, 10, 1)]
QEND = [date(2027, 3, 31), date(2027, 6, 30), date(2027, 9, 30), date(2027, 12, 31)]

LINES = ["motor_tpl", "motor_own_damage", "property"]
LCODE = {"motor_tpl": "MTPL", "motor_own_damage": "MOD", "property": "PROP"}


def head(ws, row, values, start_col=1):
    """Write a bold header row with a light-blue fill."""
    for i, v in enumerate(values):
        c = ws.cell(row=row, column=start_col + i, value=v)
        c.font = F_H
        c.fill = FILL_HEAD
        c.alignment = Alignment(wrap_text=True, vertical="top")


def inp(cell, value, fmt=None):
    """Write an input value (blue font, yellow fill)."""
    cell.value = value
    cell.font = F_INPUT
    cell.fill = FILL_INPUT
    if fmt:
        cell.number_format = fmt


def widths(ws, mapping):
    for letter, w in mapping.items():
        ws.column_dimensions[letter].width = w


def name(wb, nm, ref):
    """Workbook-level defined name, e.g. RateALL -> Parameters!$B$9."""
    wb.defined_names[nm] = DefinedName(nm, attr_text=ref)


wb = Workbook()

# ======================================================================================
# README
# ======================================================================================
ws = wb.active
ws.title = "README"
readme = [
    ("IFRS 17 PAA close – Excel prototype (FY2027, 10 synthetic policies)", F_TITLE),
    ("Fictional insurer DEMO-INS. Synthetic data only. Functional currency ALL.", None),
    ("", None),
    ("Purpose", F_H),
    ("Shows the whole chain on a hand-checkable scale: template data -> IFRS 17 PAA "
     "measurement -> journal entries -> trial balance -> P&L / balance sheet, with "
     "control checks.", None),
    ("", None),
    ("Sheet order (left to right = flow of the calculation)", F_H),
    ("Parameters      – all assumptions and switches (yellow cells). Every value is a "
     "PROTOTYPE DEFAULT that still needs the user's approval (see Open_Questions).", None),
    ("Policies, Premium_Tx, Claims, Claims_Val, Expenses – input data in the standard "
     "template layout (yellow). Grey columns are helper formulas.", None),
    ("Calc_Premium    – per policy and quarter: revenue, premiums, acquisition cash flows "
     "(IACF), LRC.", None),
    ("Calc_LIC        – per line x accident quarter x valuation quarter: case, IBNR (BF), "
     "discounting, risk adjustment, movement analysis.", None),
    ("Onerous         – onerous-contract test and loss component per line and quarter.", None),
    ("Results         – measurement results per line and quarter (one row per measure). "
     "Journals read from here.", None),
    ("CoA, Mapping    – fictional chart of accounts and posting key -> account mapping. "
     "Reports select on the CoA 'report line', so a client's own account numbers only "
     "change these two sheets.", None),
    ("Journals        – movement-based journal entries, one Dr and one Cr line per "
     "movement, line of business and quarter.", None),
    ("TrialBalance    – movements and closing balances per account and quarter.", None),
    ("PnL             – IFRS 17 P&L by quarter and by line of business.", None),
    ("BalanceSheet    – quarter-end balance sheet; insurance contract assets/liabilities "
     "netted per portfolio (IFRS 17.78).", None),
    ("Rollforward     – LRC / loss component / LIC reconciliation (IFRS 17.100) for a "
     "selectable period.", None),
    ("GL_vs_Measurement – ties between ledger and measurement: per movement, closing "
     "balances, and P&L.", None),
    ("Checks          – control checks; the master check must read OK.", None),
    ("Open_Questions  – methodology and accounting choices waiting for the user's decision.", None),
    ("", None),
    ("Colour legend", F_H),
    ("Blue text on yellow = input / assumption. Black = formula. Grey fill = helper "
     "formula on an input sheet. Green/red = check result.", None),
    ("", None),
    ("Key simplifications (all listed in Open_Questions)", F_H),
    ("All policies incept in 2027 -> opening balances nil, no transition. One group per "
     "line and cohort. No reinsurance. Constant EUR/ALL rate (no FX differences); journals "
     "in functional currency only. IBNR by Bornhuetter-Ferguson with assumed reporting "
     "pattern (no triangles with 10 policies). RA by lognormal CV approximation instead "
     "of bootstrap. Flat discount rate with a locked settlement date per accident quarter. "
     "No claims-handling (ULAE) provision.", None),
    ("", None),
    ("How it was built", F_H),
    ("Generated by prototype/build_prototype.py. Designed and reviewed by the project's "
     "ifrs17-expert (measurement) and insurance-accounting-expert (bookkeeping) agents; "
     "verified with prototype/verify_prototype.py (LibreOffice recalculation, independent "
     "expected figures, switch scenarios).", None),
]
for i, (t, f) in enumerate(readme, start=1):
    c = ws.cell(row=i, column=1, value=t)
    if f:
        c.font = f
    c.alignment = Alignment(wrap_text=True, vertical="top")
widths(ws, {"A": 120})

# ======================================================================================
# Parameters
# ======================================================================================
P = wb.create_sheet("Parameters")
P["A1"] = "Parameters and switches"
P["A1"].font = F_TITLE
P["A2"] = "All values are prototype defaults – user to confirm (see Open_Questions)."
P["A2"].font = F_NOTE
head(P, 3, ["Parameter", "Value", "Unit / options", "IFRS 17 reference / note"])
glob = [
    # (row, label, value, fmt, unit, note, defined name)
    (4, "Entity", "DEMO-INS", None, "text", "Fictional insurer", "Entity"),
    (5, "Run id", "PROTO-2027-v1", None, "text", "Printed on every journal line", "RunID"),
    (6, "Reporting year", 2027, "0", "year", "", "RepYear"),
    (7, "Functional currency", "ALL", None, "ISO", "Journals are in functional currency",
     "FuncCcy"),
    (8, "Share capital paid in on 01.01.2027", 50_000_000, NUM, "ALL",
     "Opening cash so the bank never goes negative", "Capital"),
    (9, "Discount rate ALL (flat, annual)", 0.04, PCT, "% p.a.",
     "Risk-free + illiquidity premium 0 (B80). Constant curve -> no rate-change effect",
     "RateALL"),
    (10, "Discount rate EUR (flat, annual)", 0.025, PCT, "% p.a.",
     "Not used yet: all discounted claims are ALL", "RateEUR"),
    (11, "Risk adjustment confidence level", 0.75, PCT, "percentile",
     "Disclosed per 17.119", "RA_p"),
    (12, "z-value of the confidence level", "=NORMSINV(RA_p)", "0.0000", "formula",
     "Standard normal quantile", "RA_z"),
    (13, "Forward attributable expense ratio (onerous test)", 0.06, PCT,
     "% of unearned premium", "Expected future attributable expenses", "ExpRatio"),
    (14, "Onerous threshold (expected combined ratio)", 1.00, PCT, "%",
     "Facts-and-circumstances indicator, 17.57", "OnerousThreshold"),
    (15, "Past-service basis for claims movements", "accident_year", None,
     "accident_year / accident_quarter",
     "accident_year: all 2027 accidents are current-period, so quarters add up to the "
     "annual view; accident_quarter: development on earlier quarters = past service",
     "PastServiceBasis"),
]
for r, label, val, fmt, unit, note, nm in glob:
    P.cell(row=r, column=1, value=label)
    c = P.cell(row=r, column=2)
    if isinstance(val, str) and val.startswith("="):
        c.value = val
        if fmt:
            c.number_format = fmt
    else:
        inp(c, val, fmt)
    P.cell(row=r, column=3, value=unit)
    P.cell(row=r, column=4, value=note)
    name(wb, nm, f"Parameters!$B${r}")

dv = DataValidation(type="list", formula1='"accident_year,accident_quarter"')
P.add_data_validation(dv)
dv.add("B15")

# Quarter table
P["A18"] = "Reporting quarters"
P["A18"].font = F_H
head(P, 19, ["Quarter", "Number", "Start", "End", "Period code"])
for i, q in enumerate(QUARTERS):
    r = 20 + i
    P.cell(row=r, column=1, value=f"Q{q}")
    P.cell(row=r, column=2, value=q)
    inp(P.cell(row=r, column=3), QSTART[i], DATE)
    inp(P.cell(row=r, column=4), QEND[i], DATE)
    P.cell(row=r, column=5, value=QCODES[i])
QS = {q: f"Parameters!$C${19 + q}" for q in QUARTERS}  # quarter start cell
QE = {q: f"Parameters!$D${19 + q}" for q in QUARTERS}  # quarter end cell

# FX table
P["A25"] = "FX rates (ALL per 1 unit of currency), per quarter"
P["A25"].font = F_H
head(P, 26, ["Currency", "Q1", "Q2", "Q3", "Q4", "Note"])
for r, ccy, rate in [(27, "ALL", 1), (28, "EUR", 100)]:
    P.cell(row=r, column=1, value=ccy)
    for q in QUARTERS:
        inp(P.cell(row=r, column=1 + q), rate, "#,##0.00")
P["F28"] = "Constant rate: no FX differences in v1 (simplification)"
P["F28"].font = F_NOTE
FX_TBL = "Parameters!$B$27:$E$28"
FX_CCY = "Parameters!$A$27:$A$28"


def fx(ccy_ref, q_ref):
    """Formula: FX rate for a currency in a quarter (quarter number clipped to 1..4)."""
    return f"INDEX({FX_TBL},MATCH({ccy_ref},{FX_CCY},0),MIN(MAX({q_ref},1),4))"


# Line parameters
P["A30"] = "Parameters by line of business (portfolio)"
P["A30"].font = F_H
head(P, 31, ["line_of_business", "Code", "IACF treatment", "Expected loss ratio (ELR)",
             "% unreported age 0", "age 1", "age 2", "age 3", "Discount LIC?",
             "Settlement term T (years)", "CV of unpaid claims", "RA % of PV (formula)"])
line_params = {
    #             IACF     ELR   u0    u1    u2    u3   disc   T    CV
    "motor_tpl": ("defer", 0.65, 0.70, 0.50, 0.40, 0.35, "Yes", 2.0, 0.20),
    "motor_own_damage": ("defer", 0.60, 0.20, 0.05, 0.00, 0.00, "No", 0.5, 0.10),
    "property": ("defer", 0.40, 0.30, 0.10, 0.00, 0.00, "No", 0.5, 0.15),
}
for i, ln in enumerate(LINES):
    r = 32 + i
    iacf, elr, u0, u1, u2, u3, disc, T, cv = line_params[ln]
    P.cell(row=r, column=1, value=ln)
    P.cell(row=r, column=2, value=LCODE[ln])
    inp(P.cell(row=r, column=3), iacf)
    inp(P.cell(row=r, column=4), elr, PCT)
    for j, u in enumerate([u0, u1, u2, u3]):
        inp(P.cell(row=r, column=5 + j), u, PCT)
    inp(P.cell(row=r, column=9), disc)
    inp(P.cell(row=r, column=10), T, "0.00")
    inp(P.cell(row=r, column=11), cv, PCT)
    # Lognormal approximation: RA% = exp(-s^2/2 + z*s) - 1 with s^2 = ln(1+CV^2)
    P.cell(row=r, column=12,
           value=f"=EXP(-LN(1+K{r}^2)/2+RA_z*SQRT(LN(1+K{r}^2)))-1").number_format = PCT
P["A36"] = ("Settlement term T and discounting apply only where 'Discount LIC?' = Yes "
            "(17.59(b): claims expected to be paid within one year need not be discounted). "
            "RA % = exp(-s²/2 + z·s) - 1, s² = ln(1+CV²): the percentile of a lognormal "
            "distribution of unpaid claims with mean = PV.")
P["A36"].font = F_NOTE
dv2 = DataValidation(type="list", formula1='"defer,expense"')
dv3 = DataValidation(type="list", formula1='"Yes,No"')
P.add_data_validation(dv2)
P.add_data_validation(dv3)
dv2.add("C32:C34")
dv3.add("I32:I34")
LN_NAMES = "Parameters!$A$32:$A$34"


def lp(col_letter, line_ref):
    """Formula: look up a line parameter (column of the line table) for a line."""
    return f"INDEX(Parameters!${col_letter}$32:${col_letter}$34,MATCH({line_ref},{LN_NAMES},0))"


widths(P, {"A": 46, "B": 16, "C": 18, "D": 20, "E": 12, "F": 9, "G": 9, "H": 9,
           "I": 12, "J": 14, "K": 12, "L": 14})
P["D3"].alignment = Alignment(wrap_text=False)

# ======================================================================================
# Input sheets (standard template layout)
# ======================================================================================
policies = [
    # id, product, line, inception, expiry, ccy, sum insured, written premium, acq. costs, cancellation
    ("P01", "Motor TPL (compulsory)", "motor_tpl", date(2027, 1, 1), date(2027, 12, 31), "ALL",
     100_000_000, 7_300_000, 730_000, None),
    ("P02", "Motor TPL (compulsory)", "motor_tpl", date(2027, 4, 1), date(2028, 3, 31), "ALL",
     100_000_000, 3_660_000, 366_000, None),
    ("P03", "Motor TPL (compulsory)", "motor_tpl", date(2027, 7, 1), date(2028, 6, 30), "ALL",
     100_000_000, 5_490_000, 549_000, None),
    ("P04", "Motor own damage", "motor_own_damage", date(2027, 1, 1), date(2027, 12, 31), "ALL",
     30_000_000, 1_460_000, 292_000, None),
    ("P05", "Motor own damage", "motor_own_damage", date(2027, 1, 1), date(2027, 12, 31), "ALL",
     60_000_000, 3_650_000, 730_000, date(2027, 6, 30)),
    ("P06", "Motor own damage", "motor_own_damage", date(2027, 10, 1), date(2028, 9, 30), "EUR",
     300_000, 18_300, 3_660, None),
    ("P07", "Property – commercial", "property", date(2027, 1, 1), date(2027, 12, 31), "ALL",
     1_000_000_000, 2_190_000, 438_000, None),
    ("P08", "Property – commercial", "property", date(2027, 4, 1), date(2028, 3, 31), "ALL",
     1_500_000_000, 3_660_000, 732_000, None),
    ("P09", "Property – commercial", "property", date(2027, 7, 1), date(2028, 6, 30), "EUR",
     20_000_000, 45_750, 9_150, None),
    ("P10", "Property – commercial", "property", date(2027, 7, 1), date(2027, 12, 31), "ALL",
     400_000_000, 920_000, 184_000, None),
]
NPOL = len(policies)

S = wb.create_sheet("Policies")
head(S, 1, ["policy_id", "product", "line_of_business", "inception_date", "expiry_date",
            "currency", "sum_insured", "written_premium", "acquisition_costs",
            "cancellation_date", "Note (not part of template)"])
pol_notes = {
    "P02": "Quarterly instalments; the 01.01.2028 instalment is not yet due at year-end",
    "P05": "Cancelled 30.06.2027, pro-rata refund paid; no commission clawback",
    "P06": "EUR policy",
    "P08": "Two instalments; the 01.10.2027 instalment is overdue and unpaid at year-end",
    "P09": "EUR policy; large claim C6 in Q4",
    "P10": "6-month policy",
}
for i, p in enumerate(policies):
    r = 2 + i
    for j, v in enumerate(p):
        c = S.cell(row=r, column=1 + j)
        fmt = DATE if isinstance(v, date) else (NUM if isinstance(v, (int, float)) else None)
        inp(c, v, fmt)
    S.cell(row=r, column=11, value=pol_notes.get(p[0], "")).font = F_NOTE
S["A14"] = ("Amounts in policy currency. Sum insured for motor TPL = fictional statutory "
            "limit. Premiums and commissions are round daily rates x days of cover "
            "(2028 is a leap year).")
S["A14"].font = F_NOTE
widths(S, {"A": 10, "B": 24, "C": 18, "D": 13, "E": 13, "F": 9, "G": 15, "H": 15, "I": 15,
           "J": 15, "K": 70})
POL_RNG = f"Policies!$A$2:$A${1 + NPOL}"

# Premium transactions
ptx = [
    ("P01", date(2027, 1, 1), 7_300_000, "written"), ("P01", date(2027, 1, 1), 7_300_000, "received"),
    ("P02", date(2027, 4, 1), 3_660_000, "written"), ("P02", date(2027, 4, 1), 915_000, "received"),
    ("P02", date(2027, 7, 1), 915_000, "received"), ("P02", date(2027, 10, 1), 915_000, "received"),
    ("P03", date(2027, 7, 1), 5_490_000, "written"), ("P03", date(2027, 7, 1), 5_490_000, "received"),
    ("P04", date(2027, 1, 1), 1_460_000, "written"), ("P04", date(2027, 1, 1), 1_460_000, "received"),
    ("P05", date(2027, 1, 1), 3_650_000, "written"), ("P05", date(2027, 1, 1), 3_650_000, "received"),
    ("P05", date(2027, 6, 30), -1_840_000, "written"), ("P05", date(2027, 6, 30), 1_840_000, "refunded"),
    ("P06", date(2027, 10, 1), 18_300, "written"), ("P06", date(2027, 10, 1), 18_300, "received"),
    ("P07", date(2027, 1, 1), 2_190_000, "written"), ("P07", date(2027, 1, 1), 2_190_000, "received"),
    ("P08", date(2027, 4, 1), 3_660_000, "written"), ("P08", date(2027, 4, 1), 1_830_000, "received"),
    ("P09", date(2027, 7, 1), 45_750, "written"), ("P09", date(2027, 7, 1), 45_750, "received"),
    ("P10", date(2027, 7, 1), 920_000, "written"), ("P10", date(2027, 7, 1), 920_000, "received"),
]
T = wb.create_sheet("Premium_Tx")
head(T, 1, ["policy_id", "transaction_date", "amount", "type", "currency (helper)",
            "quarter no. (helper)", "FX rate (helper)", "amount ALL (helper)"])
NTX = len(ptx)
for i, (pid, d, amt, typ) in enumerate(ptx):
    r = 2 + i
    inp(T.cell(row=r, column=1), pid)
    inp(T.cell(row=r, column=2), d, DATE)
    inp(T.cell(row=r, column=3), amt, NUM)
    inp(T.cell(row=r, column=4), typ)
    T.cell(row=r, column=5, value=f"=INDEX(Policies!$F$2:$F${1 + NPOL},MATCH(A{r},{POL_RNG},0))")
    T.cell(row=r, column=6,
           value=f"=IF(YEAR(B{r})=RepYear,ROUNDUP(MONTH(B{r})/3,0),IF(YEAR(B{r})<RepYear,0,5))")
    T.cell(row=r, column=7, value="=" + fx(f"E{r}", f"F{r}")).number_format = "#,##0.00"
    T.cell(row=r, column=8, value=f"=C{r}*G{r}").number_format = NUM
    for cc in range(5, 9):
        T.cell(row=r, column=cc).fill = FILL_DERIVED
TXN_END = 1 + NTX  # last data row (extend if rows are added)
T[f"A{NTX + 3}"] = ("Amounts in policy currency; refunds are positive amounts of type "
                    "'refunded'. A cancellation also books a negative 'written' "
                    "transaction (return premium). Overdue / not-yet-due instalments "
                    "simply have no 'received' row.")
T[f"A{NTX + 3}"].font = F_NOTE
widths(T, {"A": 10, "B": 15, "C": 14, "D": 10, "E": 12, "F": 12, "G": 12, "H": 15})
TX = {c: f"Premium_Tx!${c}$2:${c}${TXN_END}" for c in "ABCDEFGH"}

# Claims (master data)
claims = [
    ("C1", "P01", date(2027, 2, 15), date(2027, 2, 20), "open", "Bodily injury; adverse development in Q4"),
    ("C2", "P02", date(2027, 5, 10), date(2027, 7, 5), "open", "Accident in Q2, reported only in Q3 (IBNR at Q2)"),
    ("C3", "P04", date(2027, 3, 5), date(2027, 3, 8), "closed", "Settled 20k below case reserve"),
    ("C4", "P05", date(2027, 4, 20), date(2027, 4, 22), "closed", "Claim on the policy cancelled 30.06"),
    ("C5", "P07", date(2027, 8, 10), date(2027, 8, 12), "closed", "Settled 50k above case reserve"),
    ("C6", "P09", date(2027, 11, 15), date(2027, 11, 20), "open", "Large event, EUR 15,000"),
]
NCL = len(claims)
C = wb.create_sheet("Claims")
head(C, 1, ["claim_id", "policy_id", "accident_date", "report_date", "status (at 31.12.2027)",
            "line (helper)", "currency (helper)", "accident quarter (helper)", "Note"])
for i, (cid, pid, ad, rd, st, note) in enumerate(claims):
    r = 2 + i
    inp(C.cell(row=r, column=1), cid)
    inp(C.cell(row=r, column=2), pid)
    inp(C.cell(row=r, column=3), ad, DATE)
    inp(C.cell(row=r, column=4), rd, DATE)
    inp(C.cell(row=r, column=5), st)
    C.cell(row=r, column=6, value=f"=INDEX(Policies!$C$2:$C${1 + NPOL},MATCH(B{r},{POL_RNG},0))")
    C.cell(row=r, column=7, value=f"=INDEX(Policies!$F$2:$F${1 + NPOL},MATCH(B{r},{POL_RNG},0))")
    C.cell(row=r, column=8, value=f"=ROUNDUP(MONTH(C{r})/3,0)")
    for cc in (6, 7, 8):
        C.cell(row=r, column=cc).fill = FILL_DERIVED
    C.cell(row=r, column=9, value=note).font = F_NOTE
widths(C, {"A": 10, "B": 10, "C": 13, "D": 13, "E": 14, "F": 18, "G": 10, "H": 12, "I": 50})
CL_RNG = f"Claims!$A$2:$A${1 + NCL}"

# Claims valuations: cumulative paid and case reserve per quarter-end (policy currency)
cval = {
    "C1": [(0, 1_200_000), (300_000, 900_000), (500_000, 700_000), (600_000, 1_000_000)],
    "C2": [None, None, (0, 1_500_000), (200_000, 1_300_000)],
    "C3": [(0, 400_000), (380_000, 0), (380_000, 0), (380_000, 0)],
    "C4": [None, (150_000, 100_000), (250_000, 0), (250_000, 0)],
    "C5": [None, None, (200_000, 600_000), (750_000, 0)],
    "C6": [None, None, None, (0, 15_000)],
}
V = wb.create_sheet("Claims_Val")
head(V, 1, ["claim_id", "valuation_date", "paid_to_date", "case_reserve", "line (helper)",
            "accident quarter (helper)", "valuation quarter (helper)", "FX rate (helper)",
            "paid_to_date ALL (helper)", "case_reserve ALL (helper)"])
r = 2
for cid, hist in cval.items():
    for qi, v in enumerate(hist):
        if v is None:
            continue
        inp(V.cell(row=r, column=1), cid)
        inp(V.cell(row=r, column=2), QEND[qi], DATE)
        inp(V.cell(row=r, column=3), v[0], NUM)
        inp(V.cell(row=r, column=4), v[1], NUM)
        V.cell(row=r, column=5, value=f"=INDEX(Claims!$F$2:$F${1 + NCL},MATCH(A{r},{CL_RNG},0))")
        V.cell(row=r, column=6, value=f"=INDEX(Claims!$H$2:$H${1 + NCL},MATCH(A{r},{CL_RNG},0))")
        V.cell(row=r, column=7, value=f"=ROUNDUP(MONTH(B{r})/3,0)")
        V.cell(row=r, column=8,
               value="=" + fx(f"INDEX(Claims!$G$2:$G${1 + NCL},MATCH(A{r},{CL_RNG},0))",
                              f"G{r}")).number_format = "#,##0.00"
        V.cell(row=r, column=9, value=f"=C{r}*H{r}").number_format = NUM
        V.cell(row=r, column=10, value=f"=D{r}*H{r}").number_format = NUM
        for cc in range(5, 11):
            V.cell(row=r, column=cc).fill = FILL_DERIVED
        r += 1
NCV = r - 2
V[f"A{r + 1}"] = ("One row per claim per quarter-end valuation once reported. Amounts are "
                  "cumulative, in policy currency (C6 is in EUR).")
V[f"A{r + 1}"].font = F_NOTE
CV_END = 1 + NCV
CVR = {c: f"Claims_Val!${c}$2:${c}${CV_END}" for c in "ABCDEFGHIJ"}
widths(V, {"A": 10, "B": 14, "C": 14, "D": 14, "E": 18, "F": 12, "G": 12, "H": 10, "I": 16,
           "J": 16})

# Expenses (new input – not yet in the template)
X = wb.create_sheet("Expenses")
head(X, 1, ["period", "line_of_business", "expense_type", "amount_ALL",
            "quarter no. (helper)"])
att = {"motor_tpl": 200_000, "motor_own_damage": 80_000, "property": 120_000}
NON_ATTR = 350_000  # per quarter, entity level (not attributable to portfolios, B66(d))
r = 2
for qi, qc in enumerate(QCODES):
    rows_ = [(ln, "attributable", att[ln]) for ln in LINES]
    rows_.append(("unallocated", "non_attributable", NON_ATTR))
    for ln, typ, amt in rows_:
        inp(X.cell(row=r, column=1), qc)
        inp(X.cell(row=r, column=2), ln)
        inp(X.cell(row=r, column=3), typ)
        inp(X.cell(row=r, column=4), amt, NUM)
        X.cell(row=r, column=5, value=f"=VALUE(RIGHT(A{r},1))").fill = FILL_DERIVED
        r += 1
X[f"A{r + 1}"] = ("NEW INPUT (not yet in the template): 'attributable' = other directly "
                  "attributable expenses (claims handling, policy administration) -> "
                  "insurance service expense; 'non_attributable' = overheads outside the "
                  "insurance service result (B66(d)), captured at entity level "
                  "('unallocated'). Incurred and paid in the same quarter.")
X[f"A{r + 1}"].font = F_NOTE
X_END = r - 1
XR = {c: f"Expenses!${c}$2:${c}${X_END}" for c in "ABCDE"}
widths(X, {"A": 10, "B": 18, "C": 18, "D": 14, "E": 12})

# ======================================================================================
# Calc_Premium – per policy, vertical blocks (one block per measure, quarters as columns)
# ======================================================================================
CP = wb.create_sheet("Calc_Premium")
CP["A1"] = "Premium side per policy: revenue, premiums, IACF and LRC (amounts in ALL)"
CP["A1"].font = F_TITLE
CP["A2"] = ("Cover days include both inception and expiry date. Revenue by passage of time "
            "(B126). LRC = premiums received - refunds - revenue - IACF paid + IACF "
            "amortised (17.55); IACF terms only if the line defers IACF.")
CP["A2"].font = F_NOTE

attr_cols = ["policy_id", "line", "currency", "inception", "expiry", "cancellation",
             "end of cover", "days of cover (contract)", "PAA eligibility (17.53(b))",
             "FX at inception", "written premium ALL", "acquisition costs ALL",
             "premium per day", "IACF per day", "IACF treatment",
             "net expected premium ALL (written incl. cancellations)", "days covered (to end of cover)"]
head(CP, 4, attr_cols)
A0 = 5  # first policy row of the attribute block
for i in range(NPOL):
    r = A0 + i
    s = 2 + i  # row on Policies
    CP.cell(row=r, column=1, value=f"=Policies!A{s}")
    CP.cell(row=r, column=2, value=f"=Policies!C{s}")
    CP.cell(row=r, column=3, value=f"=Policies!F{s}")
    CP.cell(row=r, column=4, value=f"=Policies!D{s}").number_format = DATE
    CP.cell(row=r, column=5, value=f"=Policies!E{s}").number_format = DATE
    CP.cell(row=r, column=6, value=f'=IF(Policies!J{s}="","",Policies!J{s})').number_format = DATE
    CP.cell(row=r, column=7, value=f'=IF(F{r}="",E{r},F{r})').number_format = DATE
    CP.cell(row=r, column=8, value=f"=E{r}-D{r}+1").number_format = "0"
    CP.cell(row=r, column=9, value=f'=IF(E{r}<=EDATE(D{r},12)-1,"OK (<= 1 year)","FLAG: > 1 year")')
    qd = f"IF(YEAR(D{r})=RepYear,ROUNDUP(MONTH(D{r})/3,0),0)"
    CP.cell(row=r, column=10, value="=" + fx(f"C{r}", qd)).number_format = "#,##0.00"
    CP.cell(row=r, column=11, value=f"=Policies!H{s}*J{r}").number_format = NUM
    CP.cell(row=r, column=12, value=f"=Policies!I{s}*J{r}").number_format = NUM
    CP.cell(row=r, column=13, value=f"=K{r}/H{r}").number_format = NUM2
    CP.cell(row=r, column=14, value=f"=L{r}/H{r}").number_format = NUM2
    CP.cell(row=r, column=15, value="=" + lp("C", f"B{r}"))
    CP.cell(row=r, column=16,
            value=f'=SUMIFS({TX["H"]},{TX["A"]},A{r},{TX["D"]},"written")').number_format = NUM
    CP.cell(row=r, column=17, value=f"=G{r}-D{r}+1").number_format = "0"
widths(CP, {"A": 12, "B": 18, "C": 9, "D": 12, "E": 12, "F": 12, "G": 12, "H": 10, "I": 16,
            "J": 9, "K": 14, "L": 14, "M": 12, "N": 11, "O": 10, "P": 18, "Q": 12})

BLOCK_H = NPOL + 5
blocks = {}  # measure key -> first data row


def a(colname, i):
    """Reference to an attribute cell of policy i on Calc_Premium."""
    letter = col(attr_cols.index(colname) + 1)
    return f"${letter}{A0 + i}"


block_defs = [
    ("DAYS", "Days covered in the quarter", "flow"),
    ("REV", "Insurance revenue (passage of time; cancellation true-up in the cancellation quarter)", "flow"),
    ("RECV", "Premiums received", "flow"),
    ("REFD", "Premiums refunded", "flow"),
    ("IACFP", "Acquisition cash flows (IACF) paid – at inception", "flow"),
    ("IACFA", "IACF amortisation (only if deferred; remainder written off on cancellation)", "flow"),
    ("EXPP", "Expected premium to date (written incl. cancellations, dated <= quarter-end)", "balance"),
    ("CUMREV", "Cumulative revenue to date", "balance"),
    ("UPR", "Unearned expected premium (for the onerous test)", "balance"),
    ("UNIACF", "Unamortised IACF (deferred lines only)", "balance"),
    ("FUTPREM", "Expected premium not yet received (future premium inflows, for the onerous test)", "balance"),
    ("LRC", "LRC excluding loss component – closing (liability +, asset -)", "balance"),
]
row0 = A0 + NPOL + 2
for bi, (key, title, kind) in enumerate(block_defs):
    t = row0 + bi * BLOCK_H
    CP.cell(row=t, column=1, value=f"{bi + 1}. {title}").font = F_H
    head(CP, t + 1, ["policy_id", "line", "Q1", "Q2", "Q3", "Q4",
                     "FY" if kind == "flow" else "31.12 (= Q4)"])
    d0 = t + 2
    blocks[key] = d0
    for i in range(NPOL):
        r = d0 + i
        CP.cell(row=r, column=1, value=f"={a('policy_id', i)}")
        CP.cell(row=r, column=2, value=f"={a('line', i)}")
        for q in QUARTERS:
            c = col(2 + q)  # C..F
            prevc = col(1 + q)
            qs, qe = QS[q], QE[q]
            inc, exp_, canc, end = a("inception", i), a("expiry", i), a("cancellation", i), a("end of cover", i)
            in_q_canc = f'AND({canc}<>"",{canc}>={qs},{canc}<={qe})'
            dref = f"{c}{blocks['DAYS'] + i}" if key != "DAYS" else None
            if key == "DAYS":
                f = f"=MAX(0,MIN({end},{qe})-MAX({inc},{qs})+1)"
            elif key == "REV":
                f = (f"={a('premium per day', i)}*{dref}"
                     f"+IF({in_q_canc},{a('net expected premium ALL (written incl. cancellations)', i)}"
                     f"-{a('premium per day', i)}*{a('days covered (to end of cover)', i)},0)")
            elif key in ("RECV", "REFD"):
                typ = "received" if key == "RECV" else "refunded"
                f = f'=SUMIFS({TX["H"]},{TX["A"]},$A{r},{TX["D"]},"{typ}",{TX["F"]},{q})'
            elif key == "IACFP":
                f = f"=IF(AND({inc}>={qs},{inc}<={qe}),{a('acquisition costs ALL', i)},0)"
            elif key == "IACFA":
                f = (f'=IF({a("IACF treatment", i)}="defer",{a("IACF per day", i)}*{dref}'
                     f"+IF({in_q_canc},{a('IACF per day', i)}*({exp_}-{canc}),0),0)")
            elif key == "EXPP":
                f = f'=SUMIFS({TX["H"]},{TX["A"]},$A{r},{TX["D"]},"written",{TX["B"]},"<="&{qe})'
            elif key == "CUMREV":
                rv = blocks["REV"] + i
                f = f"=SUM($C{rv}:{c}{rv})"
            elif key == "UPR":
                f = f"={c}{blocks['EXPP'] + i}-{c}{blocks['CUMREV'] + i}"
            elif key == "UNIACF":
                p_, am = blocks["IACFP"] + i, blocks["IACFA"] + i
                f = (f'=IF({a("IACF treatment", i)}="defer",'
                     f"SUM($C{p_}:{c}{p_})-SUM($C{am}:{c}{am}),0)")
            elif key == "FUTPREM":
                rc, rf = blocks["RECV"] + i, blocks["REFD"] + i
                f = f"={c}{blocks['EXPP'] + i}-SUM($C{rc}:{c}{rc})+SUM($C{rf}:{c}{rf})"
            elif key == "LRC":
                rc, rf, rv = blocks["RECV"] + i, blocks["REFD"] + i, blocks["REV"] + i
                f = (f"=SUM($C{rc}:{c}{rc})-SUM($C{rf}:{c}{rf})-SUM($C{rv}:{c}{rv})"
                     f"-{c}{blocks['UNIACF'] + i}")
            CP[f"{c}{r}"] = f
            CP[f"{c}{r}"].number_format = "0" if key == "DAYS" else NUM
        CP[f"G{r}"] = f"=SUM(C{r}:F{r})" if kind == "flow" else f"=F{r}"
        CP[f"G{r}"].number_format = "0" if key == "DAYS" else NUM
    tr = d0 + NPOL
    CP.cell(row=tr, column=1, value="Total").font = F_H
    for cc in "CDEFG":
        CP[f"{cc}{tr}"] = f"=SUM({cc}{d0}:{cc}{tr - 1})"
        CP[f"{cc}{tr}"].number_format = "0" if key == "DAYS" else NUM
        CP[f"{cc}{tr}"].font = F_H
        CP[f"{cc}{tr}"].fill = FILL_TOTAL
CP.freeze_panes = "C5"


def cp_sum_line(key, q, line_ref):
    """Formula: sum of a Calc_Premium block for one line in quarter q."""
    d0 = blocks[key]
    c = col(2 + q)
    return f"SUMIFS(Calc_Premium!${c}${d0}:${c}${d0 + NPOL - 1},Calc_Premium!$B${d0}:$B${d0 + NPOL - 1},{line_ref})"


# ======================================================================================
# Calc_LIC – long table: line x accident quarter (AQ) x valuation quarter (VQ)
# ======================================================================================
L = wb.create_sheet("Calc_LIC")
L["A1"] = "Liability for incurred claims per line x accident quarter x valuation quarter (ALL)"
L["A1"].font = F_TITLE
L["A2"] = ("IBNR = ELR x revenue of the accident quarter x % unreported at its age "
           "(Bornhuetter-Ferguson). Discounting: locked settlement date = end of accident "
           "quarter + T, remaining term shrinks 0.25 per quarter, so the unwind is the whole "
           "time effect. New claims are treated as incurred at quarter-end (no unwind in "
           "their first quarter). The table covers accident quarters of the reporting year; "
           "column AF (accident year) drives the past-service split once earlier accident "
           "years are loaded.")
L["A2"].font = F_NOTE
lic_cols = [
    "line", "accident qtr (AQ)", "valuation qtr (VQ)", "age (VQ-AQ)", "valuation date",
    "cumulative paid", "case reserve", "revenue of AQ", "ELR", "% unreported",
    "IBNR", "undiscounted unpaid", "discount?", "remaining term t (years)",
    "discount factor", "PV of future cash flows", "opening term (years)",
    "cumulative paid at prior VQ", "paid in quarter", "opening PV", "IFIE: unwind",
    "incurred claims (PV change excl. unwind, incl. paid)", "current / past service",
    "claims – current service", "claims – past service", "RA %", "RA closing",
    "RA opening", "RA – current service", "RA – past service",
    "check: open + incurred + unwind - paid - close", "accident year",
]
head(L, 4, lic_cols)
LC_ = {nm: col(i + 1) for i, nm in enumerate(lic_cols)}
lr = 5
for ln in LINES:
    for aq in QUARTERS:
        for vq in QUARTERS:
            if vq < aq:
                continue
            r = lr
            rng = lambda k: f"${LC_[k]}$5:${LC_[k]}$40"  # noqa: E731
            prev = (f"{rng('line')},$A{r},{rng('accident qtr (AQ)')},$B{r},"
                    f"{rng('valuation qtr (VQ)')},$C{r}-1")
            vals = {
                "line": ln,
                "accident qtr (AQ)": aq,
                "valuation qtr (VQ)": vq,
                "age (VQ-AQ)": f"=C{r}-B{r}",
                "valuation date": f"=INDEX(Parameters!$D$20:$D$23,C{r})",
                "cumulative paid": f"=SUMIFS({CVR['I']},{CVR['E']},A{r},{CVR['F']},B{r},{CVR['G']},C{r})",
                "case reserve": f"=SUMIFS({CVR['J']},{CVR['E']},A{r},{CVR['F']},B{r},{CVR['G']},C{r})",
                "revenue of AQ": None,  # filled after Results is laid out
                "ELR": "=" + lp("D", f"A{r}"),
                "% unreported": f"=INDEX(Parameters!$E$32:$H$34,MATCH(A{r},{LN_NAMES},0),D{r}+1)",
                "IBNR": f"=I{r}*H{r}*J{r}",
                "undiscounted unpaid": f"=G{r}+K{r}",
                "discount?": "=" + lp("I", f"A{r}"),
                "remaining term t (years)": f'=IF(M{r}="Yes",MAX(0,B{r}/4+{lp("J", f"A{r}")}-C{r}/4),0)',
                "discount factor": f"=(1+RateALL)^(-N{r})",
                "PV of future cash flows": f"=L{r}*O{r}",
                "opening term (years)": f'=IF(D{r}=0,0,IF(M{r}="Yes",MAX(0,B{r}/4+{lp("J", f"A{r}")}-(C{r}-1)/4),0))',
                "cumulative paid at prior VQ": f"=SUMIFS({rng('cumulative paid')},{prev})",
                "paid in quarter": f"=F{r}-R{r}",
                "opening PV": f"=SUMIFS({rng('PV of future cash flows')},{prev})",
                "IFIE: unwind": f"=T{r}*((1+RateALL)^(Q{r}-N{r})-1)",
                "incurred claims (PV change excl. unwind, incl. paid)": f"=P{r}+S{r}-T{r}-U{r}",
                "current / past service": (f'=IF(PastServiceBasis="accident_year",'
                                           f'IF(AF{r}<RepYear,"past","current"),IF(D{r}=0,"current","past"))'),
                "claims – current service": f'=IF(W{r}="current",V{r},0)',
                "claims – past service": f'=IF(W{r}="past",V{r},0)',
                "RA %": "=" + lp("L", f"A{r}"),
                "RA closing": f"=Z{r}*P{r}",
                "RA opening": f"=SUMIFS({rng('RA closing')},{prev})",
                "RA – current service": f'=IF(W{r}="current",AA{r}-AB{r},0)',
                "RA – past service": f'=IF(W{r}="past",AA{r}-AB{r},0)',
                "check: open + incurred + unwind - paid - close": f"=ROUND(T{r}+V{r}+U{r}-S{r}-P{r},6)",
                "accident year": "=RepYear",
            }
            for k, v in vals.items():
                c = L[f"{LC_[k]}{r}"]
                c.value = v
                if k in ("ELR", "% unreported", "RA %"):
                    c.number_format = PCT
                elif k in ("remaining term t (years)", "opening term (years)"):
                    c.number_format = "0.00"
                elif k == "discount factor":
                    c.number_format = "0.000000"
                elif k == "valuation date":
                    c.number_format = DATE
                elif k not in ("line", "accident qtr (AQ)", "valuation qtr (VQ)", "age (VQ-AQ)",
                               "discount?", "current / past service", "accident year"):
                    c.number_format = NUM
            lr += 1
LIC_END = lr - 1
for k in lic_cols:
    L.column_dimensions[LC_[k]].width = 13
L.column_dimensions["A"].width = 18
L.freeze_panes = "E5"


def lic_sum(colname, q, line_ref):
    c = LC_[colname]
    return (f"SUMIFS(Calc_LIC!${c}$5:${c}${LIC_END},Calc_LIC!$A$5:$A${LIC_END},{line_ref},"
            f"Calc_LIC!$C$5:$C${LIC_END},{q})")


# ======================================================================================
# Results – one row per line x measure, quarters as columns (journals read from here)
# ======================================================================================
R = wb.create_sheet("Results")
R["A1"] = "Measurement results per line of business and quarter (ALL)"
R["A1"].font = F_TITLE
R["A2"] = ("Positive = normal direction of the movement (e.g. revenue earned, claims "
           "incurred, liability balance). Flows: FY = sum of quarters; balances: FY = 31.12. "
           "Rounded to 2 decimals ONCE here; closing balances are rounded and the "
           "current-service movement takes the rounding residual, so journals, roll-forward "
           "and balance sheet agree to the cent.")
R["A2"].font = F_NOTE
head(R, 4, ["key", "line", "measure", "description", "type", "Q1", "Q2", "Q3", "Q4", "FY"])


def rnd(x):
    return f"ROUND({x},2)"


# Builders get (q, line_ref, row) where row(code) is the Results row of another measure of
# the same line, so derived measures (closing balances, residuals) can refer to them.
def prev(row, code, q):
    """Previous quarter's value of a balance measure (0 before Q1)."""
    return "0" if q == 1 else f"{col(4 + q)}{row(code)}"


def cur(row, code, q):
    return f"{col(5 + q)}{row(code)}"


measures = [
    # code, description, type, builder(q, line_ref, row) -> formula text without "="
    ("REV", "Insurance revenue", "flow", lambda q, l, w: rnd(cp_sum_line("REV", q, l))),
    ("PREM_RECEIVED", "Premiums received", "flow", lambda q, l, w: rnd(cp_sum_line("RECV", q, l))),
    ("PREM_REFUNDED", "Premiums refunded", "flow", lambda q, l, w: rnd(cp_sum_line("REFD", q, l))),
    ("IACF_PAID", "Insurance acquisition cash flows (IACF) paid", "flow",
     lambda q, l, w: rnd(cp_sum_line("IACFP", q, l))),
    ("IACF_EXP", "IACF expensed when paid (17.59(a))", "flow",
     lambda q, l, w: f'IF({lp("C", l)}="expense",{cur(w, "IACF_PAID", q)},0)'),
    ("IACF_AMORT", "IACF amortisation (deferred)", "flow", lambda q, l, w: rnd(cp_sum_line("IACFA", q, l))),
    ("LRC_CLOSE", "LRC excl. loss component – closing (= opening + movements)", "balance",
     lambda q, l, w: (f"{prev(w, 'LRC_CLOSE', q)}+{cur(w, 'PREM_RECEIVED', q)}-{cur(w, 'PREM_REFUNDED', q)}"
                      f"-{cur(w, 'IACF_PAID', q)}+{cur(w, 'IACF_AMORT', q)}+{cur(w, 'IACF_EXP', q)}"
                      f"-{cur(w, 'REV', q)}")),
    ("LRC_POLICY", "LRC excl. LC – sum of policy-level LRC (check)", "balance",
     lambda q, l, w: rnd(cp_sum_line("LRC", q, l))),
    ("UPR", "Unearned expected premium – closing", "balance", lambda q, l, w: rnd(cp_sum_line("UPR", q, l))),
    ("UNAMORT_IACF", "Unamortised IACF – closing", "balance",
     lambda q, l, w: rnd(cp_sum_line("UNIACF", q, l))),
    ("FUT_PREM", "Expected premium not yet received – closing", "balance",
     lambda q, l, w: rnd(cp_sum_line("FUTPREM", q, l))),
    ("CLM_PAID", "Claims paid", "flow", lambda q, l, w: rnd(lic_sum("paid in quarter", q, l))),
    ("IFIE_UNWIND", "Insurance finance expense – unwind of discount", "flow",
     lambda q, l, w: rnd(lic_sum("IFIE: unwind", q, l))),
    ("CLM_PAST_PV", "Changes relating to past service – PV", "flow",
     lambda q, l, w: rnd(lic_sum("claims – past service", q, l))),
    ("LIC_PV_CLOSE", "LIC – PV of future cash flows – closing", "balance",
     lambda q, l, w: rnd(lic_sum("PV of future cash flows", q, l))),
    ("CLM_CUR_PV", "Incurred claims – current service (PV, incl. paid; takes rounding residual)", "flow",
     lambda q, l, w: (f"{cur(w, 'LIC_PV_CLOSE', q)}-{prev(w, 'LIC_PV_CLOSE', q)}+{cur(w, 'CLM_PAID', q)}"
                      f"-{cur(w, 'IFIE_UNWIND', q)}-{cur(w, 'CLM_PAST_PV', q)}")),
    ("RA_PAST", "Changes relating to past service – RA", "flow",
     lambda q, l, w: rnd(lic_sum("RA – past service", q, l))),
    ("LIC_RA_CLOSE", "LIC – risk adjustment – closing", "balance",
     lambda q, l, w: rnd(lic_sum("RA closing", q, l))),
    ("RA_CUR", "Risk adjustment – current service (takes rounding residual)", "flow",
     lambda q, l, w: f"{cur(w, 'LIC_RA_CLOSE', q)}-{prev(w, 'LIC_RA_CLOSE', q)}-{cur(w, 'RA_PAST', q)}"),
    ("LC_CLOSE", "Loss component – closing", "balance", None),  # filled from Onerous below
    ("LC_LOSS", "Loss component – losses on onerous groups", "flow",
     lambda q, l, w: f"MAX(0,{cur(w, 'LC_CLOSE', q)}-{prev(w, 'LC_CLOSE', q)})"),
    ("LC_REV", "Loss component – reversal of losses", "flow",
     lambda q, l, w: f"MAX(0,{prev(w, 'LC_CLOSE', q)}-{cur(w, 'LC_CLOSE', q)})"),
    ("EXP_ATTR", "Other directly attributable expenses (incurred = paid)", "flow",
     lambda q, l, w: rnd(f'SUMIFS({XR["D"]},{XR["B"]},{l},{XR["C"]},"attributable",{XR["E"]},{q})')),
]
entity_measures = [
    ("EXP_NONATTR", "Non-attributable expenses (outside ISR, entity level)", "flow",
     lambda q, l, w: rnd(f'SUMIFS({XR["D"]},{XR["C"]},"non_attributable",{XR["E"]},{q})')),
]
RES = {}  # (line, measure) -> row
rr = 5
plan = []
for ln, mlist in [(x, measures) for x in LINES] + [("unallocated", entity_measures)]:
    for m in mlist:
        RES[(ln, m[0])] = rr
        plan.append((ln, rr, m))
        rr += 1
    rr += 1  # blank row between lines
for ln, rr, (code, desc, kind, fb) in plan:
    R[f"A{rr}"] = f"{ln}|{code}"
    R[f"B{rr}"] = ln
    R[f"C{rr}"] = code
    R[f"D{rr}"] = desc
    R[f"E{rr}"] = kind
    w = (lambda ln_: (lambda code_: RES[(ln_, code_)]))(ln)
    for q in QUARTERS:
        if fb is not None:
            R[f"{col(5 + q)}{rr}"] = "=" + fb(q, f"$B{rr}", w)
        R[f"{col(5 + q)}{rr}"].number_format = NUM2
    R[f"J{rr}"] = f"=SUM(F{rr}:I{rr})" if kind == "flow" else f"=I{rr}"
    R[f"J{rr}"].number_format = NUM2
widths(R, {"A": 30, "B": 18, "C": 16, "D": 62, "E": 8, "F": 15, "G": 15, "H": 15, "I": 15,
           "J": 15})
R.freeze_panes = "F5"

# now fill 'revenue of AQ' on Calc_LIC (reads the REV row of the line on Results)
for r in range(5, LIC_END + 1):
    ln = L[f"A{r}"].value
    rv = RES[(ln, "REV")]
    L[f"H{r}"] = f"=INDEX(Results!$F${rv}:$I${rv},1,B{r})"
    L[f"H{r}"].number_format = NUM

# ======================================================================================
# Onerous – test and loss component per line x quarter
# ======================================================================================
O = wb.create_sheet("Onerous")
O["A1"] = "Onerous-contract test and loss component (17.18, 17.57-17.58)"
O["A1"].font = F_TITLE
O["A2"] = ("Indicator (facts and circumstances, 17.57): expected combined ratio = ELR x (1 + RA%) "
           "+ forward expense ratio (+ commission rate if IACF is deferred) > threshold. If it "
           "fires: loss component = max(0, fulfilment cash flows for remaining coverage - LRC "
           "carrying amount on the balance sheet). FCF = PV of future claims incl. RA + future "
           "attributable expenses - expected premiums not yet received. Recomputed every "
           "quarter-end; the change goes to insurance service expense, never revenue.")
O["A2"].font = F_NOTE
O["A2"].alignment = Alignment(wrap_text=True)
O.row_dimensions[2].height = 60
on_cols = ["line", "quarter", "UPR (unearned expected premium)", "unamortised IACF",
           "expected premium not yet received", "LRC carrying amount (balance sheet)",
           "ELR", "RA %", "forward expense ratio", "commission rate", "IACF treatment",
           "expected combined ratio", "onerous?", "discount factor for future claims",
           "PV of future claims incl. RA", "future attributable expenses",
           "FCF for remaining coverage (outflows - future premiums)", "loss component – closing",
           "check: (UPR - unamortised IACF) - (LRC + premium not yet received) = 0"]
head(O, 4, on_cols)
ON = {}
orow = 5
for ln in LINES:
    for q in QUARTERS:
        r = orow
        ON[(ln, q)] = r
        lref = f"$A{r}"

        def resq(code):
            rv = RES[(ln, code)]
            return f"=INDEX(Results!$F${rv}:$I${rv},1,B{r})"

        f_comm = (f"SUMIFS(Calc_Premium!$L${A0}:$L${A0 + NPOL - 1},Calc_Premium!$B${A0}:$B${A0 + NPOL - 1},{lref})"
                  f"/SUMIFS(Calc_Premium!$K${A0}:$K${A0 + NPOL - 1},Calc_Premium!$B${A0}:$B${A0 + NPOL - 1},{lref})")
        row_vals = [
            ln, q,
            resq("UPR"),                                   # C
            resq("UNAMORT_IACF"),                          # D
            resq("FUT_PREM"),                              # E
            resq("LRC_CLOSE"),                             # F
            "=" + lp("D", lref),                           # G ELR
            "=" + lp("L", lref),                           # H RA%
            "=ExpRatio",                                   # I
            "=" + f_comm,                                  # J
            "=" + lp("C", lref),                           # K
            f'=G{r}*(1+H{r})+I{r}+IF(K{r}="defer",J{r},0)',  # L expected CR
            f"=L{r}>OnerousThreshold",                     # M
            f'=IF({lp("I", lref)}="Yes",(1+RateALL)^(-{lp("J", lref)}),1)',  # N
            f"=C{r}*G{r}*(1+H{r})*N{r}",                   # O
            f"=C{r}*I{r}",                                 # P
            f"=O{r}+P{r}-E{r}",                            # Q FCF
            f"=IF(M{r},MAX(0,Q{r}-F{r}),0)",               # R LC
            f"=ROUND((C{r}-D{r})-(F{r}+E{r}),2)",          # S check
        ]
        for j, v in enumerate(row_vals):
            c = O.cell(row=r, column=1 + j, value=v)
            if j in (6, 7, 8, 9, 11):
                c.number_format = PCT
            elif j == 13:
                c.number_format = "0.000000"
            elif j >= 2 and j not in (10, 12):
                c.number_format = NUM
        orow += 1
ON_END = orow - 1
widths(O, {col(i + 1): 15 for i in range(len(on_cols))})
O.column_dimensions["A"].width = 18
O.row_dimensions[4].height = 75
for ln in LINES:
    for q in QUARTERS:
        R[f"{col(5 + q)}{RES[(ln, 'LC_CLOSE')]}"] = f"=ROUND(Onerous!R{ON[(ln, q)]},2)"

# ======================================================================================
# CoA and Mapping
# ======================================================================================
coa = [
    # account, name, type, statement, report line (the reports select on this, never on
    # account numbers, so a client with other account numbers only changes CoA + Mapping)
    (1000, "Bank / cash settlement", "Asset", "BS", "Cash and cash equivalents"),
    (2110, "ICL – LRC excl. loss component", "Liability", "BS", "Insurance contract balances"),
    (2120, "ICL – Loss component", "Liability", "BS", "Insurance contract balances"),
    (2130, "ICL – LIC PV of future cash flows", "Liability", "BS", "Insurance contract balances"),
    (2140, "ICL – LIC risk adjustment", "Liability", "BS", "Insurance contract balances"),
    (3000, "Share capital", "Equity", "BS", "Share capital"),
    (3100, "Retained earnings", "Equity", "BS", "Retained earnings"),
    (3200, "Insurance finance reserve (OCI)", "Equity", "BS", "OCI reserve"),
    (4000, "Insurance revenue", "Income", "PL", "Insurance revenue"),
    (5100, "ISE – incurred claims, current service (PV)", "Expense", "PL", "ISE: incurred claims – current service"),
    (5110, "ISE – risk adjustment, current service", "Expense", "PL", "ISE: incurred claims – current service"),
    (5120, "ISE – other directly attributable expenses", "Expense", "PL", "ISE: other attributable expenses"),
    (5130, "ISE – changes relating to past service (PV and RA)", "Expense", "PL", "ISE: past service"),
    (5140, "ISE – IACF amortisation", "Expense", "PL", "ISE: acquisition cash flows"),
    (5145, "ISE – IACF expensed as incurred", "Expense", "PL", "ISE: acquisition cash flows"),
    (5150, "ISE – losses on onerous groups", "Expense", "PL", "ISE: onerous losses and reversals"),
    (5155, "ISE – reversal of onerous losses", "Expense", "PL", "ISE: onerous losses and reversals"),
    (6000, "IFIE – unwind of discount (P&L)", "Expense", "PL", "Insurance finance expenses"),
    (6010, "IFIE – effect of changes in interest rates (P&L)", "Expense", "PL", "Insurance finance expenses"),
    (6500, "Investment income", "Income", "PL", "Investment income"),
    (7000, "Other operating expenses (non-attributable)", "Expense", "PL", "Other operating expenses"),
]
K = wb.create_sheet("CoA")
K["A1"] = "Chart of accounts (generic and fictional)"
K["A1"].font = F_TITLE
K["A2"] = ("P&L and balance sheet select on 'report line', not on account numbers: a client "
           "with its own numbering only changes this sheet and Mapping.")
K["A2"].font = F_NOTE
head(K, 3, ["account", "name", "type", "statement", "report line"])
for i, row in enumerate(coa):
    for j, v in enumerate(row):
        c = K.cell(row=4 + i, column=1 + j)
        if j == 0:
            inp(c, v)
        else:
            c.value = v
COA_END = 3 + len(coa)
widths(K, {"A": 10, "B": 50, "C": 11, "D": 10, "E": 42})
COA_A = f"CoA!$A$4:$A${COA_END}"


def coacol(c, acct_ref):
    return f"INDEX(CoA!${c}$4:${c}${COA_END},MATCH({acct_ref},{COA_A},0))"


mapping = [
    # posting key, account, measurement component
    ("CASH_SETTLEMENT", 1000, "n/a"),
    ("ICL_LRC", 2110, "LRC_EXCL_LC"),
    ("ICL_LC", 2120, "LC"),
    ("ICL_LIC_PV", 2130, "LIC_PV"),
    ("ICL_LIC_RA", 2140, "LIC_RA"),
    ("EQ_SHARE_CAPITAL", 3000, "n/a"),
    ("EQ_RETAINED", 3100, "n/a"),
    ("EQ_OCI_RESERVE", 3200, "n/a"),
    ("IR_REVENUE", 4000, "n/a"),
    ("ISE_CLAIMS_CY", 5100, "n/a"),
    ("ISE_RA_CY", 5110, "n/a"),
    ("ISE_OTHER_ATTR", 5120, "n/a"),
    ("ISE_PAST_SERVICE", 5130, "n/a"),
    ("ISE_IACF_AMORT", 5140, "n/a"),
    ("ISE_IACF_EXP", 5145, "n/a"),
    ("ISE_ONEROUS_LOSS", 5150, "n/a"),
    ("ISE_ONEROUS_REV", 5155, "n/a"),
    ("IFIE_UNWIND_PL", 6000, "n/a"),
    ("IFIE_RATES_PL", 6010, "n/a"),
    ("INV_INCOME", 6500, "n/a"),
    ("OPEX_NONATTR", 7000, "n/a"),
]
M = wb.create_sheet("Mapping")
M["A1"] = "Posting key -> GL account mapping (one CSV per client later; change accounts here, not in formulas)"
M["A1"].font = F_TITLE
M["A2"] = ("CASH_SETTLEMENT can be re-mapped to a clearing account if the client's own cash "
           "postings settle against the engine's entries.")
M["A2"].font = F_NOTE
head(M, 3, ["posting_key", "gl_account", "account name", "measurement_component",
            "BS / PL (from CoA)", "report line (from CoA)"])
for i, (pk, acct, comp) in enumerate(mapping):
    r = 4 + i
    M.cell(row=r, column=1, value=pk)
    inp(M.cell(row=r, column=2), acct)
    M.cell(row=r, column=3, value="=" + coacol("B", f"B{r}"))
    M.cell(row=r, column=4, value=comp)
    M.cell(row=r, column=5, value="=" + coacol("D", f"B{r}"))
    M.cell(row=r, column=6, value="=" + coacol("E", f"B{r}"))
MAP_END = 3 + len(mapping)
widths(M, {"A": 20, "B": 12, "C": 50, "D": 22, "E": 10, "F": 40})
MAPK = f"Mapping!$A$4:$A${MAP_END}"


def mapcol(c, key_ref):
    return f"INDEX(Mapping!${c}$4:${c}${MAP_END},MATCH({key_ref},{MAPK},0))"


# ======================================================================================
# Journals – movement-based, one Dr and one Cr line per movement x line x quarter
# ======================================================================================
movements = [
    # code, name, Dr key, Cr key, Results measure, lines
    ("M01", "Premiums received", "CASH_SETTLEMENT", "ICL_LRC", "PREM_RECEIVED", LINES),
    ("M02", "Premiums refunded", "ICL_LRC", "CASH_SETTLEMENT", "PREM_REFUNDED", LINES),
    ("M03", "IACF paid", "ICL_LRC", "CASH_SETTLEMENT", "IACF_PAID", LINES),
    ("M03E", "IACF expensed when paid (17.59(a))", "ISE_IACF_EXP", "ICL_LRC", "IACF_EXP", LINES),
    ("M04", "IACF amortisation", "ISE_IACF_AMORT", "ICL_LRC", "IACF_AMORT", LINES),
    ("M05", "Insurance revenue", "ICL_LRC", "IR_REVENUE", "REV", LINES),
    ("M06", "Loss component – losses", "ISE_ONEROUS_LOSS", "ICL_LC", "LC_LOSS", LINES),
    ("M07", "Loss component – reversal", "ICL_LC", "ISE_ONEROUS_REV", "LC_REV", LINES),
    ("M08", "Incurred claims – current service (PV)", "ISE_CLAIMS_CY", "ICL_LIC_PV", "CLM_CUR_PV", LINES),
    ("M09", "Risk adjustment – current service", "ISE_RA_CY", "ICL_LIC_RA", "RA_CUR", LINES),
    ("M10", "Past service – LIC PV", "ISE_PAST_SERVICE", "ICL_LIC_PV", "CLM_PAST_PV", LINES),
    ("M11", "Past service – RA", "ISE_PAST_SERVICE", "ICL_LIC_RA", "RA_PAST", LINES),
    ("M12", "Claims paid", "ICL_LIC_PV", "CASH_SETTLEMENT", "CLM_PAID", LINES),
    ("M13", "IFIE – unwind of discount", "IFIE_UNWIND_PL", "ICL_LIC_PV", "IFIE_UNWIND", LINES),
    ("M15A", "Other attributable expenses incurred", "ISE_OTHER_ATTR", "ICL_LIC_PV", "EXP_ATTR", LINES),
    ("M15B", "Other attributable expenses paid", "ICL_LIC_PV", "CASH_SETTLEMENT", "EXP_ATTR", LINES),
    ("M16", "Non-attributable expenses paid", "OPEX_NONATTR", "CASH_SETTLEMENT", "EXP_NONATTR", ["unallocated"]),
]
LCODE["unallocated"] = "ENT"
J = wb.create_sheet("Journals")
J["A1"] = "Journal entries FY2027 (functional currency ALL)"
J["A1"].font = F_TITLE
J["A2"] = ("Signed amount > 0: debit the Dr key, credit the Cr key; < 0: sides swap. "
           "Zero lines are kept so the grid is stable (filter on 'non-zero' = 1 for the export). "
           "journal_id = JE-period-movement-line-cohort (deterministic).")
J["A2"].font = F_NOTE
jcols = ["run_id", "journal_id", "line_no", "period", "quarter no.", "posting_date", "entity",
         "movement", "movement name", "posting_key", "gl_account", "account name", "report line",
         "line_of_business", "cohort", "group", "issued / held", "measurement_component",
         "BS / PL", "functional currency", "transaction currency", "fx rate",
         "amount transaction currency", "source (Results cell)", "signed amount", "debit",
         "credit", "journal balance", "mapping found", "account in CoA", "non-zero"]
head(J, 4, jcols)
JC = {nm: col(i + 1) for i, nm in enumerate(jcols)}
n_lines = 2 + sum(2 * 4 * len(m[5]) for m in movements)
J_END = 4 + n_lines


def jline(r, jid, line_no, q, mcode, mname, key, lob, cohort, group, src_text, amount_formula,
          dr_side, posting_date_formula):
    def put(nm, v, fmt=None):
        c = J[f"{JC[nm]}{r}"]
        c.value = v
        if fmt:
            c.number_format = fmt

    g = lambda nm: f"{JC[nm]}{r}"  # noqa: E731
    put("run_id", "=RunID")
    put("journal_id", jid)
    put("line_no", line_no)
    put("period", QCODES[q - 1])
    put("quarter no.", q)
    put("posting_date", posting_date_formula, DATE)
    put("entity", "=Entity")
    put("movement", mcode)
    put("movement name", mname)
    put("posting_key", key)
    put("gl_account", "=" + mapcol("B", g("posting_key")))
    put("account name", "=" + coacol("B", g("gl_account")))
    put("report line", "=" + coacol("E", g("gl_account")))
    put("line_of_business", lob)
    put("cohort", cohort)
    put("group", group)
    put("issued / held", "ISSUED" if lob != "n/a" else "n/a")
    put("measurement_component", "=" + mapcol("D", g("posting_key")))
    put("BS / PL", "=" + coacol("D", g("gl_account")))
    put("functional currency", "=FuncCcy")
    put("transaction currency", "=FuncCcy")
    put("fx rate", 1, "0.0000")
    put("source (Results cell)", src_text)
    put("signed amount", amount_formula, NUM2)
    put("amount transaction currency", f"={g('signed amount')}*{g('fx rate')}", NUM2)
    amt = g("signed amount")
    put("debit", f"=MAX({amt},0)" if dr_side else f"=MAX(-{amt},0)", NUM2)
    put("credit", f"=MAX(-{amt},0)" if dr_side else f"=MAX({amt},0)", NUM2)
    jb, jd, jcr = (f"${JC[n]}$5:${JC[n]}${J_END}" for n in ("journal_id", "debit", "credit"))
    put("journal balance", f"=ROUND(SUMIFS({jd},{jb},{g('journal_id')})-SUMIFS({jcr},{jb},{g('journal_id')}),2)", NUM2)
    put("mapping found", f"=COUNTIF({MAPK},{g('posting_key')})")
    put("account in CoA", f"=COUNTIF({COA_A},{g('gl_account')})")
    put("non-zero", f"=IF(OR({g('debit')}<>0,{g('credit')}<>0),1,0)")


jr = 5
jid = "JE-2027Q1-M00-ENTITY"
for line_no, key, dr in ((1, "CASH_SETTLEMENT", True), (2, "EQ_SHARE_CAPITAL", False)):
    jline(jr, jid, line_no, 1, "M00", "Share capital paid in", key, "n/a", "n/a", "n/a",
          "Parameters!B8", "=ROUND(Capital,2)", dr, f"={QS[1]}")
    jr += 1
for q in QUARTERS:
    for mcode, mname, drk, crk, meas, mlines in movements:
        for ln in mlines:
            rres = RES[(ln, meas)]
            qc = col(5 + q)
            cohort = 2027 if ln != "unallocated" else "n/a"
            jid = f"JE-{QCODES[q - 1]}-{mcode}-{LCODE[ln]}" + ("-C2027" if ln != "unallocated" else "")
            amt = f"=ROUND(Results!{qc}{rres},2)"
            src = f"Results!{qc}{rres}"
            grp = f"{LCODE[ln]}-2027 (single group)" if ln != "unallocated" else "n/a"
            jline(jr, jid, 1, q, mcode, mname, drk, ln, cohort, grp, src, amt, True, f"={QE[q]}")
            jline(jr + 1, jid, 2, q, mcode, mname, crk, ln, cohort, grp, src, amt, False, f"={QE[q]}")
            jr += 2
assert jr - 1 == J_END
J.auto_filter.ref = f"A4:{JC['non-zero']}{J_END}"
J.freeze_panes = "C5"
for nm in jcols:
    J.column_dimensions[JC[nm]].width = 13
for nm, w in (("journal_id", 30), ("movement name", 34), ("account name", 40), ("report line", 34),
              ("posting_key", 18), ("line_of_business", 17), ("group", 22), ("signed amount", 15),
              ("debit", 15), ("credit", 15)):
    J.column_dimensions[JC[nm]].width = w
JR = {nm: f"Journals!${JC[nm]}$5:${JC[nm]}${J_END}" for nm in jcols}


def glsum(*crit, side="net"):
    """Formula part: SUMIFS over Journals. crit = pairs (column name, criterion).
    side='net' -> debit - credit; 'cr_net' -> credit - debit."""
    c = "".join(f",{JR[k]},{v}" for k, v in crit)
    dr, cr = f"SUMIFS({JR['debit']}{c})", f"SUMIFS({JR['credit']}{c})"
    return f"({dr}-{cr})" if side == "net" else f"({cr}-{dr})"


# ======================================================================================
# Trial balance
# ======================================================================================
TB = wb.create_sheet("TrialBalance")
TB["A1"] = "Trial balance FY2027 (debit +, credit -)"
TB["A1"].font = F_TITLE
hdr = ["account", "name", "type", "opening 01.01."]
for q in QUARTERS:
    hdr += [f"Q{q} movement", f"Q{q} closing"]
head(TB, 3, hdr)
for i, row in enumerate(coa):
    r = 4 + i
    TB[f"A{r}"] = f"=CoA!A{4 + i}"
    TB[f"B{r}"] = f"=CoA!B{4 + i}"
    TB[f"C{r}"] = f"=CoA!C{4 + i}"
    TB[f"D{r}"] = 0
    prev_close = f"D{r}"
    for q in QUARTERS:
        mc, cc = col(3 + 2 * q), col(4 + 2 * q)
        TB[f"{mc}{r}"] = "=" + glsum(("gl_account", f"$A{r}"), ("quarter no.", q))
        TB[f"{cc}{r}"] = f"={prev_close}+{mc}{r}"
        prev_close = f"{cc}{r}"
    for c in range(4, 13):
        TB.cell(row=r, column=c).number_format = NUM2
TB_END = 3 + len(coa)
tr = TB_END + 1
TB[f"A{tr}"] = "Total (must be 0)"
TB[f"A{tr}"].font = F_H
for c in range(4, 13):
    L_ = col(c)
    TB[f"{L_}{tr}"] = f"=ROUND(SUM({L_}4:{L_}{TB_END}),2)"
    TB[f"{L_}{tr}"].number_format = NUM2
    TB[f"{L_}{tr}"].font = F_H
    TB[f"{L_}{tr}"].fill = FILL_TOTAL
TB_TOTAL = tr
widths(TB, {"A": 9, "B": 50, "C": 10, **{col(c): 15 for c in range(4, 13)}})
TB.freeze_panes = "D4"

# ======================================================================================
# P&L – selects on CoA report lines
# ======================================================================================
PL = wb.create_sheet("PnL")
PL["A1"] = "Statement of profit or loss FY2027 – IFRS 17 presentation (ALL; income +, expense -)"
PL["A1"].font = F_TITLE
PL["A2"] = ("Built from the journals (GL) by CoA report line, not from the measurement sheets; "
            "Checks ties both.")
PL["A2"].font = F_NOTE
BY_LINE = LINES + ["unallocated"]
head(PL, 4, ["Line item", "CoA report line", "Q1", "Q2", "Q3", "Q4", "FY", "",
             "motor_tpl FY", "motor_own_damage FY", "property FY", "unallocated FY", "Total FY"])
pl_lines = [
    # label, report line (or subtotal marker), bold
    ("Insurance revenue", "Insurance revenue", True),
    ("  Incurred claims – current service (incl. risk adjustment)", "ISE: incurred claims – current service", False),
    ("  Other directly attributable expenses", "ISE: other attributable expenses", False),
    ("  Changes relating to past service (incurred claims)", "ISE: past service", False),
    ("  Insurance acquisition cash flows (amortised / expensed)", "ISE: acquisition cash flows", False),
    ("  Losses and reversals of losses on onerous contracts", "ISE: onerous losses and reversals", False),
    ("Insurance service expenses", "SUM_ISE", True),
    ("INSURANCE SERVICE RESULT", "ISR", True),
    ("Net expense from reinsurance contracts held", "ZERO", False),
    ("Insurance service result after reinsurance", "ISR_RI", True),
    ("Investment income", "Investment income", False),
    ("Insurance finance expenses", "Insurance finance expenses", False),
    ("Net insurance financial result", "NFR", True),
    ("Other operating expenses (non-attributable)", "Other operating expenses", False),
    ("PROFIT BEFORE TAX", "PBT", True),
]
PLROW = {}
r = 5
for label, rl, bold in pl_lines:
    PLROW[label] = r
    PL[f"A{r}"] = label
    if bold:
        PL[f"A{r}"].font = F_H
    is_line = rl not in ("SUM_ISE", "ISR", "ZERO", "ISR_RI", "NFR", "PBT")
    if is_line:
        PL[f"B{r}"] = rl
    targets = [(c, q, None) for c, q in zip("CDEFG", [1, 2, 3, 4, None])]
    targets += [(c, None, ln) for c, ln in zip("IJKL", BY_LINE)]
    for c, q, ln in targets:
        if is_line:
            crit = [("report line", f"$B{r}")]
            if q is not None:
                crit.append(("quarter no.", q))
            if ln is not None:
                crit.append(("line_of_business", f'"{ln}"'))
            PL[f"{c}{r}"] = "=-" + glsum(*crit)
        elif rl == "SUM_ISE":
            PL[f"{c}{r}"] = f"=SUM({c}{PLROW[pl_lines[1][0]]}:{c}{PLROW[pl_lines[5][0]]})"
        elif rl == "ISR":
            PL[f"{c}{r}"] = f"={c}{PLROW['Insurance revenue']}+{c}{PLROW['Insurance service expenses']}"
        elif rl == "ZERO":
            PL[f"{c}{r}"] = 0
        elif rl == "ISR_RI":
            PL[f"{c}{r}"] = f"={c}{PLROW['INSURANCE SERVICE RESULT']}+{c}{PLROW['Net expense from reinsurance contracts held']}"
        elif rl == "NFR":
            PL[f"{c}{r}"] = f"={c}{PLROW['Investment income']}+{c}{PLROW['Insurance finance expenses']}"
        elif rl == "PBT":
            PL[f"{c}{r}"] = (f"={c}{PLROW['Insurance service result after reinsurance']}"
                             f"+{c}{PLROW['Net insurance financial result']}"
                             f"+{c}{PLROW['Other operating expenses (non-attributable)']}")
        PL[f"{c}{r}"].number_format = NUM
        if bold:
            PL[f"{c}{r}"].font = F_H
            PL[f"{c}{r}"].border = B_TOP
    PL[f"M{r}"] = f"=SUM(I{r}:L{r})"
    PL[f"M{r}"].number_format = NUM
    if bold:
        PL[f"M{r}"].font = F_H
    r += 1
r += 1
PL[f"A{r}"] = "Key ratios (on insurance revenue)"
PL[f"A{r}"].font = F_H
ratio_rows = [
    ("Claims ratio (incurred claims incl. RA + past service)",
     lambda c: f"=-({c}{PLROW[pl_lines[1][0]]}+{c}{PLROW[pl_lines[3][0]]})/{c}{PLROW['Insurance revenue']}"),
    ("Expense ratio (attributable expenses + IACF)",
     lambda c: f"=-({c}{PLROW[pl_lines[2][0]]}+{c}{PLROW[pl_lines[4][0]]})/{c}{PLROW['Insurance revenue']}"),
    ("Combined ratio (insurance service expenses / revenue)",
     lambda c: f"=-{c}{PLROW['Insurance service expenses']}/{c}{PLROW['Insurance revenue']}"),
]
for label, fn in ratio_rows:
    r += 1
    PL[f"A{r}"] = label
    for c in "CDEFGIJKM":
        PL[f"{c}{r}"] = fn(c)
        PL[f"{c}{r}"].number_format = "0.0%"
r += 2
PL[f"A{r}"] = ("OCI: nil (OCI option off). Reinsurance: none in v1. Tax: not modelled. "
               "Non-attributable expenses are not allocated to portfolios (B66(d)); an "
               "allocation key belongs in the controlling pack.")
PL[f"A{r}"].font = F_NOTE
widths(PL, {"A": 62, "B": 40, "C": 14, "D": 14, "E": 14, "F": 14, "G": 15, "H": 3, "I": 15,
            "J": 18, "K": 15, "L": 15, "M": 15})
PL.freeze_panes = "C5"

# ======================================================================================
# Balance sheet – selects on CoA report lines
# ======================================================================================
BS = wb.create_sheet("BalanceSheet")
BS["A1"] = "Balance sheet at quarter-ends (ALL)"
BS["A1"].font = F_TITLE
BS["A2"] = ("Insurance contract balances are netted per portfolio (line of business) and "
            "shown as an asset if the portfolio is in a net debit position (17.78).")
BS["A2"].font = F_NOTE
head(BS, 4, ["", "31.03.2027", "30.06.2027", "30.09.2027", "31.12.2027"])
BS["A5"] = "Net insurance contract balance by portfolio (liability +, asset -)"
BS["A5"].font = F_H
icl_rows = {}
for i, ln in enumerate(LINES):
    r = 6 + i
    icl_rows[ln] = r
    BS[f"A{r}"] = f"  {ln}"
    for q in QUARTERS:
        c = col(1 + q)
        BS[f"{c}{r}"] = "=-" + glsum(("report line", '"Insurance contract balances"'),
                                     ("line_of_business", f'"{ln}"'), ("quarter no.", f'"<="&{q}'))
        BS[f"{c}{r}"].number_format = NUM


def bs_rl(rl, q, sign=""):
    return f"={sign}" + glsum(("report line", f'"{rl}"'), ("quarter no.", f'"<="&{q}'))


BSROW = {}
bs_lines = [
    ("ASSETS", None, True),
    ("Cash and cash equivalents", lambda q, c: bs_rl("Cash and cash equivalents", q), False),
    ("Insurance contract assets", lambda q, c: "=" + "+".join(f"MAX(0,-{c}{icl_rows[ln]})" for ln in LINES), False),
    ("Total assets", lambda q, c: f"={c}{BSROW['Cash and cash equivalents']}+{c}{BSROW['Insurance contract assets']}", True),
    ("", None, False),
    ("LIABILITIES", None, True),
    ("Insurance contract liabilities", lambda q, c: "=" + "+".join(f"MAX(0,{c}{icl_rows[ln]})" for ln in LINES), False),
    ("Total liabilities", lambda q, c: f"={c}{BSROW['Insurance contract liabilities']}", True),
    ("", None, False),
    ("EQUITY", None, True),
    ("Share capital", lambda q, c: bs_rl("Share capital", q, "-"), False),
    ("Retained earnings (brought forward)", lambda q, c: bs_rl("Retained earnings", q, "-"), False),
    ("Insurance finance reserve (OCI)", lambda q, c: bs_rl("OCI reserve", q, "-"), False),
    ("Profit for the year to date", lambda q, c: f"=SUM(PnL!C{PLROW['PROFIT BEFORE TAX']}:{col(2 + q)}{PLROW['PROFIT BEFORE TAX']})", False),
    ("Total equity", lambda q, c: (f"=SUM({c}{BSROW['Share capital']}:{c}{BSROW['Profit for the year to date']})"), True),
    ("", None, False),
    ("Check: assets - liabilities - equity (must be 0)", lambda q, c: (f"=ROUND({c}{BSROW['Total assets']}-{c}{BSROW['Total liabilities']}-{c}{BSROW['Total equity']},2)"), True),
]
r = 10
for label, fn, bold in bs_lines:
    if label:
        BSROW[label] = r
    BS[f"A{r}"] = label
    if bold:
        BS[f"A{r}"].font = F_H
    if fn:
        for q in QUARTERS:
            c = col(1 + q)
            BS[f"{c}{r}"] = fn(q, c)
            BS[f"{c}{r}"].number_format = NUM
            if bold:
                BS[f"{c}{r}"].font = F_H
    r += 1
widths(BS, {"A": 62, "B": 15, "C": 15, "D": 15, "E": 15})

# ======================================================================================
# Roll-forward (IFRS 17.100) for a selectable period
# ======================================================================================
RF = wb.create_sheet("Rollforward")
RF["A1"] = "Reconciliation of insurance contract balances (IFRS 17.100, PAA) – from measurement"
RF["A1"].font = F_TITLE
RF["A2"] = "Period (choose Q1, Q2, Q3, Q4 or FY):"
inp(RF["C2"], "FY")
for c, v in zip("EFGHI", ["Q1", "Q2", "Q3", "Q4", "FY"]):
    RF[f"{c}2"] = v
    RF[f"{c}2"].font = F_NOTE
RF["J2"] = "=MATCH(C2,E2:I2,0)"
RF["J2"].font = F_NOTE
RF["A3"] = ("Liability sign: + increases the liability, - decreases it (so a profit shows "
            "as a negative insurance service result here). Attributable expenses and expensed "
            "IACF are shown as incurred and paid through the balances, exactly as journalised.")
RF["A3"].font = F_NOTE
dv4 = DataValidation(type="list", formula1='"Q1,Q2,Q3,Q4,FY"')
RF.add_data_validation(dv4)
dv4.add("C2")


def res_sel(ln, code):
    """Selected-period amount of a measure on Results (Q1..Q4 or FY column)."""
    rr_ = RES[(ln, code)]
    return f"INDEX(Results!$F${rr_}:$J${rr_},1,$J$2)"


def res_open(ln, code):
    rr_ = RES[(ln, code)]
    return f"IF(OR($J$2=1,$J$2=5),0,INDEX(Results!$F${rr_}:$I${rr_},1,MAX(1,$J$2-1)))"


rf_rows = [
    ("Opening balance", {"LRC": lambda l: res_open(l, "LRC_CLOSE"), "LC": lambda l: res_open(l, "LC_CLOSE"),
                         "PV": lambda l: res_open(l, "LIC_PV_CLOSE"), "RA": lambda l: res_open(l, "LIC_RA_CLOSE")}),
    ("  of which insurance contract liabilities", "OPEN_LIAB"),
    ("  of which insurance contract assets", "OPEN_ASSET"),
    ("Insurance revenue", {"LRC": lambda l: "-" + res_sel(l, "REV")}),
    ("Incurred claims and other insurance service expenses",
     {"PV": lambda l: res_sel(l, "CLM_CUR_PV") + "+" + res_sel(l, "EXP_ATTR"),
      "RA": lambda l: res_sel(l, "RA_CUR")}),
    ("Insurance acquisition cash flows – amortised and expensed",
     {"LRC": lambda l: res_sel(l, "IACF_AMORT") + "+" + res_sel(l, "IACF_EXP")}),
    ("Losses and reversals of losses on onerous contracts",
     {"LC": lambda l: res_sel(l, "LC_LOSS") + "-" + res_sel(l, "LC_REV")}),
    ("Changes relating to past service", {"PV": lambda l: res_sel(l, "CLM_PAST_PV"),
                                          "RA": lambda l: res_sel(l, "RA_PAST")}),
    ("Insurance service result (liability sign)", "SUB1"),
    ("Insurance finance expenses – profit or loss", {"PV": lambda l: res_sel(l, "IFIE_UNWIND")}),
    ("Insurance finance expenses – OCI", {}),
    ("Effect of movements in exchange rates and other", {}),
    ("Total changes in statement of comprehensive income", "SUB2"),
    ("Investment components (17.103(c))", {}),
    ("Premiums received (net of refunds)",
     {"LRC": lambda l: res_sel(l, "PREM_RECEIVED") + "-" + res_sel(l, "PREM_REFUNDED")}),
    ("Insurance acquisition cash flows paid", {"LRC": lambda l: "-" + res_sel(l, "IACF_PAID")}),
    ("Claims and other insurance service expenses paid",
     {"PV": lambda l: "-" + res_sel(l, "CLM_PAID") + "-" + res_sel(l, "EXP_ATTR")}),
    ("Total cash flows", "SUB3"),
    ("Closing balance", "CLOSE"),
    ("  of which insurance contract liabilities", "CLOSE_LIAB"),
    ("  of which insurance contract assets", "CLOSE_ASSET"),
    ("Closing balance per measurement (Results)", {"LRC": lambda l: res_sel(l, "LRC_CLOSE"),
                                                    "LC": lambda l: res_sel(l, "LC_CLOSE"),
                                                    "PV": lambda l: res_sel(l, "LIC_PV_CLOSE"),
                                                    "RA": lambda l: res_sel(l, "LIC_RA_CLOSE")}),
    ("Difference (must be 0)", "DIFF"),
]
comps = [("LRC", "LRC excl. loss component"), ("LC", "Loss component"),
         ("PV", "LIC – PV of future cash flows"), ("RA", "LIC – risk adjustment"), ("TOT", "Total")]
RF_DIFF_CELLS, RFROW = [], {}
BLK = len(rf_rows) + 4
start = 5
for bi, ln in enumerate(LINES + ["TOTAL"]):
    top = start + bi * BLK
    RF.cell(row=top, column=1, value=f"Portfolio: {ln}").font = F_H
    head(RF, top + 1, [""] + [c[1] for c in comps])
    rows_ = {}
    for i, (label, spec) in enumerate(rf_rows):
        r = top + 2 + i
        rows_[label if label not in rows_ else label + "#2"] = r
        RFROW[(ln, label, i)] = r
        RF.cell(row=r, column=1, value=label)
        if isinstance(spec, str) or label in ("Opening balance", "Closing balance"):
            RF.cell(row=r, column=1).font = F_H
        for j, (ck, _) in enumerate(comps):
            c = col(2 + j)
            cell = RF[f"{c}{r}"]
            cell.number_format = NUM2
            if spec in ("OPEN_LIAB", "OPEN_ASSET", "CLOSE_LIAB", "CLOSE_ASSET"):
                if ck != "TOT":
                    continue
                if ln == "TOTAL":
                    cell.value = "=" + "+".join(f"F{start + k * BLK + 2 + i}" for k in range(len(LINES)))
                else:
                    base = rows_["Opening balance"] if spec.startswith("OPEN") else rows_["Closing balance"]
                    cell.value = f"=MAX(0,F{base})" if spec.endswith("LIAB") else f"=MIN(0,F{base})"
                continue
            if spec == "DIFF":
                cell.value = (f"=ROUND({c}{rows_['Closing balance']}-"
                              f"{c}{rows_['Closing balance per measurement (Results)']},2)")
                continue
            if ck == "TOT":
                cell.value = f"=SUM(B{r}:E{r})"
            elif ln == "TOTAL":
                cell.value = "=" + "+".join(f"{c}{start + k * BLK + 2 + i}" for k in range(len(LINES)))
            elif spec == "SUB1":
                cell.value = f"=SUM({c}{rows_['Insurance revenue']}:{c}{rows_['Changes relating to past service']})"
            elif spec == "SUB2":
                cell.value = (f"={c}{rows_['Insurance service result (liability sign)']}+SUM({c}"
                              f"{rows_['Insurance finance expenses – profit or loss']}:{c}"
                              f"{rows_['Effect of movements in exchange rates and other']})")
            elif spec == "SUB3":
                cell.value = (f"=SUM({c}{rows_['Premiums received (net of refunds)']}:{c}"
                              f"{rows_['Claims and other insurance service expenses paid']})")
            elif spec == "CLOSE":
                cell.value = (f"={c}{rows_['Opening balance']}+{c}{rows_['Total changes in statement of comprehensive income']}"
                              f"+{c}{rows_['Investment components (17.103(c))']}+{c}{rows_['Total cash flows']}")
            else:
                cell.value = "=" + spec[ck](ln) if ck in spec else 0
    RF_DIFF_CELLS.append(f"Rollforward!B{rows_['Difference (must be 0)']}:F{rows_['Difference (must be 0)']}")
RF_TOTAL = {label: start + len(LINES) * BLK + 2 + i for i, (label, _) in enumerate(rf_rows)}
# second occurrence of the 'of which' rows: map explicitly
RF_TOTAL_OPEN_LIAB, RF_TOTAL_OPEN_ASSET = start + len(LINES) * BLK + 3, start + len(LINES) * BLK + 4
_ci = [i for i, (lab, sp) in enumerate(rf_rows) if sp == "CLOSE_LIAB"][0]
RF_TOTAL_CLOSE_LIAB = start + len(LINES) * BLK + 2 + _ci
RF_TOTAL_CLOSE_ASSET = RF_TOTAL_CLOSE_LIAB + 1
widths(RF, {"A": 56, "B": 18, "C": 16, "D": 20, "E": 18, "F": 16})

# ======================================================================================
# GL_vs_Measurement – helper tables for the checks (readable, one row per comparison)
# ======================================================================================
G = wb.create_sheet("GL_vs_Measurement")
G["A1"] = "Ties between the general ledger (Journals) and the measurement (Results)"
G["A1"].font = F_TITLE
G["A2"] = ("Block 1: movement on insurance contract accounts per journal movement (credit - "
           "debit, liability +) = the measurement movement that feeds the roll-forward line. "
           "Block 2: GL closing balance per portfolio and component = measurement closing "
           "balance. Block 3: P&L from the GL = P&L rebuilt from the measurement.")
G["A2"].font = F_NOTE
G["A2"].alignment = Alignment(wrap_text=True)
G.row_dimensions[2].height = 45
icl_mov = [
    # movement, component, sign, measure, roll-forward line
    ("M01", "LRC_EXCL_LC", 1, "PREM_RECEIVED", "Premiums received"),
    ("M02", "LRC_EXCL_LC", -1, "PREM_REFUNDED", "Premiums received (net of refunds)"),
    ("M03", "LRC_EXCL_LC", -1, "IACF_PAID", "Insurance acquisition cash flows paid"),
    ("M03E", "LRC_EXCL_LC", 1, "IACF_EXP", "IACF – amortised and expensed"),
    ("M04", "LRC_EXCL_LC", 1, "IACF_AMORT", "IACF – amortised and expensed"),
    ("M05", "LRC_EXCL_LC", -1, "REV", "Insurance revenue"),
    ("M06", "LC", 1, "LC_LOSS", "Losses on onerous contracts"),
    ("M07", "LC", -1, "LC_REV", "Reversals of losses"),
    ("M08", "LIC_PV", 1, "CLM_CUR_PV", "Incurred claims and other ISE"),
    ("M09", "LIC_RA", 1, "RA_CUR", "Incurred claims and other ISE"),
    ("M10", "LIC_PV", 1, "CLM_PAST_PV", "Changes relating to past service"),
    ("M11", "LIC_RA", 1, "RA_PAST", "Changes relating to past service"),
    ("M12", "LIC_PV", -1, "CLM_PAID", "Claims and other ISE paid"),
    ("M13", "LIC_PV", 1, "IFIE_UNWIND", "Insurance finance expenses"),
    ("M15A", "LIC_PV", 1, "EXP_ATTR", "Incurred claims and other ISE"),
    ("M15B", "LIC_PV", -1, "EXP_ATTR", "Claims and other ISE paid"),
]
head(G, 4, ["movement", "line", "component", "roll-forward line", "GL Q1", "GL Q2", "GL Q3",
            "GL Q4", "measurement Q1", "measurement Q2", "measurement Q3", "measurement Q4",
            "max abs difference"])
r = 5
for mv, comp, sg, meas, rfl in icl_mov:
    for ln in LINES:
        G[f"A{r}"], G[f"B{r}"], G[f"C{r}"], G[f"D{r}"] = mv, ln, comp, rfl
        for q in QUARTERS:
            G[f"{col(4 + q)}{r}"] = "=" + glsum(("movement", f"$A{r}"), ("line_of_business", f"$B{r}"),
                                               ("measurement_component", f"$C{r}"), ("quarter no.", q),
                                               side="cr_net")
            G[f"{col(8 + q)}{r}"] = f"={'-' if sg < 0 else ''}Results!{col(5 + q)}{RES[(ln, meas)]}"
        G[f"M{r}"] = f"=MAX(ABS(E{r}-I{r}),ABS(F{r}-J{r}),ABS(G{r}-K{r}),ABS(H{r}-L{r}))"
        for c in range(5, 14):
            G.cell(row=r, column=c).number_format = NUM2
        r += 1
G1 = (5, r - 1)
r += 2
G[f"A{r - 1}"] = "Block 2 – closing balances"
G[f"A{r - 1}"].font = F_H
head(G, r, ["component", "line", "measure", "", "GL Q1", "GL Q2", "GL Q3", "GL Q4",
            "measurement Q1", "measurement Q2", "measurement Q3", "measurement Q4",
            "max abs difference"])
r += 1
g2s = r
for comp, meas in (("LRC_EXCL_LC", "LRC_CLOSE"), ("LC", "LC_CLOSE"), ("LIC_PV", "LIC_PV_CLOSE"),
                   ("LIC_RA", "LIC_RA_CLOSE")):
    for ln in LINES:
        G[f"A{r}"], G[f"B{r}"], G[f"C{r}"] = comp, ln, meas
        for q in QUARTERS:
            G[f"{col(4 + q)}{r}"] = "=" + glsum(("measurement_component", f"$A{r}"),
                                               ("line_of_business", f"$B{r}"),
                                               ("quarter no.", f'"<="&{q}'), side="cr_net")
            G[f"{col(8 + q)}{r}"] = f"=Results!{col(5 + q)}{RES[(ln, meas)]}"
        G[f"M{r}"] = f"=MAX(ABS(E{r}-I{r}),ABS(F{r}-J{r}),ABS(G{r}-K{r}),ABS(H{r}-L{r}))"
        for c in range(5, 14):
            G.cell(row=r, column=c).number_format = NUM2
        r += 1
G2 = (g2s, r - 1)
r += 2
G[f"A{r - 1}"] = "Block 3 – P&L rebuilt from the measurement (income +, expense -)"
G[f"A{r - 1}"].font = F_H
head(G, r, ["P&L line", "", "", "", "GL Q1", "GL Q2", "GL Q3", "GL Q4",
            "measurement Q1", "measurement Q2", "measurement Q3", "measurement Q4",
            "max abs difference"])
r += 1
g3s = r


def res_lines(q, measures_, sign="+", lines_=LINES):
    return "".join(f"{sign}Results!{col(5 + q)}{RES[(ln, m)]}" for ln in lines_ for m in measures_)


ise_meas = ["CLM_CUR_PV", "RA_CUR", "CLM_PAST_PV", "RA_PAST", "EXP_ATTR", "IACF_AMORT", "IACF_EXP", "LC_LOSS"]
g3 = [
    ("Insurance revenue", "Insurance revenue", lambda q: "=" + res_lines(q, ["REV"])),
    ("Insurance service expenses", "Insurance service expenses",
     lambda q: "=" + res_lines(q, ise_meas, "-") + res_lines(q, ["LC_REV"], "+")),
    ("Insurance finance expenses", "Insurance finance expenses", lambda q: "=" + res_lines(q, ["IFIE_UNWIND"], "-")),
    ("Other operating expenses", "Other operating expenses (non-attributable)",
     lambda q: "=" + res_lines(q, ["EXP_NONATTR"], "-", ["unallocated"])),
]
for label, plrow, fn in g3:
    G[f"A{r}"] = label
    for q in QUARTERS:
        G[f"{col(4 + q)}{r}"] = f"=PnL!{col(2 + q)}{PLROW[plrow]}"
        G[f"{col(8 + q)}{r}"] = fn(q)
    G[f"M{r}"] = f"=MAX(ABS(E{r}-I{r}),ABS(F{r}-J{r}),ABS(G{r}-K{r}),ABS(H{r}-L{r}))"
    for c in range(5, 14):
        G.cell(row=r, column=c).number_format = NUM2
    r += 1
G[f"A{r}"] = "Profit before tax"
G[f"A{r}"].font = F_H
for q in QUARTERS:
    G[f"{col(4 + q)}{r}"] = f"=PnL!{col(2 + q)}{PLROW['PROFIT BEFORE TAX']}"
    G[f"{col(8 + q)}{r}"] = f"=SUM({col(8 + q)}{g3s}:{col(8 + q)}{r - 1})"
G[f"M{r}"] = f"=MAX(ABS(E{r}-I{r}),ABS(F{r}-J{r}),ABS(G{r}-K{r}),ABS(H{r}-L{r}))"
for c in range(5, 14):
    G.cell(row=r, column=c).number_format = NUM2
G3 = (g3s, r)
widths(G, {"A": 26, "B": 18, "C": 16, "D": 34, **{col(c): 15 for c in range(5, 14)}})
G.freeze_panes = "E5"

# ======================================================================================
# Checks
# ======================================================================================
CK = wb.create_sheet("Checks")
CK["A1"] = "Control checks"
CK["A1"].font = F_TITLE
CK["A2"] = "MASTER CHECK"
CK["A2"].font = F_H
head(CK, 4, ["#", "Check", "Value (difference / count)", "Tolerance", "Result"])
TOL = 0.005


def maxabs(rng):
    return f"MAX(MAX({rng}),-MIN({rng}))"


checks = [
    ("Every journal balances (debit = credit per journal_id): max abs difference",
     "=" + maxabs(JR["journal balance"]), TOL),
    ("Debits = credits per quarter: max abs difference",
     "=MAX(" + ",".join(f"ABS{glsum(('quarter no.', q))}" for q in QUARTERS) + ")", TOL),
    ("Trial balance sums to zero at every quarter-end: max abs total",
     "=MAX(" + ",".join(f"ABS(TrialBalance!{col(4 + 2 * q)}{TB_TOTAL})" for q in QUARTERS) + ")", TOL),
    ("Every posting key maps to exactly one GL account: journal lines without a unique mapping",
     f'=COUNTIF({JR["mapping found"]},"<>1")', 0),
    ("Every journal account exists exactly once in the chart of accounts: lines failing",
     f'=COUNTIF({JR["account in CoA"]},"<>1")', 0),
    ("GL movement on insurance contract accounts per movement, line and quarter = measurement movement (GL_vs_Measurement block 1)",
     f"=MAX(GL_vs_Measurement!M{G1[0]}:M{G1[1]})", TOL),
    ("GL closing balances per portfolio and component = measurement closing balances (block 2)",
     f"=MAX(GL_vs_Measurement!M{G2[0]}:M{G2[1]})", TOL),
    ("P&L from the GL = P&L rebuilt from the measurement incl. profit before tax (block 3)",
     f"=MAX(GL_vs_Measurement!M{G3[0]}:M{G3[1]})", TOL),
]
# bank movement vs cash flows taken directly from the input sheets
pairs = []
for q in QUARTERS:
    qs, qe = QS[q], QE[q]
    prem = (f'SUMIFS({TX["H"]},{TX["D"]},"received",{TX["F"]},{q})'
            f'-SUMIFS({TX["H"]},{TX["D"]},"refunded",{TX["F"]},{q})')
    iacf = (f"SUMPRODUCT((Calc_Premium!$D${A0}:$D${A0 + NPOL - 1}>={qs})*"
            f"(Calc_Premium!$D${A0}:$D${A0 + NPOL - 1}<={qe})*Calc_Premium!$L${A0}:$L${A0 + NPOL - 1})")
    paid = f"SUMIFS({CVR['I']},{CVR['G']},{q})" + (f"-SUMIFS({CVR['I']},{CVR['G']},{q - 1})" if q > 1 else "")
    exps = f"SUMIFS({XR['D']},{XR['E']},{q})"
    bank = glsum(("report line", '"Cash and cash equivalents"'), ("quarter no.", q)) + f"-IF({q}=1,Capital,0)"
    pairs.append(f"ABS(({bank})-({prem}-{iacf}-({paid})-{exps}))")
checks.append(("Cash movement (excl. capital) = premiums received - refunds - IACF paid - claims paid - expenses, taken directly from the input sheets: max abs difference",
               "=MAX(" + ",".join(pairs) + ")", TOL))
checks.append(("Balance sheet balances at every quarter-end: max abs difference",
               "=MAX(" + ",".join(f"ABS(BalanceSheet!{col(1 + q)}{BSROW['Check: assets - liabilities - equity (must be 0)']})" for q in QUARTERS) + ")", TOL))
tot_exp = f'SUMIFS({TX["H"]},{TX["D"]},"written")'
checks.append(("Premium tie-out: FY revenue + unearned premium at 31.12 = written premium in the template (net of cancellations): difference",
               f"=ABS(PnL!G{PLROW['Insurance revenue']}+Calc_Premium!G{blocks['UPR'] + NPOL}-{tot_exp})", TOL))
checks.append(("Claims paid tie-out: claims paid in the GL (movement M12, FY) = paid_to_date at 31.12 in the template: difference",
               f"=ABS({glsum(('movement', chr(34) + 'M12' + chr(34)), ('measurement_component', chr(34) + 'LIC_PV' + chr(34)))}-SUMIFS({CVR['I']},{CVR['G']},4))", TOL))
checks.append(("LIC movement analysis closes on every row of Calc_LIC: max abs check value",
               f"={maxabs(f'Calc_LIC!$AE$5:$AE${LIC_END}')}", TOL))
pairs = [f"ABS(Results!{col(5 + q)}{RES[(ln, 'LRC_CLOSE')]}-Results!{col(5 + q)}{RES[(ln, 'LRC_POLICY')]})"
         for ln in LINES for q in QUARTERS]
checks.append(("LRC roll (opening + movements) = sum of policy-level LRC, per line and quarter: max abs difference",
               "=MAX(" + ",".join(pairs) + ")", TOL))
pairs = []
for ln in LINES:
    for q in QUARTERS:
        pairs.append(f"ABS(Results!{col(5 + q)}{RES[(ln, 'CLM_CUR_PV')]}-{lic_sum('claims – current service', q, chr(34) + ln + chr(34))})")
        pairs.append(f"ABS(Results!{col(5 + q)}{RES[(ln, 'RA_CUR')]}-{lic_sum('RA – current service', q, chr(34) + ln + chr(34))})")
checks.append(("Rounding residual absorbed by current-service movements is immaterial: max abs residual",
               "=MAX(" + ",".join(pairs) + ")", 0.05))
checks.append(("Roll-forward (selected period) closes and equals measurement closing balances: max abs difference",
               "=MAX(" + ",".join(maxabs(c_) for c_ in RF_DIFF_CELLS) + ")", TOL))
pl_col = "INDEX(PnL!$C${r}:$G${r},1,Rollforward!$J$2)"
bs_col = "INDEX(BalanceSheet!$B${r}:$E${r},1,MIN(4,Rollforward!$J$2))"
isr_row = [i for i, (lab, sp) in enumerate(rf_rows) if sp == "SUB1"][0]
ifie_row = [i for i, (lab, _) in enumerate(rf_rows) if lab == "Insurance finance expenses – profit or loss"][0]
rft = start + len(LINES) * BLK + 2
checks.append(("Roll-forward (selected period) ties to the P&L (insurance service result, finance expenses) and to the balance sheet (insurance contract liabilities and assets): max abs difference",
               "=MAX(" + ",".join([
                   f"ABS(Rollforward!F{rft + isr_row}+{pl_col.format(r=PLROW['INSURANCE SERVICE RESULT'])})",
                   f"ABS(Rollforward!F{rft + ifie_row}+{pl_col.format(r=PLROW['Insurance finance expenses'])})",
                   f"ABS(Rollforward!F{RF_TOTAL_CLOSE_LIAB}-{bs_col.format(r=BSROW['Insurance contract liabilities'])})",
                   f"ABS(Rollforward!F{RF_TOTAL_CLOSE_ASSET}+{bs_col.format(r=BSROW['Insurance contract assets'])})",
               ]) + ")", TOL))
checks.append(("IACF switch consistency: no amortisation where IACF is expensed, no expensing where deferred (count of violations)",
               "=" + "+".join(
                   f'IF({lp("C", chr(34) + ln + chr(34))}="expense",'
                   f'(Results!J{RES[(ln, "IACF_AMORT")]}<>0),'
                   f'(Results!J{RES[(ln, "IACF_EXP")]}<>0))' for ln in LINES), 0))
checks.append(("No journal line with a negative amount or with both debit and credit (count)",
               f'=COUNTIF({JR["debit"]},"<0")+COUNTIF({JR["credit"]},"<0")'
               f"+SUMPRODUCT(({JR['debit']}>0)*({JR['credit']}>0))", 0))
checks.append(("Onerous test: carrying-amount reconciliation (UPR - unamortised IACF = LRC + premium not yet received): max abs difference",
               f"={maxabs(f'Onerous!$S$5:$S${ON_END}')}", TOL))
checks.append(("PAA eligibility: number of policies with coverage > 1 year (17.53(b))",
               f'=COUNTIF(Calc_Premium!$I${A0}:$I${A0 + NPOL - 1},"FLAG*")', 0))

for i, (label, formula, tol) in enumerate(checks):
    r = 5 + i
    CK[f"A{r}"] = f"C{i + 1}"
    CK[f"B{r}"] = label
    CK[f"B{r}"].alignment = Alignment(wrap_text=True)
    CK[f"C{r}"] = formula
    CK[f"C{r}"].number_format = "#,##0.00"
    CK[f"D{r}"] = tol
    CK[f"E{r}"] = f'=IF(ROUND(C{r},6)<=D{r},"OK","FAIL")'
CK_END = 4 + len(checks)
CK["B2"] = f'=IF(COUNTIF(E5:E{CK_END},"OK")={len(checks)},"OK – all {len(checks)} checks pass","FAIL – see below")'
CK["B2"].font = F_H
for rng in (f"E5:E{CK_END}", "B2"):
    CK.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({rng.split(":")[0]},2)="OK"'], fill=FILL_OK))
    CK.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({rng.split(":")[0]},4)="FAIL"'], fill=FILL_BAD))
widths(CK, {"A": 6, "B": 100, "C": 22, "D": 11, "E": 9})


# ======================================================================================
# Open questions (prototype defaults waiting for the user's decision)
# ======================================================================================
Q_ = wb.create_sheet("Open_Questions")
Q_["A1"] = "Open questions – prototype defaults that need the user's decision"
Q_["A1"].font = F_TITLE
head(Q_, 3, ["#", "Topic", "Prototype default", "Alternatives", "Where", "Raised by"])
oq = [
    ("Level of aggregation", "One group per line and 2027 cohort, assessed not onerous under 17.18; no 17.16 three-way split", "Split into onerous / no significant possibility / remaining", "Calc_Premium, Onerous", "ifrs17-expert"),
    ("IACF (17.59(a))", "Defer and amortise like revenue, all lines", "Expense when paid (switch per line on Parameters); changes the onerous test", "Parameters C32:C34", "ifrs17-expert"),
    ("Revenue pattern (B126)", "Pro rata by days", "Uneven pattern (e.g. seasonal / earthquake exposure for property)", "Calc_Premium block 2", "ifrs17-expert"),
    ("Overdue instalment P08", "Still fully expected (revenue unchanged; LRC of P08 negative)", "Reduce expected premium via a non-collection parameter (cuts revenue)", "Premium_Tx", "ifrs17-expert"),
    ("Cancellation P05", "Pro-rata refund; unamortised IACF written off in the cancellation quarter; no commission clawback", "Clawback input reducing the IACF balance", "Calc_Premium block 6", "both"),
    ("IBNR method", "Bornhuetter-Ferguson by accident quarter with assumed ELR and % unreported", "ELR minus reported with floor; chain ladder from milestone 2", "Calc_LIC, Parameters", "ifrs17-expert"),
    ("Discounting", "motor_tpl only; flat 4% ALL; T = 2 years; locked settlement date per accident quarter; no illiquidity premium", "Payment pattern from paid triangle; input yield curve; discount all lines", "Parameters, Calc_LIC", "ifrs17-expert"),
    ("Risk adjustment", "Lognormal-CV approximation at 75% (CV 20/10/15%); no diversification", "ODP bootstrap (milestone 2); entity-level RA with diversification", "Parameters L32:L34", "ifrs17-expert"),
    ("RA disaggregation (17.81)", "Not split: whole RA change in insurance service result", "Split finance part into IFIE", "Calc_LIC", "both"),
    ("Interim reporting and past-service classification (IAS 34.28 / 17.B137) – ONE decision", "Year-to-date view: past-service basis 'accident_year' (every accident of the reporting year is current service, so the quarters add up to the annual disclosure); journals still posted as discrete quarterly movements", "Discrete quarters (basis 'accident_quarter': development on earlier quarters is past service; quarters do not add up to the annual classification)", "Parameters B15", "both agents (initially disagreed)"),
    ("Onerous test & loss component release", "Indicator = expected combined ratio > 100%; LC recomputed every quarter-end", "Systematic allocation of FCF changes (17.49-52)", "Onerous", "ifrs17-expert"),
    ("Claims-handling costs (ULAE, B65)", "No ULAE provision; attributable expenses expensed as paid", "ULAE % of unpaid claims in the LIC", "Expenses, Calc_LIC", "both"),
    ("FX (17.30, IAS 21)", "Constant 100 ALL/EUR; journals in ALL only", "Quarter-end rates, retranslation, FX account and currency dimension on journals", "Parameters A27:E28", "both"),
    ("Posting design", "Full posting incl. cash (posting key CASH_SETTLEMENT -> bank 1000), movement-based, quarter-end posting date, portfolio x cohort granularity", "Adjustment layer on the client's own ledger; balance true-up; reversing entries", "Journals", "insurance-accounting-expert"),
    ("Premium receivable", "None: unpaid premium sits inside the LRC (17.55)", "Separate receivable account (local GAAP bridge, later)", "CoA", "insurance-accounting-expert"),
    ("Expense input", "New input sheet: attributable expenses per line and quarter; non-attributable expenses at entity level ('unallocated', not allocated to portfolios in the GL)", "Add to the standard template in milestone 1; allocation key for controlling", "Expenses", "both"),
    ("Discount curve by currency (17.36)", "ALL rate for all discounted claims (only motor_tpl, all ALL)", "Curve chosen by the currency of the cash flows", "Calc_LIC, Onerous", "ifrs17-expert"),
    ("Cancellation true-up timing", "Booked in the quarter of the cancellation date", "Quarter in which the cancellation is processed (late notification)", "Calc_Premium block 2", "ifrs17-expert"),
    ("Zero journal lines", "Kept in the grid (stable layout); filter non-zero = 1 for the export", "Export only non-zero lines (most accounting systems reject zero lines)", "Journals", "insurance-accounting-expert"),
    ("Year-end close", "No closing entry to retained earnings (the client's ledger usually closes the year)", "Engine posts the closing entry; FY2028 opening TB must bring P&L into 3100", "TrialBalance", "insurance-accounting-expert"),
    ("Chart of accounts", "Generic fictional numbering 1000-7000", "Client-specific mapping CSV", "CoA, Mapping", "insurance-accounting-expert"),
    ("Share capital", "ALL 50m paid in on 01.01.2027", "Any amount", "Parameters B8", "insurance-accounting-expert"),
    ("Reinsurance", "None in v1", "Property quota share and motor TPL excess of loss in v2", "–", "both"),
]
for i, row in enumerate(oq):
    r = 4 + i
    Q_.cell(row=r, column=1, value=i + 1)
    for j, v in enumerate(row):
        c = Q_.cell(row=r, column=2 + j, value=v)
        c.alignment = Alignment(wrap_text=True, vertical="top")
widths(Q_, {"A": 4, "B": 28, "C": 55, "D": 50, "E": 22, "F": 22})

# Sheet order: keep the flow of the calculation, then outputs
order = ["README", "Parameters", "Policies", "Premium_Tx", "Claims", "Claims_Val", "Expenses",
         "Calc_Premium", "Calc_LIC", "Onerous", "Results", "CoA", "Mapping", "Journals",
         "TrialBalance", "PnL", "BalanceSheet", "Rollforward", "GL_vs_Measurement", "Checks",
         "Open_Questions"]
wb._sheets = [wb[n] for n in order]
# tab colours: inputs yellow, calculations blue, outputs green, checks red
for n in ["Parameters", "Policies", "Premium_Tx", "Claims", "Claims_Val", "Expenses"]:
    wb[n].sheet_properties.tabColor = "F4C430"
for n in ["Calc_Premium", "Calc_LIC", "Onerous", "Results"]:
    wb[n].sheet_properties.tabColor = "5B9BD5"
for n in ["CoA", "Mapping", "Journals", "TrialBalance", "PnL", "BalanceSheet", "Rollforward"]:
    wb[n].sheet_properties.tabColor = "70AD47"
wb["Checks"].sheet_properties.tabColor = "C00000"
wb["GL_vs_Measurement"].sheet_properties.tabColor = "C00000"

# Excel refuses formulas longer than 8,192 characters: guard against that here.
longest = max((len(c.value), ws.title, c.coordinate) for ws in wb for row in ws.iter_rows()
              for c in row if isinstance(c.value, str) and c.value.startswith("="))
assert longest[0] < 8000, f"Formula too long for Excel: {longest}"
print(f"Longest formula: {longest[0]} characters ({longest[1]}!{longest[2]})")

wb.calculation.fullCalcOnLoad = True  # Excel recalculates everything when opened
wb.save(OUT)
print(f"Written {OUT}")

# openpyxl stores formulas without results. If LibreOffice is installed, recalculate once so
# the file also carries the calculated values (useful for previews and quick viewers).
if shutil.which("soffice"):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir",
                        tmp, str(OUT)], check=True, capture_output=True, timeout=300)
        shutil.move(str(Path(tmp) / OUT.name), OUT)
    print("Recalculated with LibreOffice (formulas kept, values cached)")
