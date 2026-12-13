"""
Verify the Excel prototype against independently computed figures.

1. Recalculates the workbook with LibreOffice (headless) – openpyxl writes formulas only.
2. Compares key results with values computed separately in Python by the ifrs17-expert
   agent (expected values below are hand-checkable).
3. Flips switches (scenarios) on a copy of the workbook and re-checks.

Run:  python prototype/verify_prototype.py
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from openpyxl import load_workbook

SRC = Path(__file__).parent / "IFRS17_PAA_prototype_FY2027.xlsx"
TOL = 1.0  # ALL


def recalc(path: Path, outdir: Path) -> Path:
    subprocess.run(["soffice", "--headless", "--calc", "--convert-to", "xlsx", "--outdir",
                    str(outdir), str(path)], check=True, capture_output=True, timeout=300)
    return outdir / path.name


def results_row(ws, line, measure):
    for r in range(5, ws.max_row + 1):
        if ws[f"A{r}"].value == f"{line}|{measure}":
            return [ws.cell(row=r, column=c).value for c in range(6, 11)]  # Q1..Q4, FY
    raise KeyError(line, measure)


def pl_row(ws, label):
    for r in range(5, 25):
        if ws[f"A{r}"].value == label:
            return [ws.cell(row=r, column=c).value for c in range(3, 8)]  # Q1..Q4, FY
    raise KeyError(label)


failures = []


def check(name, actual, expected, tol=TOL):
    ok = abs(actual - expected) <= tol
    print(f"  {'OK  ' if ok else 'FAIL'} {name}: {actual:,.2f} (expected {expected:,.2f})")
    if not ok:
        failures.append(name)


def scenario(label, edits, assertions, periods=("FY",)):
    """Copy the workbook, apply cell edits, recalc, run assertions(wb).
    The roll-forward checks (C16, C17) test the period selected on the Rollforward sheet,
    so the scenario is recalculated once per period in `periods`."""
    for per in periods:
        _scenario(f"{label} [roll-forward period {per}]", edits + [("Rollforward", "C2", per)],
                  assertions if per == periods[0] else (lambda wb: None))


def _scenario(label, edits, assertions):
    print(f"\n== {label}")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        src = tmp / "in" / SRC.name
        src.parent.mkdir()
        shutil.copy(SRC, src)
        if edits:
            wb = load_workbook(src)
            for sheet, cell, value in edits:
                wb[sheet][cell] = value
            wb.save(src)
        out = recalc(src, tmp / "out")
        wb = load_workbook(out, data_only=True)
        print(f"  Master check: {wb['Checks']['B2'].value}")
        if not str(wb["Checks"]["B2"].value).startswith("OK"):
            failures.append(f"{label}: master check")
            ck = wb["Checks"]
            for rr in range(5, ck.max_row + 1):
                if ck[f"E{rr}"].value == "FAIL":
                    print(f"    FAIL {ck[f'A{rr}'].value}: {ck[f'C{rr}'].value} – {ck[f'B{rr}'].value}")
        assertions(wb)


def base(wb):
    pl = wb["PnL"]
    for q, exp in zip(range(4), [3_600_000, 5_460_000, 7_590_000, 8_050_000]):
        check(f"Revenue Q{q + 1}", pl_row(pl, "Insurance revenue")[q], exp)
    for q, exp in zip(range(4), [-89_517, 2_445_908, 2_079_997, 3_265_244]):
        check(f"Insurance service result Q{q + 1}", pl_row(pl, "INSURANCE SERVICE RESULT")[q], exp)
    for q, exp in zip(range(1, 4), [-18_393, -24_978, -49_974]):
        check(f"Insurance finance expense Q{q + 1}", pl_row(pl, "Insurance finance expenses")[q], exp)
    r = wb["Results"]
    for line, exp in [("motor_tpl", 2_361_000), ("motor_own_damage", 1_096_000), ("property", 718_000)]:
        check(f"Closing LRC {line}", results_row(r, line, "LRC_CLOSE")[4], exp)
    check("LIC PV motor_tpl 31.12", results_row(r, "motor_tpl", "LIC_PV_CLOSE")[4], 6_234_871)
    check("LIC RA motor_tpl 31.12", results_row(r, "motor_tpl", "LIC_RA_CLOSE")[4], 752_644)
    check("LIC PV motor_own_damage 31.12", results_row(r, "motor_own_damage", "LIC_PV_CLOSE")[4], 110_400)
    check("LIC PV property 31.12", results_row(r, "property", "LIC_PV_CLOSE")[4], 1_993_120)
    check("LIC RA property 31.12", results_row(r, "property", "LIC_RA_CLOSE")[4], 186_580)
    check("IBNR motor_tpl Q1 (0.65 x 1.8m x 70%)", wb["Calc_LIC"]["K5"].value, 819_000)


def accident_quarter(wb):
    pl = wb["PnL"]
    # classification changes, the insurance service result must not
    for q, exp in zip(range(4), [-89_517, 2_445_908, 2_079_997, 3_265_244]):
        check(f"ISR unchanged Q{q + 1}", pl_row(pl, "INSURANCE SERVICE RESULT")[q], exp)
    past = pl_row(pl, "  Changes relating to past service (incurred claims)")
    print(f"  Past service by quarter (now non-zero): {[round(x) for x in past]}")
    if all(abs(x) < 1 for x in past):
        failures.append("accident_quarter: past service should be non-zero")


def onerous_tpl(wb):
    check("Loss component motor_tpl 31.12 at ELR 85%",
          results_row(wb["Results"], "motor_tpl", "LC_CLOSE")[3], 148_292)


def expense_iacf(wb):
    r = wb["Results"]
    check("No IACF amortisation when expensed (motor_tpl FY)",
          results_row(r, "motor_tpl", "IACF_AMORT")[4], 0)
    check("IACF expensed motor_tpl FY = commissions paid", results_row(r, "motor_tpl", "IACF_EXP")[4],
          730_000 + 366_000 + 549_000)


ALL_PERIODS = ("FY", "Q1", "Q2", "Q3", "Q4")
scenario("Base case", [], base, ALL_PERIODS)
scenario("Past-service basis = accident_quarter", [("Parameters", "B15", "accident_quarter")],
         accident_quarter)
scenario("motor_tpl ELR 85% -> onerous", [("Parameters", "D32", 0.85)], onerous_tpl)
scenario("motor_tpl IACF expensed", [("Parameters", "C32", "expense")], expense_iacf, ALL_PERIODS)

print("\nRESULT:", "ALL OK" if not failures else f"{len(failures)} FAILURE(S): {failures}")
sys.exit(1 if failures else 0)
