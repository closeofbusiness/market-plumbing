#!/usr/bin/env python3
"""
build_closure.py --release 2026Q3 --zip data/vintages/z1_20261210/z1_csv_files.zip

Release-parameterised version of bin/build_closure_2026Q2.py (which is left unchanged).
Builds the N2c "funding closure" table (findings/2026-08-29-N2c-The-Funding-Closure.md, section 2,
US Treasury absorption by sector; section 4, equity side) from ONE Federal Reserve Z.1 bulk CSV
package (z1_csv_files.zip). Units: Z.1 flows, $bn (raw $mn / 1000), NSA quarterly "_tu" series;
calendar-year columns are the sum of the four NSA quarters; quarter columns are the single NSA quarter.

Derived from --release YYYYQn (release year Y, release quarter n):
    period columns : Y-3, Y-2, Y-1 (calendar years), then YQ1 .. YQn
    equity input   : data/z1_equity_netbuyers/netbuyers_quarterly_<release>.csv
                     (built by bin/z1_equity_netbuyers.py --release <release> --zip <same zip>)
    output         : _research/<date>-N2c-closure_<release>.csv  (existing file of that name if one
                     exists, else today's date; override with --out)
Reads the three Treasury tables (F3_2_t_tu, S122_t_tu, S129_t_tu) straight from the zip; no network.
Grouping, series codes and the C-124 correction (S129 pension aggregate already contains state and
local DB pension funds, so FU223061143 is not added) are identical to build_closure_2026Q2.py.

Every series code is cross-checked by DESCRIPTION TEXT against the zip's own data dictionaries
(data_dictionary/*.txt): the description recorded below must equal the zip's text, else CHANGED is
printed. If the zip carries no dictionaries (e.g. a three-CSV repackaging) the check is skipped and
says so.
"""
import argparse
import csv
import datetime
import io
import re
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
Z1_TABLES = ("F3_2_t_tu", "S122_t_tu", "S129_t_tu")
EQUITY_TABLE = "F51_1_t_tu"


def load_wide_csv_text(text):
    return {row["date"]: row for row in csv.DictReader(io.StringIO(text, newline=""))}


def to_bn(raw_val):
    if raw_val is None:
        return None
    raw_val = raw_val.strip()
    if raw_val in ("", "ND"):
        return None
    try:
        return float(raw_val) / 1000.0
    except ValueError:
        return None


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--release", required=True, help="e.g. 2026Q2 or 2026Q3")
    ap.add_argument("--zip", required=True, help="path to the Z.1 bulk CSV zip (z1_csv_files.zip)")
    ap.add_argument("--out", help="override output CSV path")
    a = ap.parse_args()
    m = re.fullmatch(r"(\d{4})Q([1-4])", a.release)
    if not m:
        ap.error("--release must look like 2026Q3")
    a.year, a.qn = int(m.group(1)), int(m.group(2))
    return a


ARGS = parse_args()
RELEASE_YEAR, RELEASE_Q = ARGS.year, ARGS.qn
PERIODS_ANNUAL = [RELEASE_YEAR - 3, RELEASE_YEAR - 2, RELEASE_YEAR - 1]
Q_CUR = [(f"{RELEASE_YEAR}Q{q}", q) for q in range(1, RELEASE_Q + 1)]
PERIOD_COLS = [str(y) for y in PERIODS_ANNUAL] + [lab for lab, _ in Q_CUR]
EQUITY_Q = PROJECT / f"data/z1_equity_netbuyers/netbuyers_quarterly_{ARGS.release}.csv"
if ARGS.out:
    OUT_CLOSURE = Path(ARGS.out)
else:
    existing = sorted((PROJECT / "_research").glob(f"*-N2c-closure_{ARGS.release}.csv"))
    OUT_CLOSURE = existing[0] if existing else PROJECT / f"_research/{datetime.date.today().isoformat()}-N2c-closure_{ARGS.release}.csv"

