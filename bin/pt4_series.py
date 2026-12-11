#!/usr/bin/env python3
"""PT4 data series: Y (10-year real yield), D (primary deficit), F (defence), C (data-centre construction), E (information
processing equipment + software), GDP. Python 3 standard library plus openpyxl (in requirements.txt).

  python3 bin/pt4_series.py              # fetch every source (the only network step), then build
  python3 bin/pt4_series.py --offline    # build from the saved raw files named in data/pt4/raw_manifest.csv; no network
  python3 bin/pt4_series.py --self-test  # synthetic checks only; no network, no files read

This script builds series and the pre-registered "rising rule" flags. It applies no verdict rule and compares nothing with
a threshold after 2019 (Step 0 reports 2015-2019 figures only).

DATA ACCESS. Keyless public files only; GET only; one request at a time, at least 3 s apart; redirects are NOT followed; the
CLAUDE.md non-SEC User-Agent (no name, no address). Any answer other than HTTP 200 with a plausible body ends the run and is
written to data/pt4/fetch_refusals.csv and data/pt4/raw/STOP (while STOP exists nothing is fetched; a person deletes it).
No retry. Hosts: home.treasury.gov, api.fiscaldata.treasury.gov, fiscaldata.treasury.gov, www.census.gov, apps.bea.gov.

ACCOUNTING-MONTH MAPPING (D and F). Every Fiscal Data MTS row carries record_calendar_year and record_calendar_month. The
accounting month of a row is (record_calendar_year, record_calendar_month); record_date is never used to date a value. The
build also reports how often record_date falls in a different month from the accounting month (see data/pt4/mts_checks.csv).
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "pt4")
RAW = os.path.join(DATA, "raw")
MANIFEST = os.path.join(DATA, "raw_manifest.csv")
REFUSALS = os.path.join(DATA, "fetch_refusals.csv")
STOP = os.path.join(RAW, "STOP")

UA = "Mozilla/5.0 (compatible; ThirdDerivativeResearch/1.0; non-commercial research)"
SPACING_S = 3.0
TIMEOUT = 180
Y_START = "2015-01-01"
MTS_START = "2013-01-01"           # "use data from 2013 onward for lags"
OUT_MONTH_START = "2013-01"
OUT_QUARTER_START = "2015Q1"

TR_HOME = "https://home.treasury.gov"
RY_FMT = (TR_HOME + "/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{y}/all"
          "?type=daily_treasury_real_yield_curve&field_tdr_date_value={y}&page&_format=csv")
RY_ARCHIVE = TR_HOME + "/system/files/276/par-real-yield-curve-rates-2003-2023.csv"
RY_HTML = (TR_HOME + "/resource-center/data-chart-center/interest-rates/TextView"
           "?type=daily_treasury_real_yield_curve&field_tdr_date_value_month=201908")
FD = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/mts/{t}"
FD_Q = "?filter=record_date:gte:" + MTS_START + "&sort=record_date&page[number]={n}&page[size]=10000"
MTS_PDF = "https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_{ym}.pdf"
C30 = "https://www.census.gov/construction/c30/"
BEA = "https://apps.bea.gov/national/Release/"
MTS_PDF_MONTHS = ("202610", "201903")

BEA_NEED = {  # series code -> (label, expected "TableId:LineNo" in SeriesRegister)
    "Y034RC": ("Information processing equipment, current dollars", "T50305:10"),
    "B985RC": ("Software, current dollars", "T50305:17"),
    "Y034RX": ("Information processing equipment, chained dollars", "T50306:10"),
    "B985RX": ("Software, chained dollars", "T50306:17"),
    "A191RC": ("Gross domestic product, current dollars", "T10105:1"),
    "Y033RC": ("Nonresidential equipment (memo), current dollars", "T50305:9"),
    "A824RC": ("National defense consumption expenditures and gross investment (memo)", "T31105:1"),
    "A679RC": ("Information processing equipment and software, as published (cross-check)", "T50305:31"),
}


# ------------------------------------------------------------------------------------------------ exact arithmetic
def fmt(x, places):
    """Fraction -> decimal string, rounded half-even, no negative zero. None -> ''."""
    if x is None:
        return ""
    i = round(Fraction(x) * 10 ** places)
    s = str(abs(i)).rjust(places + 1, "0")
    s = s[:-places] + "." + s[-places:] if places else s
    return ("-" if i < 0 else "") + s


def parse_num(s):
    s = s.strip().replace(",", "")
    return Fraction(s) if s not in ("", "NA", "N/A", "null") else None


def trailing_sum(series, month, n):
    """Sum of the n months ending at `month` ('YYYY-MM'); None unless all n are present."""
    tot, m = Fraction(0), month
    for _ in range(n):
        v = series.get(m)
        if v is None:
            return None
        tot += v
        m = add_months(m, -1)
    return tot


def add_months(m, k):
    y, mo = int(m[:4]), int(m[5:7])
    t = y * 12 + (mo - 1) + k
    return "%04d-%02d" % (t // 12, t % 12 + 1)


def add_quarters(q, k):
    y, qq = int(q[:4]), int(q[5])
    t = y * 4 + (qq - 1) + k
    return "%04dQ%d" % (t // 4, t % 4 + 1)


def yoy_pct(cur, prev):
    """Percent change, 100*(cur-prev)/|prev|; None when either is missing or prev is zero."""
    if cur is None or prev is None or prev == 0:
        return None
    return Fraction(100) * (Fraction(cur) - Fraction(prev)) / abs(Fraction(prev))


def flag(pct):
    """THE RISING RULE: RISING if >= +1.0; FALLING if <= -1.0; FLAT strictly between. Exact (Fraction), never rounded."""
    if pct is None:
        return ""
    pct = Fraction(pct)
    if pct >= 1:
        return "RISING"
    if pct <= -1:
        return "FALLING"
    return "FLAT"


def accounting_month(row):
    """Accounting month of an MTS Fiscal Data row: the record_calendar_* fields, never record_date."""
    return "%04d-%02d" % (int(row["record_calendar_year"]), int(row["record_calendar_month"]))


def month_quarter(m):
    return "%sQ%d" % (m[:4], (int(m[5:7]) - 1) // 3 + 1)


def quarter_months(q):
    y, qq = q[:4], int(q[5])
    return ["%s-%02d" % (y, 3 * qq - 2 + i) for i in range(3)]


# ------------------------------------------------------------------------------------------------ fetch
class Stop(Exception):
    pass


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


_last = [0.0]


def refuse(url, status, body):
    os.makedirs(RAW, exist_ok=True)
    new = not os.path.exists(REFUSALS)
    with open(REFUSALS, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["utc_time", "url", "status", "body_head"])
        w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), url, status,
                    body[:200].decode("utf-8", "replace").replace("\n", " ").replace("\r", " ")])
    with open(STOP, "w") as f:
        f.write("status %s for %s\n" % (status, url))
    raise Stop("%s for %s (STOP written)" % (status, url))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def http_get(url):
    if os.path.exists(STOP):
        raise Stop("STOP file present: " + STOP)
    wait = SPACING_S - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    try:
        with opener.open(req, timeout=TIMEOUT) as r:
            status, body = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, body = e.code, (e.read() or b"")
    except (urllib.error.URLError, OSError) as e:
        status, body = 0, repr(e).encode()
    head = body[:20000].lower()
    if status != 200 or b"access denied" in head or b"captcha" in head or b"blocked due to security" in head:
        refuse(url, status, body)
    return body


def sources(today):
    """(key, url, extension) for every file the build reads, plus the spot-check documents."""
    out = [("ry_%d" % y, RY_FMT.format(y=y), "csv") for y in range(int(Y_START[:4]), int(today[:4]) + 1)]
    out.append(("ry_archive_2003_2023", RY_ARCHIVE, "csv"))
    out.append(("mts_table_9_p1", FD.format(t="mts_table_9") + FD_Q.format(n=1), "json"))   # more pages added by fetch()
    out.append(("mts_table_3_p1", FD.format(t="mts_table_3") + FD_Q.format(n=1), "json"))
    out += [("c30_nsa", C30 + "xlsx/privtime.xlsx", "xlsx"), ("c30_sa", C30 + "xlsx/privsatime.xlsx", "xlsx"),
            ("c30_release_pdf", C30 + "pdf/release.pdf", "pdf"), ("c30_private_sa_table", C30 + "xlsx/privsa.xlsx", "xlsx")]
    out += [("bea_nipa_q", BEA + "TXT/NipaDataQ.txt", "txt"), ("bea_series_register", BEA + "TXT/SeriesRegister.txt", "txt"),
            ("bea_tables_register", BEA + "TXT/TablesRegister.txt", "txt"),
            ("bea_section5_xlsx", BEA + "XLS/Survey/Section5All_xls.xlsx", "xlsx"),
            ("bea_section1_xlsx", BEA + "XLS/Survey/Section1All_xls.xlsx", "xlsx")]
    out += [("mts_pdf_" + ym, MTS_PDF.format(ym=ym), "pdf") for ym in MTS_PDF_MONTHS]
    out.append(("ry_html_2019_08", RY_HTML, "html"))
    return out


def read_manifest():
    if not os.path.exists(MANIFEST):
        return []
    with open(MANIFEST, newline="") as f:
        return list(csv.DictReader(f))


def append_manifest(row):
    os.makedirs(DATA, exist_ok=True)
    new = not os.path.exists(MANIFEST)
    with open(MANIFEST, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["key", "url", "fetch_date", "file", "sha256", "bytes"])
        w.writerow(row)


def fetch_one(key, url, ext, today):
    for r in read_manifest():
        if r["key"] == key and r["fetch_date"] == today:
            return json.loads(open(os.path.join(RAW, r["file"]), "rb").read()) if ext == "json" else None
    body = http_get(url)
    name = "%s_%s.%s" % (key, today, ext)
    os.makedirs(RAW, exist_ok=True)
    with open(os.path.join(RAW, name), "wb") as f:
        f.write(body)
    append_manifest([key, url, today, name, sha256_bytes(body), len(body)])
    print("fetched %-26s %10d bytes  %s" % (key, len(body), url[:100]), flush=True)
    return json.loads(body) if ext == "json" else None


def fetch_all():
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    for key, url, ext in sources(today):
        meta = fetch_one(key, url, ext, today)
        if key.startswith("mts_table_") and key.endswith("_p1"):
            tab = key[:-3]
            pages = int(meta["meta"]["total-pages"])
            for n in range(2, pages + 1):
                fetch_one("%s_p%d" % (tab, n), FD.format(t=tab) + FD_Q.format(n=n), "json", today)
    return today


# ------------------------------------------------------------------------------------------------ load raw
def manifest_files():
    """Latest manifest row per key; verifies sha256 and size of every file."""
    latest = {}
    for r in read_manifest():
        if r["key"] not in latest or r["fetch_date"] >= latest[r["key"]]["fetch_date"]:
            latest[r["key"]] = r
    for r in latest.values():
        b = read_raw_file(r["file"])
        if sha256_bytes(b) != r["sha256"] or len(b) != int(r["bytes"]):
            raise SystemExit("raw file does not match its manifest row: " + r["file"])
    return latest


def read_raw_file(name):
    """The raw file as fetched. A file over 20 MB is stored gzipped in git (name + '.gz'); the manifest's sha256 and size
    are of the uncompressed bytes, so the check is unchanged."""
    path = os.path.join(RAW, name)
    if not os.path.exists(path) and os.path.exists(path + ".gz"):
        import gzip
        return gzip.open(path + ".gz", "rb").read()
    return open(path, "rb").read()


def raw_bytes(man, key):
    return read_raw_file(man[key]["file"])


def raw_path(man, key):
    return os.path.join(RAW, man[key]["file"])


def fd_rows(man, tab):
    rows, n = [], 1
    while ("%s_p%d" % (tab, n)) in man:
        d = json.loads(raw_bytes(man, "%s_p%d" % (tab, n)))
        rows += d["data"]
        n += 1
    return rows


# ------------------------------------------------------------------------------------------------ parsers
def parse_treasury_csv(text, col="10 YR"):
    """-> ({iso date: Fraction}, n_blank). Header may quote column names."""
    rd = csv.reader(io.StringIO(text))
    hdr = [h.strip() for h in next(rd)]
    ci = hdr.index(col)
    out, blank = {}, 0
    for r in rd:
        if not r or not r[0].strip():
            continue
        m, d, y = r[0].strip().split("/")
        y = int(y)
        y = (2000 + y if y < 70 else 1900 + y) if y < 100 else y     # the 2003-2023 archive file uses two-digit years
        iso = "%04d-%02d-%02d" % (y, int(m), int(d))
        v = parse_num(r[ci]) if len(r) > ci else None
        if v is None:
            blank += 1
            continue
        if iso in out:
            raise SystemExit("duplicate date in Treasury file: " + iso)
        out[iso] = v
    return out, blank


def month_avgs(daily, start="0000-00-00"):
    """-> {month: (mean Fraction, n_days, last_day)} from {iso: value}; months from `start`."""
    by = {}
    for d in sorted(daily):
        if d >= start:
            by.setdefault(d[:7], []).append((d, daily[d]))
    return {m: (sum(v for _, v in xs) / len(xs), len(xs), xs[-1][0]) for m, xs in by.items()}


def mts_series(rows, desc, table):
    """{accounting month: dollars} for the one row per month whose classification_desc equals `desc`.
    Also returns diagnostics. Dated by record_calendar_year/month, never by record_date."""
    out, fytd, diag = {}, {}, {"n_rows": 0, "date_month_differs": 0, "date_not_month_end": 0, "fy_wrong": 0}
    for r in rows:
        if r["classification_desc"].strip() != desc:
            continue
        m = accounting_month(r)
        if m in out:
            raise SystemExit("two rows for %s %s" % (desc, m))
        v = parse_num(r["current_month_rcpt_outly_amt"])
        out[m] = v
        fytd[m] = parse_num(r["current_fytd_rcpt_outly_amt"])
        diag["n_rows"] += 1
        if r["record_date"][:7] != m:
            diag["date_month_differs"] += 1
        d = dt.date.fromisoformat(r["record_date"])
        if (d + dt.timedelta(days=1)).month == d.month:
            diag["date_not_month_end"] += 1
        fy = int(m[:4]) + (1 if int(m[5:]) >= 10 else 0)
        if int(r["record_fiscal_year"]) != fy:
            diag["fy_wrong"] += 1
    return out, fytd, diag


def mts_fytd_check(month, fytd):
    """current_fytd(m) - current_fytd(m-1) against current_month(m); October: FYTD itself. -> (n, n_over_1m, max_abs)"""
    n = over = 0
    mx = Fraction(0)
    for m, v in month.items():
        if v is None or fytd.get(m) is None:
            continue
        prev = fytd.get(add_months(m, -1)) if int(m[5:]) != 10 else Fraction(0)
        if prev is None:
            continue
        diff = abs((fytd[m] - prev) - v)
        n += 1
        mx = max(mx, diff)
        if diff > 1_000_000:
            over += 1
    return n, over, mx


MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def parse_c30(path):
    """-> ({month: Fraction $ million}, {month: status 'p'/'r'/''}, header text) for the 'Data center' column."""
    import openpyxl
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    hi = next(i for i, r in enumerate(rows) if r[0] and str(r[0]).strip() == "Date")
    ci = next(i for i, h in enumerate(rows[hi]) if h and str(h).strip() == "Data center")
    out, st = {}, {}
    for r in rows[hi + 1:]:
        mm = re.fullmatch(r"([A-Z][a-z]{2})-(\d\d)([pr]?)", str(r[0]).strip()) if r[0] else None
        if not mm:
            break
        yy = int(mm.group(2))
        y = 1900 + yy if yy >= 80 else 2000 + yy
        m = "%04d-%02d" % (y, MON[mm.group(1)])
        v = r[ci]
        if isinstance(v, (int, float)):
            out[m] = Fraction(v)
            st[m] = mm.group(3)
    return out, st, str(rows[0][0])


def parse_bea(man):
    """-> {code: {quarter: Fraction $ million}}; also checks SeriesRegister placement of each code."""
    need = set(BEA_NEED)
    out = {c: {} for c in need}
    rd = csv.reader(io.StringIO(raw_bytes(man, "bea_nipa_q").decode("utf-8")))
    next(rd)
    for r in rd:
        if r and r[0] in need:
            out[r[0]][r[1]] = Fraction(r[2].replace(",", ""))
    reg = {}
    rr = csv.reader(io.StringIO(raw_bytes(man, "bea_series_register").decode("utf-8")))
    next(rr)
    for r in rr:
        if r and r[0] in need:
            reg[r[0]] = (r[1], r[2], r[5])
    for c, (_, exp) in BEA_NEED.items():
        if c not in reg or exp not in reg[c][2].split("|"):
            raise SystemExit("SeriesRegister does not place %s at %s" % (c, exp))
    return out, reg


# ------------------------------------------------------------------------------------------------ build
def write_csv(path, header_comments, columns, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        for c in header_comments:
            f.write("# " + c + "\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns)
        w.writerows(rows)


def bn(x, places=3):
    return fmt(None if x is None else x / 10 ** 9, places)


def mn_to_bn(x, places=3):
    return fmt(None if x is None else x / 1000, places)


def build(man):
    rd = {}
    # ---------------- Y
    daily, blanks, files = {}, 0, []
    for key in sorted(k for k in man if re.fullmatch(r"ry_\d{4}", k)):
        d, b = parse_treasury_csv(raw_bytes(man, key).decode("utf-8-sig"))
        blanks += b
        files.append(man[key]["file"])
        for k, v in d.items():
            if k in daily:
                raise SystemExit("date in two yearly files: " + k)
            daily[k] = v
    daily = {k: v for k, v in daily.items() if k >= Y_START}
    arch, _ = parse_treasury_csv(raw_bytes(man, "ry_archive_2003_2023").decode("utf-8-sig"))
    ymon = month_avgs(daily)
    last_daily = max(daily)

    # ---------------- Step 0 (2015-01-01 .. 2019-12-31 only)
    w = {k: v for k, v in daily.items() if "2015-01-01" <= k <= "2019-12-31"}
    lo, hi = min(w.values()), max(w.values())
    lo_d = [k for k in sorted(w) if w[k] == lo]
    hi_d = [k for k in sorted(w) if w[k] == hi]
    hm_months = {m: ymon[m][0] for m in ymon if "2015-01" <= m <= "2019-12"}
    hm = max(hm_months.values())
    hm_m = [m for m in sorted(hm_months) if hm_months[m] == hm]
    arch_w = {k: v for k, v in arch.items() if "2015-01-01" <= k <= "2019-12-31"}
    mism = [k for k in sorted(set(w) | set(arch_w)) if w.get(k) != arch_w.get(k)]
    step0 = [
        ["daily_min_10y_real_yield_pct", fmt(lo, 2), ";".join(lo_d), "n=%d daily values 2015-01-01..2019-12-31" % len(w)],
        ["daily_max_10y_real_yield_pct", fmt(hi, 2), ";".join(hi_d), "n=%d daily values 2015-01-01..2019-12-31" % len(w)],
        ["daily_day_count", str(len(w)), "2015-01-01..2019-12-31", "days with a published 10 YR value; blank/N/A cells skipped: %d (all years)" % blanks],
        ["H_m_highest_monthly_average_pct", fmt(hm, 4), ";".join(hm_m),
         "mean of that month's daily values (%s days); months Jan 2015..Dec 2019 (n=%d months)" % (ymon[hm_m[0]][1], len(hm_months))],
        ["files_used", "5", ";".join(f for f in files if re.match(r"ry_(2015|2016|2017|2018|2019)_", f)), "Treasury per-year CSV, daily_treasury_real_yield_curve, column '10 YR'"],
        ["crosscheck_archive_2003_2023_mismatching_days_2015_2019", str(len(mism)), ";".join(mism[:20]),
         "par-real-yield-curve-rates-2003-2023.csv (%s) against the per-year files, same window; union of dates n=%d"
         % (man["ry_archive_2003_2023"]["file"], len(set(w) | set(arch_w)))],
        ["earlier_audit_expected", "min -0.09 (2019-08-29); max 1.17 (2018-11-08); n 1250", "",
         "match: min %s, max %s, n %s" % (fmt(lo, 2) == "-0.09" and lo_d == ["2019-08-29"], fmt(hi, 2) == "1.17" and hi_d == ["2018-11-08"], len(w) == 1250)],
    ]

    # ---------------- D, F
    t3 = fd_rows(man, "mts_table_3")
    t9 = fd_rows(man, "mts_table_9")
    deficit_neg, fy3, dg3 = mts_series(t3, "Surplus (+) or Deficit (-)", 3)
    receipts, _, _ = mts_series(t3, "Total Receipts", 3)
    outlays3, _, _ = mts_series(t3, "Total Outlays", 3)
    netint, fy9n, dg9n = mts_series(t9, "Net Interest", 9)
    defence, fy9d, dg9d = mts_series(t9, "National Defense", 9)
    months = sorted(deficit_neg)
    if not months or sorted(netint) != months or sorted(defence) != months:
        raise SystemExit("MTS month sets differ between the three series")
    for i, m in enumerate(months):
        if m != add_months(months[0], i):
            raise SystemExit("MTS gap before " + m)
    ident = max(abs(receipts[m] - outlays3[m] - deficit_neg[m]) for m in months)
    pdef = {m: -deficit_neg[m] - netint[m] for m in months}      # primary deficit, deficit positive, dollars
    mts_checks = []
    for name, dg, mon, fy in (("T3 surplus/deficit", dg3, deficit_neg, fy3), ("T9 net interest", dg9n, netint, fy9n),
                              ("T9 national defense", dg9d, defence, fy9d)):
        n, over, mx = mts_fytd_check(mon, fy)
        mts_checks.append([name + ": rows", str(dg["n_rows"]), "", ""])
        mts_checks.append([name + ": record_date month differs from accounting month", str(dg["date_month_differs"]), str(dg["n_rows"]), ""])
        mts_checks.append([name + ": record_date is not a month end", str(dg["date_not_month_end"]), str(dg["n_rows"]), ""])
        mts_checks.append([name + ": record_fiscal_year inconsistent with accounting month", str(dg["fy_wrong"]), str(dg["n_rows"]), ""])
        mts_checks.append([name + ": FYTD(m)-FYTD(m-1) differs from current-month by more than $1m (diagnostic; later statements revise earlier months)", str(over), str(n),
                           "max abs difference $%s" % fmt(mx, 2)])
    mts_checks.append(["T3 identity: |total receipts - total outlays - (surplus/deficit)|, max over months", fmt(ident, 2), str(len(months)), "dollars"])

    D12 = {m: trailing_sum(pdef, m, 12) for m in months}
    F12 = {m: trailing_sum(defence, m, 12) for m in months}
    nonpos_base = sum(1 for m in months if D12.get(add_months(m, -12)) is not None and D12[add_months(m, -12)] <= 0)
    mts_checks.append(["D trailing-12 base (12 months earlier) not positive", str(nonpos_base), str(len(months)), "yoy uses |base|"])

    # ---------------- C
    cn, cn_st, cn_title = parse_c30(raw_path(man, "c30_nsa"))
    cs, cs_st, cs_title = parse_c30(raw_path(man, "c30_sa"))
    c_first = min(cn)
    if min(cs) != c_first or set(cn) != set(cs):
        raise SystemExit("C30 NSA and SA data-centre months differ")

    # ---------------- E, GDP
    bea, reg = parse_bea(man)
    qs = sorted(bea["Y034RC"])
    E = {q: bea["Y034RC"][q] + bea["B985RC"][q] for q in qs if q in bea["B985RC"]}
    pub_gap = max(abs(E[q] - bea["A679RC"][q]) for q in E)

    # ---------------- monthly table
    all_months = []
    m = OUT_MONTH_START
    last_month = max(max(months), max(cn), max(ymon))
    while m <= last_month:
        all_months.append(m)
        m = add_months(m, 1)
    mrows, mrec = [], {}
    for m in all_months:
        ya = ymon.get(m)
        partial = ""
        if ya:
            eom = dt.date(int(m[:4]) + (int(m[5:]) == 12), int(m[5:]) % 12 + 1, 1) - dt.timedelta(days=1)
            while eom.weekday() > 4:
                eom -= dt.timedelta(days=1)
            partial = "1" if (m == last_daily[:7] and last_daily < eom.isoformat()) else "0"
        d, d0 = D12.get(m), D12.get(add_months(m, -12))
        f, f0 = F12.get(m), F12.get(add_months(m, -12))
        c3 = trailing_sum(cn, m, 3)
        c30 = trailing_sum(cn, add_months(m, -12), 3)
        dy, fy_, cy = yoy_pct(d, d0), yoy_pct(f, f0), yoy_pct(c3, c30)
        rec = dict(y=ya[0] if ya else None, ydays=ya[1] if ya else None, ypart=partial, D=d, Dy=dy, F=f, Fy=fy_,
                   cn=cn.get(m), cs=cs.get(m), cy=cy, cst=cn_st.get(m, ""))
        mrec[m] = rec
        mrows.append([m, fmt(rec["y"], 4), "" if ya is None else ya[1], partial, bn(d), fmt(dy, 3), flag(dy), bn(f), fmt(fy_, 3), flag(fy_),
                      "" if rec["cn"] is None else fmt(rec["cn"], 0), "" if rec["cs"] is None else fmt(rec["cs"], 0),
                      fmt(cy, 3), flag(cy), "", rec["cst"]])

    # ---------------- quarterly table
    q_first, q_last = OUT_QUARTER_START, max(max(E), month_quarter(last_month))
    qrows, qrec = [], {}
    q = q_first
    while q <= q_last:
        ms = quarter_months(q)
        ys = [ymon[x][0] if x in ymon else None for x in ms]
        yq = sum(ys) / 3 if all(v is not None for v in ys) else None
        ypart = "" if yq is None else ("1" if any(mrec[x]["ypart"] == "1" for x in ms if x in mrec) else "0")
        lm = ms[2]
        r = mrec.get(lm, {})
        e = E.get(q)
        e0 = E.get(add_quarters(q, -4))
        ey = yoy_pct(e, e0)
        ip, sw = bea["Y034RC"].get(q), bea["B985RC"].get(q)
        ipr, swr = bea["Y034RX"].get(q), bea["B985RX"].get(q)
        ipry = yoy_pct(ipr, bea["Y034RX"].get(add_quarters(q, -4)))
        swry = yoy_pct(swr, bea["B985RX"].get(add_quarters(q, -4)))
        g = bea["A191RC"].get(q)
        g4 = [bea["A191RC"].get(add_quarters(q, -i)) for i in range(4)]
        gmean = sum(g4) / 4 if all(v is not None for v in g4) else None
        dshare = None
        if r.get("D") is not None and gmean is not None:
            dshare = Fraction(100) * (r["D"] / 10 ** 9) / (gmean / 1000)
        qrec[q] = dict(E=e, Ey=ey)
        fell = lambda p: "" if p is None else ("1" if p < 0 else "0")
        qrows.append([q, fmt(yq, 4), ypart, bn(r.get("D")), fmt(r.get("Dy"), 3), flag(r.get("Dy")), bn(r.get("F")), fmt(r.get("Fy"), 3),
                      flag(r.get("Fy")), "" if r.get("cn") is None else fmt(r["cn"], 0), "" if r.get("cs") is None else fmt(r["cs"], 0),
                      fmt(r.get("cy"), 3), flag(r.get("cy")), "",
                      mn_to_bn(ip), mn_to_bn(sw), mn_to_bn(e), fmt(ey, 3), flag(ey),
                      mn_to_bn(ipr), fmt(ipry, 3), fell(ipry), mn_to_bn(swr), fmt(swry, 3), fell(swry),
                      mn_to_bn(g), mn_to_bn(gmean), fmt(dshare, 3),
                      mn_to_bn(bea["Y033RC"].get(q)), mn_to_bn(bea["A824RC"].get(q))])
        q = add_quarters(q, 1)

    # ---------------- coverage
    def span(vals):
        ks = sorted(k for k, v in vals.items() if v is not None)
        return ks[0], ks[-1]
    ym = {m: v[0] for m, v in ymon.items()}
    cov = [["Y_daily_10y_real_yield", min(daily), max(daily), "daily; %d days from %s" % (len(daily), Y_START)],
           ["Y_monthly_average", *span(ym), "last month %s: %d daily values%s" % (max(ym), ymon[max(ym)][1], " (partial month)" if mrec[max(ym)]["ypart"] == "1" else "")],
           ["D_primary_deficit_monthly", *span(pdef), "accounting months; Fiscal Data MTS tables 3 and 9 hold nothing before this month (asked from %s)" % MTS_START],
           ["D_trailing12", *span({m: v for m, v in D12.items() if v is not None}), ""],
           ["F_defence_trailing12", *span({m: v for m, v in F12.items() if v is not None}), ""],
           ["C_data_center_NSA_monthly", *span(cn), "status of last month: %s" % (cn_st[max(cn)] or "final")],
           ["C_data_center_SAAR_monthly", *span(cs), ""],
           ["E_ip_equipment_plus_software_quarterly", *span(E), "BEA NipaDataQ vintage %s" % man["bea_nipa_q"]["fetch_date"]],
           ["GDP_nominal_quarterly", *span(bea["A191RC"]), ""]]
    ok_m = [m for m in all_months if mrec[m]["y"] is not None and mrec[m]["D"] is not None and mrec[m]["cn"] is not None and mrec[m]["F"] is not None]
    ok_q = [q for q in sorted(qrec) if q >= q_first and qrec[q]["E"] is not None
            and any(r[0] == q and r[1] != "" and r[3] != "" and r[9] != "" and r[6] != "" for r in qrows)]
    cov.append(["ALL_monthly_Y_D_C_F_latest_common_month", "", ok_m[-1], "Y monthly average, D trailing-12, F trailing-12, C NSA all present"
                + ("; Y month is partial" if mrec[ok_m[-1]]["ypart"] == "1" else "")])
    cov.append(["ALL_quarterly_Y_D_C_E_F_latest_common_quarter", "", ok_q[-1], "Y quarter mean, D/F/C at the last month, E all present"])

    # ---------------- write
    ret = {k: v["fetch_date"] for k, v in man.items()}
    src = ("source: US Department of the Treasury, par real yield curve rates (home.treasury.gov), retrieved %s; Fiscal Data, Monthly Treasury "
           "Statement tables 3 and 9 (api.fiscaldata.treasury.gov), retrieved %s; US Census Bureau, Construction Spending C30, private, data center "
           "(www.census.gov/construction/c30), retrieved %s; US Bureau of Economic Analysis, NIPA flat files NipaDataQ/SeriesRegister (apps.bea.gov), retrieved %s"
           % (ret["ry_2015"], ret["mts_table_9_p1"], ret["c30_nsa"], ret["bea_nipa_q"]))
    mcols = ["month", "y_10y_real_avg_pct", "y_days", "y_partial_month", "d_primary_deficit_t12_bn", "d_yoy_pct", "d_flag",
             "f_defence_t12_bn", "f_yoy_pct", "f_flag", "c_dc_nsa_musd", "c_dc_saar_musd", "c_3m_nsa_yoy_pct", "c_flag", "c_real_yoy_pct",
             "c_latest_status"]
    mc = [src, "PT4 monthly series, %s onward. Y = mean of that month's daily 10-year par real yield (percent); y_days = number of daily values; y_partial_month = 1 when the "
          "last daily value is before the month's last weekday. Y begins %s." % (OUT_MONTH_START, Y_START),
          "D = trailing 12-month sum of (unified deficit, deficit positive, minus Net Interest outlays), $ billion, by ACCOUNTING month (record_calendar_year/month; never record_date). "
          "F = trailing 12-month sum of National Defense (function 050) monthly outlays, $ billion, same dating. yoy = trailing-12 against trailing-12 twelve months earlier, percent.",
          "C = Census C30 private construction, Data center, nominal $ million: NSA monthly value and seasonally adjusted annual rate. c_3m_nsa_yoy_pct = sum of the latest three NSA months "
          "against the same three months a year earlier. c_real_yoy_pct is empty by construction: Census publishes no constant-dollar data-centre series. c_latest_status: p preliminary, r revised, blank final.",
          "FLAG (the rising rule): RISING if change >= +1.0 percent; FLAT if strictly between -1.0 and +1.0; FALLING if <= -1.0. Computed on the exact unrounded change; the printed percent is rounded to 3 decimals."]
    write_csv(os.path.join(DATA, "monthly.csv"), mc, mcols, mrows)
    qcols = ["quarter", "y_10y_real_qmean_pct", "y_q_partial", "d_t12_bn_at_last_month", "d_yoy_pct", "d_flag", "f_t12_bn_at_last_month", "f_yoy_pct", "f_flag",
             "c_dc_nsa_musd_last_month", "c_dc_saar_musd_last_month", "c_3m_nsa_yoy_pct", "c_flag", "c_real_yoy_pct",
             "e_ip_equipment_bn_saar", "e_software_bn_saar", "e_sum_bn_saar", "e_sum_yoy_pct", "e_flag",
             "e_ip_equipment_chained_bn", "e_ip_equipment_chained_yoy_pct", "e_ip_equipment_real_fell", "e_software_chained_bn",
             "e_software_chained_yoy_pct", "e_software_real_fell", "gdp_nominal_saar_bn", "gdp_mean_latest_4q_bn", "d_share_of_gdp_pct",
             "memo_nonres_equipment_bn_saar", "memo_natl_defense_cons_inv_bn_saar"]
    qc = [src, "PT4 quarterly series from %s. Y = mean of the quarter's three monthly averages (blank unless all three months exist; y_q_partial = 1 if any of them is a partial month)." % OUT_QUARTER_START,
          "D, F and C columns are the monthly.csv values at the quarter's LAST month (blank when that month is not yet published). E is quarterly only and is never copied onto months.",
          "E = BEA Table 5.3.5 (nominal, SAAR, $ billion): Information processing equipment (line 10, Y034RC) + Software (line 17, B985RC); e_sum_yoy_pct = quarter against the same quarter a year earlier, "
          "flagged by the rising rule. REAL: chained-dollar values from Table 5.3.6 (line 10 Y034RX, line 17 B985RX) are reported SEPARATELY and are NEVER ADDED (chained dollars are not additive). "
          "e_*_real_fell = 1 when that component's chained-dollar value is below the same quarter a year earlier (change < 0), else 0.",
          "GDP = Table 1.1.5 line 1 (A191RC), nominal SAAR. d_share_of_gdp_pct = D trailing-12 at the quarter's last month / mean of the latest four quarters (this one and the three before) of SAAR GDP, percent.",
          "memo_* columns are reported only: Table 5.3.5 line 9 total nonresidential equipment (Y033RC); Table 3.11.5 line 1 national defense consumption expenditures and gross investment (A824RC). Not used in any computation."]
    write_csv(os.path.join(DATA, "quarterly.csv"), qc, qcols, qrows)
    write_csv(os.path.join(DATA, "step0.csv"), [src, "Step 0: 10-year real yield, 2015-01-01 to 2019-12-31 only. Monthly average = mean of the month's daily values; H_m is the highest monthly average in the window."],
              ["item", "value", "date_or_month", "note"], step0)
    write_csv(os.path.join(DATA, "coverage.csv"), [src, "Coverage at build time. 'Latest common' rows use the definitions in the note column."],
              ["series", "first_period", "last_period", "note"], cov)
    write_csv(os.path.join(DATA, "mts_checks.csv"), [src, "Accounting-month mapping and internal consistency checks on the Fiscal Data MTS rows (fetched from %s)." % MTS_START],
              ["check", "count_or_value", "out_of", "note"], mts_checks)
    reg_rows = [[c, BEA_NEED[c][0], BEA_NEED[c][1], reg[c][0], reg[c][1], "$ million, SAAR" if c != "Y034RX" and c != "B985RX" else "chained $ million, SAAR",
                 min(bea[c]), max(bea[c])] for c in BEA_NEED]
    reg_rows.append(["A679RC_check", "max abs (published A679RC minus (Y034RC + B985RC)) over all quarters", "", "", "", "$ million: %s" % fmt(pub_gap, 3), "", ""])
    write_csv(os.path.join(DATA, "bea_series_used.csv"), [src, "BEA series codes and Table:Line placement checked against SeriesRegister.txt at build time."],
              ["series_code", "role", "table_line", "register_label", "register_metric", "unit", "first_quarter", "last_quarter"], reg_rows)
    print("built: monthly %d rows, quarterly %d rows; latest common month %s, quarter %s" % (len(mrows), len(qrows), ok_m[-1], ok_q[-1]))
    return dict(step0=step0, cov=cov, mts=mts_checks, cn_first=c_first, cn_title=cn_title, cs_title=cs_title)


# ------------------------------------------------------------------------------------------------ self test
def self_test():
    n = [0]

    def eq(got, want, what):
        n[0] += 1
        if got != want:
            raise AssertionError("SELF-TEST FAIL: %s: got %r want %r" % (what, got, want))
        print("  ok  %s" % what)

    # trailing sum (12 months, then a hole)
    s = {add_months("2020-01", i): Fraction(i + 1) for i in range(24)}
    eq(trailing_sum(s, "2020-12", 12), Fraction(78), "trailing-12 of 1..12 = 78")
    eq(trailing_sum(s, "2021-12", 12), Fraction(24 * 25 // 2 - 78), "trailing-12 of 13..24 = 222")
    eq(trailing_sum(s, "2020-11", 12), None, "trailing-12 needs 12 months (only 11 present)")
    del s["2020-06"]
    eq(trailing_sum(s, "2021-03", 12), None, "trailing-12 over a hole is missing, not a short sum")
    # 3-month yoy
    c = {add_months("2020-01", i): Fraction(10) for i in range(12)}
    c.update({add_months("2021-01", i): Fraction(11) for i in range(12)})
    eq(yoy_pct(trailing_sum(c, "2021-06", 3), trailing_sum(c, "2020-06", 3)), Fraction(10), "3-month yoy, 33 vs 30 = +10 percent")
    c["2021-06"] = Fraction(19)
    eq(trailing_sum(c, "2021-06", 3), Fraction(41), "3-month sum uses months 04,05,06")
    eq(yoy_pct(Fraction(41), Fraction(30)), Fraction(100) * 11 / 30, "3-month yoy, 41 vs 30")
    # flag boundaries
    eq(flag(yoy_pct(Fraction(101), Fraction(100))), "RISING", "exactly +1.0 is RISING")
    eq(flag(yoy_pct(Fraction(99), Fraction(100))), "FALLING", "exactly -1.0 is FALLING")
    eq(flag(yoy_pct(Fraction("100.999"), Fraction(100))), "FLAT", "+0.999 is FLAT")
    eq(flag(yoy_pct(Fraction("99.001"), Fraction(100))), "FLAT", "-0.999 is FLAT")
    eq(flag(yoy_pct(Fraction("101.001"), Fraction(100))), "RISING", "+1.001 is RISING")
    eq(flag(yoy_pct(Fraction("98.999"), Fraction(100))), "FALLING", "-1.001 is FALLING")
    eq(flag(Fraction(0)), "FLAT", "0.0 is FLAT")
    eq(flag(None), "", "missing is blank")
    eq(flag(Fraction("0.99999999999999999999")), "FLAT", "no rounding up of 0.99999999999999999999")
    # accounting-month mapping on fixture rows
    row = {"record_date": "2026-10-31", "record_calendar_year": "2026", "record_calendar_month": "10", "record_fiscal_year": "2027"}
    eq(accounting_month(row), "2026-10", "fixture row: record_date 2026-10-31 -> accounting month 2026-10")
    row2 = {"record_date": "2026-11-12", "record_calendar_year": "2026", "record_calendar_month": "10", "record_fiscal_year": "2027"}
    eq(accounting_month(row2), "2026-10", "fixture row dated by a publication date maps by calendar fields, not record_date")
    rows = [dict(row, classification_desc="Net Interest", current_month_rcpt_outly_amt="103076056306.27", current_fytd_rcpt_outly_amt="103076056306.27"),
            dict(row2, record_date="2026-12-10", classification_desc="Net Interest", current_month_rcpt_outly_amt="1.00",
                 current_fytd_rcpt_outly_amt="1.00", record_calendar_month="11")]
    got, _, dg = mts_series(rows, "Net Interest", 9)
    eq(sorted(got), ["2026-10", "2026-11"], "mts_series keys are accounting months")
    eq(dg["date_month_differs"], 1, "mts_series counts a record_date month that differs from the accounting month")
    # month arithmetic
    eq(add_months("2020-01", -1), "2019-12", "add_months across a year")
    eq(add_quarters("2020Q1", -4), "2019Q1", "add_quarters")
    eq(quarter_months("2019Q4"), ["2019-10", "2019-11", "2019-12"], "quarter_months")
    eq(month_quarter("2019-12"), "2019Q4", "month_quarter")
    # Treasury parse, monthly mean, Step 0 logic
    t = 'Date,"5 YR","7 YR","10 YR","20 YR","30 YR"\n01/05/2015,0.1,0.2,0.30,0.5,0.6\n01/02/2015,0.1,0.2,-0.10,0.5,0.6\n02/02/2015,0.1,0.2,N/A,0.5,0.6\n'
    d, blank = parse_treasury_csv(t)
    eq((sorted(d), blank), (["2015-01-02", "2015-01-05"], 1), "Treasury CSV parse (US dates, N/A skipped)")
    ma = month_avgs(d)
    eq(ma["2015-01"], (Fraction("0.1"), 2, "2015-01-05"), "monthly mean and day count")
    # formatting
    eq(fmt(Fraction(1, 8), 2), "0.12", "half-even rounding 0.125 -> 0.12")
    eq(fmt(Fraction(-1, 1000), 2), "0.00", "no negative zero")
    eq(fmt(Fraction("-1.25"), 1), "-1.2", "negative half-even")
    eq(fmt(Fraction(5), 0), "5", "zero places")
    # D share arithmetic: 1,200 bn trailing-12 over mean GDP 30,000 bn = 4 percent
    eq(Fraction(100) * (Fraction(1200 * 10 ** 9) / 10 ** 9) / (Fraction(30_000_000) / 1000), Fraction(4), "D / mean SAAR GDP")
    print("self-test: %d checks passed" % n[0])


# ------------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--offline", action="store_true", help="build from saved raw files only; no network")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return 0
    if not a.offline:
        try:
            fetch_all()
        except Stop as e:
            print("STOP: " + str(e))
            return 2
    man = manifest_files()
    build(man)
    return 0


if __name__ == "__main__":
    sys.exit(main())