with zipfile.ZipFile(ARGS.zip) as zf:
    names = set(zf.namelist())
    sep_tables = {}
    for t in Z1_TABLES:
        member = f"csv/{t}.csv"
        if member not in names:
            sys.exit(f"member {member} not in {ARGS.zip}; stopping rather than guessing")
        sep_tables[t] = load_wide_csv_text(zf.read(member).decode("utf-8"))
    dictionaries = {}
    for t in Z1_TABLES + (EQUITY_TABLE,):
        member = f"data_dictionary/{t}.txt"
        if member in names:
            dictionaries[t] = zf.read(member).decode("utf-8", errors="replace")

# Latest quarter present must be the release quarter, else the wrong zip was passed
_latest = max(d for d in sep_tables["F3_2_t_tu"] if re.fullmatch(r"\d{4}:Q\d", d))
if _latest != f"{RELEASE_YEAR}:Q{RELEASE_Q}":
    sys.exit(f"zip's latest quarter is {_latest}, not {RELEASE_YEAR}:Q{RELEASE_Q}; wrong --zip or --release")


def sep_val(code, quarter):
    for tbl in sep_tables.values():
        row = tbl.get(quarter)
        if row and code in row:
            return to_bn(row[code])
    return None


def sep_annual(code, year):
    total, n = 0.0, 0
    for q in (1, 2, 3, 4):
        v = sep_val(code, f"{year}:Q{q}")
        if v is not None:
            total += v
            n += 1
    return total if n == 4 else (total if n else None)


# ---- Row definitions (identical to build_closure_2026Q2.py) ----
ROWS = [
    ("Money market funds", [("Money market funds", "FU633061105.Q")]),
    ("Households + nonprofits", [
        ("Households + nonprofits", "FU153061105.Q"),
        ("Hedge funds, domestic [now broken out separately; June had no separate line -- was already inside the June household residual; added here to preserve the doc's own 'incl. hedge funds' definition]", "FU623061103.Q"),
    ]),
    ("Rest of world", [("Rest of world", "FU263061105.Q")]),
    ("Federal Reserve", [("Federal Reserve (central bank)", "FU713061103.Q")]),
    ("Banks (private depository)", [("Private depository institutions (S122 aggregate)", "FU703061105.Q")]),
    ("Mutual funds + ETFs + closed-end", [
        ("Mutual funds", "FU653061105.Q"),
        ("ETFs", "FU563061103.Q"),
        ("Closed-end funds", "FU553061103.Q"),
    ]),
    # C-124 (27 Sep 2026): the S129 pension aggregate already contains state and local DB pension funds
    # (FU593061105 = FU573061105 + FU343061105 + FU223061143, exactly, every quarter), so FU223061143 is
    # no longer added on top. Both vintages had counted it twice: in this vintage $78.2bn, $70.2bn and $58.6bn
    # in 2023-2025, $20.8bn in 2026Q1 and -$5.5bn in 2026Q2. With it removed, the nine rows close on net
    # issuance to within $5bn in every period.
    ("Insurers + pensions (incl. S&L retirement)", [
        ("Property-casualty insurers [replaces June's combined FU523061105]", "FU513061105.Q"),
        ("Life insurers [replaces June's combined FU523061105]", "FU543061105.Q"),
        ("Pensions (S129 aggregate, includes state and local DB pension funds)", "FU593061105.Q"),
    ]),
    ("Broker-dealers", [("Security brokers and dealers [FU663061105, June used FU663061103]", "FU663061105.Q")]),
    ("State & local govts, GSEs, corporates, other", [
        ("GSEs", "FU403061105.Q"),
        ("Nonfinancial corporate business", "FU103061103.Q"),
        ("State & local governments", "FU213061103.Q"),
        ("Other financial business (CCP-held Treasuries)", "FU503061123.Q"),
        ("Issuers of asset-backed securities", "FU673061103.Q"),
        ("Holding companies", "FU733061103.Q"),
    ]),
]
TOTAL_ROW = ("Net issuance (Federal government liability, = all-sector absorption)", "FU313161105.Q")
CHECK_ROW = ("All-sector check (holder side, Treasury securities asset)", "FU893061105.Q")

closure_rows_out = []


def period_vals(code_list):
    """{column: value} for a list of codes summed (calendar years, then release-year quarters)."""
    out = {}
    for year in PERIODS_ANNUAL:
        s = 0.0
        for c in code_list:
            s += sep_annual(c, year) or 0.0
        out[str(year)] = round(s, 1)
    for lab, qn in Q_CUR:
        s = 0.0
        for c in code_list:
            s += sep_val(c, f"{RELEASE_YEAR}:Q{qn}") or 0.0
        out[lab] = round(s, 1)
    return out


for row_label, components in ROWS:
    closure_rows_out.append({"market": "Treasury", "row": row_label,
                             **period_vals([code for _, code in components])})

for label, code in (TOTAL_ROW, CHECK_ROW):
    closure_rows_out.append({"market": "Treasury", "row": label, **period_vals([code])})

# Sum-of-9-rows check (does the table close?)
sum9 = {p: 0.0 for p in PERIOD_COLS}
for r in closure_rows_out:
    if r["row"] not in (TOTAL_ROW[0], CHECK_ROW[0]):
        for p in sum9:
            sum9[p] += r[p]
closure_rows_out.append({"market": "Treasury", "row": "[diagnostic] sum of 9 buyer rows",
                         **{p: round(v, 1) for p, v in sum9.items()}})

# ---- Equity side: F51.1.t NSA flows already extracted by bin/z1_equity_netbuyers.py ----
equity_quarterly = {}
with EQUITY_Q.open(newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        equity_quarterly.setdefault(row["series_code"], {})[row["quarter"]] = {
            "flow_bn": float(row["flow_bn"]) if row["flow_bn"] not in ("", None) else None,
        }

EQUITY_ROWS = [
    ("All sectors (total net issuance)", "total", "FU893064105.Q"),
    ("Nonfinancial corporate business (issuer, net buybacks)", "issuer", "FU103164105.Q"),
    ("Households and nonprofit organizations (holder)", "holder", "FU153064105.Q"),
    ("Exchange-traded funds (holder)", "holder", "FU563064100.Q"),
    ("Rest of the world (holder)", "holder", "FU263064105.Q"),
    ("Mutual funds (holder)", "holder", "FU653064100.Q"),
    ("Hedge funds, domestic (holder)", "holder", "FU623064105.Q"),
]


def equity_annual(code, year):
    total, n = 0.0, 0
    for q in (1, 2, 3, 4):
        cell = equity_quarterly.get(code, {}).get(f"{year}:Q{q}")
        if cell and cell["flow_bn"] is not None:
            total += cell["flow_bn"]
            n += 1
    return round(total, 1) if n == 4 else None


def equity_q(code, year, qn):
    cell = equity_quarterly.get(code, {}).get(f"{year}:Q{qn}")
    return round(cell["flow_bn"], 1) if cell and cell["flow_bn"] is not None else None


for label, role, code in EQUITY_ROWS:
    vals = {str(y): equity_annual(code, y) for y in PERIODS_ANNUAL}
    vals.update({lab: equity_q(code, RELEASE_YEAR, qn) for lab, qn in Q_CUR})
    closure_rows_out.append({"market": "Equity", "row": label, **vals})

# ---- Description cross-check against this zip's own data dictionaries ----
# Description text expected per code (as read in the 2026Q3 dictionaries on 18 Dec 2026).
# Broker-dealers: the 2026Q2 refresh recorded "Security brokers and dealers; Treasury securities; asset";
# the 2026Q3 text is "...; Treasury securities (net); asset" -- the check below flags it.
EXPECTED_DESC = {
    "FU633061105.Q": "Money market funds; Treasury securities; asset",
    "FU153061105.Q": "Households and nonprofit organizations; Treasury securities; asset",
    "FU623061103.Q": "Hedge funds (domestic); Treasury securities net of short sales; asset (market value)",
    "FU263061105.Q": "Rest of the world; Treasury securities; asset",
    "FU713061103.Q": "Central bank; total Treasury securities; asset",
    "FU703061105.Q": "Private depository institutions; Treasury securities; asset",
    "FU653061105.Q": "Mutual funds; Treasury securities; asset (market value)",
    "FU563061103.Q": "Exchange-traded funds; Treasury securities; asset",
    "FU553061103.Q": "Closed-end funds; Treasury securities; asset",
    "FU513061105.Q": "Property-casualty insurance companies; Treasury securities, including those held by U.S. residual market reinsurers; asset",
    "FU543061105.Q": "Life insurance companies; Treasury securities; asset",
    "FU593061105.Q": "Pension funds; Treasury securities; asset",
    "FU663061105.Q": "Security brokers and dealers; Treasury securities; asset",
    "FU403061105.Q": "Government-sponsored enterprises; Treasury securities; asset",
    "FU103061103.Q": "Nonfinancial corporate business; Treasury securities; asset",
    "FU213061103.Q": "State and local governments; Treasury securities, excluding SLGS; asset",
    "FU503061123.Q": "Other financial business; Treasury securities held by central clearing counterparties; asset",
    "FU673061103.Q": "Issuers of asset-backed securities; Treasury securities; asset",
    "FU733061103.Q": "Holding companies; Treasury securities; asset",
    "FU313161105.Q": "Federal government; total marketable Treasury securities; liability",
    "FU893061105.Q": "All sectors; Treasury securities; asset",
    "FU893064105.Q": "All sectors; corporate equities; asset",
    "FU103164105.Q": "Nonfinancial corporate business; corporate equities; liability",
    "FU153064105.Q": "Households and nonprofit organizations; corporate equities; asset",
    "FU563064100.Q": "Exchange-traded funds; corporate equities; asset",
    "FU263064105.Q": "Rest of the world; U.S. corporate equities; asset",
    "FU653064100.Q": "Mutual funds; corporate equities; asset",
    "FU623064105.Q": "Hedge funds (domestic); corporate equities net of short sales; asset",
}
# Only FU663061105.Q's 2026Q2-release text is recorded in the repo (findings/2026-09-12-N2c-Closure-Refresh-2026Q2.md);
# the other texts are as read in the 2026Q3 dictionaries, because the 2026Q2 dictionaries were not kept.

print(f"=== DESCRIPTION CHECK vs this zip's data dictionaries ({len(EXPECTED_DESC)} codes) ===")
if not dictionaries:
    print("  SKIPPED: the zip carries no data_dictionary/*.txt")
else:
    zip_desc = {}
    for text in dictionaries.values():
        for line in text.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2:
                zip_desc.setdefault(parts[0].strip(), parts[1].strip())
    n_changed = 0
    for code, exp in EXPECTED_DESC.items():
        got = zip_desc.get(code)
        if got == exp:
            print(f"  OK       {code:15s} {got}")
        elif got is None:
            n_changed += 1
            print(f"  MISSING  {code:15s} not in the zip's dictionaries (recorded: {exp!r})")
        else:
            n_changed += 1
            print(f"  CHANGED  {code:15s} zip: {got!r}  recorded: {exp!r}")
    print(f"  {len(EXPECTED_DESC) - n_changed} OK, {n_changed} CHANGED or MISSING")

# ---- write output ----
OUT_CLOSURE.parent.mkdir(parents=True, exist_ok=True)
with OUT_CLOSURE.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["market", "row"] + PERIOD_COLS)
    w.writeheader()
    for r in closure_rows_out:
        w.writerow(r)
print(f"\nwrote {OUT_CLOSURE} ({len(closure_rows_out)} rows)")

for market, title in (("Treasury", "TREASURY CLOSURE TABLE"), ("Equity", "EQUITY TABLE")):
    print(f"\n=== {title}, $bn (Z.1 flows, NSA quarterly; calendar years = sum of 4 quarters) ===")
    print(f"{'row':55s} " + " ".join(f"{c:>9s}" for c in PERIOD_COLS))
    for r in closure_rows_out:
        if r["market"] == market:
            print(f"{r['row'][:55]:55s} " + " ".join(f"{str(r[c]):>9}" for c in PERIOD_COLS))
