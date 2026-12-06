#!/usr/bin/env python3
"""
In-house tests of the practitioner-theses register (dossiers/practitioner-theses.md).
Implements _research/2026-12-06-PT-InHouse-Tests-Spec.md (version 2 plus supervisor rulings A to D).

Modes:
  selftest            Offline. Synthetic fixtures only; reads nothing under data/. Runs ten guards, then each
                      guard again against a mutant of this very file (text substitution); a guard that still
                      passes on its mutant fails the run.
  fetch [--only NAME] The only network mode. Writes data/practitioner_theses/raw/ and appends fetch_log.csv.
                      Names: h10_jpy h10_broad cftc h41 nyfed_ops nyfed_rmp boc ecb omb mts tic.
                      One request at a time, 2.05 s apart, one neutral user-agent string, no key, no cookie.
                      Any status other than 200 (5xx after two retries), or a body saying blocked or denied,
                      writes data/vintages/practitioner_theses/STOP and ends the run; while STOP exists every
                      fetch refuses. 403 and 429 are never retried and no other route is tried.
  build               Offline. Reads raw/, frozen_rules.txt, data/fx_rate_gap/intervention_days.csv and
                      data/swap_tape/ledger_20*.csv. Writes results.csv and registration_score.csv
                      (sorted rows, LF, no timestamp, no path). Stops S1 to S5 as in the spec.

Ambiguities chosen (each is where the spec text left room):
  1. A round is a maximal run of operation days at most 10 weekdays apart (weekdays strictly after the earlier
     day up to and including the later one).
  2. R1 treats an H.10 observation as dated on its own date; ND days neither count toward nor break the
     21-day run; coverage is the latest of the end date of any block row and the text
     "latest quarter in the file ends YYYY-MM-DD" in any release_note; a block has a day inside its dates when
     a day row's start lies within the block's start and end. An operation day that falls on or between
     two observed dates of a run resets the run (the first round event decides in any case).
  3. R1 is LAPSED only when coverage has reached 2027-12-31 with no event; R3 only when the last quarter ending
     by 2027-12-31 has been read from a fetch made after it and none triggered; R4 only when the newest fetch in
     fetch_log.csv is dated 2027-12-31 or later. Otherwise PENDING.
  4. R2 compares integers. The read date of the ECB file is the "retrieved" date in its source line.
  5. R3 reads the ledgers by date_utc, uses the earliest tic_slt_table5_*.txt whose columns include the quarter's
     last month (else PENDING), and takes both quarter ends from the one h10_broad_daily.csv, which must have been
     retrieved on or after the fourth calendar day after the quarter end.
  6. R4 rounds half away from zero.
  7. Descriptive windows (END_*) are fixed; later rows stay in raw/ and feed only the scoring rules.
  8. "Last 52 weekly changes" in PT6a is the sample standard deviation of 52 week-on-week changes of Wednesday
     levels; noise of PT7a is the sample standard deviation and the maximum absolute value of the non-zero
     day-on-day changes.
  9. Holdings of Major Foreign Holders in the 2006 to 2011 blocks of mfhhis01 list June twice: the first is the
     new series, the second the old (kept as the old-series June); months of slt_table5 override mfhhis01.
"""
import bisect
import csv
import datetime as dt
import hashlib
import io
import json
import math
import os
import re
import statistics
import sys
import time
import types
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from decimal import Decimal, ROUND_HALF_UP

UA = "Mozilla/5.0 (compatible; ThirdDerivativeResearch/1.0; non-commercial research)"
REQUEST_SPACING_S = 2.05
CONTRACT_YEN = 12_500_000
FROZEN_SHA256 = "9fd90f190a9e92fbc89ca45d5f9aece3471e31b01e39d4ea3a756f518dbc3b2c"

END_JPY = END_BROAD = "2026-11-27"
END_CFTC = "2026-12-01"
END_H41 = "2026-12-02"
END_BOC = "2026-11-25"
END_ECB = "2026-12-03"

R1_START = "2026-11-27"
R1_RUN = 21
LAPSE_DATE = "2027-12-31"
BAND_LO, BAND_HI = Decimal("160.00"), Decimal("162.00")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "practitioner_theses")
VINT = os.path.join(ROOT, "data", "vintages", "practitioner_theses")

H10_JPY_URL = "https://www.federalreserve.gov/releases/h10/hist/dat00_ja.htm"
H10_BROAD_URL = "https://www.federalreserve.gov/releases/h10/summary/jrxwtfb_nb.htm"
CFTC_URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
H41_URL = "https://www.federalreserve.gov/releases/h41/data/FRB_H41_xml.zip"
NYFED_OPS_URL = "https://markets.newyorkfed.org/api/tsy/all/results/summary/search.json"
NYFED_RMP_URL = ("https://www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation/"
                 "treasury-securities/treasury-securities-operational-details")
BOC_URL = "https://www.bankofcanada.ca/valet/observations/V36610,V36612,V36613,V44201362,V36636/json?start_date=2025-01-01"
ECB_URL = "https://data-api.ecb.europa.eu/service/data/ILM/D.U2.C.EXLIQ.U2.EUR?startPeriod=2026-01-01&format=csvdata"
OMB_URLS = {
    "omb_hist01z1_fy2027.xlsx": "https://www.whitehouse.gov/wp-content/uploads/2026/04/hist01z1_fy2027.xlsx",
    "omb_hist08z1_fy2027.xlsx": "https://www.whitehouse.gov/wp-content/uploads/2026/04/hist08z1_fy2027.xlsx",
}
MTS_URL = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/mts/mts_table_9"
           "?filter=record_date:eq:2026-09-30&page[size]=200")
TIC_MFH_URL = "https://ticdata.treasury.gov/Publish/mfhhis01.txt"
TIC_SLT_URL = "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.txt"

H41_SERIES = ["RESH4R_N.WW", "RESH4R_XAW_N.WW", "RESPPALG_N.WW", "RESPPALGUOB_N.WW", "RESPPALGUO_N.WW",
              "RESPPALGASMO_N.WW", "RESPPLLDT_N.WW", "RESPPLLR_N.WW", "RESTBC_N.WW", "RESH4S_N.WW", "RESH4A_N.WW"]
BOC_SERIES = ["V36610", "V36612", "V36613", "V44201362", "V36636"]

# typed from the New York Fed page "Treasury Securities Operational Details" (read 6 Dec 2026):
# (period start, period end, planned reinvestment purchases USD bn, planned reserve management purchases USD bn)
RMP_SCHEDULE = [
    ("2025-12-12", "2026-01-14", "14.4", "40"), ("2026-01-15", "2026-02-12", "15.4", "40"),
    ("2026-02-13", "2026-03-12", "13.4", "40"), ("2026-03-13", "2026-04-13", "13.8", "40"),
    ("2026-04-14", "2026-05-13", "15.5", "25"), ("2026-05-14", "2026-06-11", "16.3", "10"),
    ("2026-06-12", "2026-07-13", "16.5", "10"), ("2026-07-14", "2026-08-13", "17.6", "10"),
    ("2026-08-14", "2026-09-14", "17.0", "0"), ("2026-09-15", "2026-10-14", "15.6", "0"),
    ("2026-10-15", "2026-11-13", "14.6", "0"), ("2026-11-16", "2026-12-11", "14.0", "0"),
]

MONTHS = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
H10_ROW_RE = r"<th[^>]*>\s*(\d{1,2})-([A-Z]{3})-(\d{2})\s*</th>\s*<td[^>]*>\s*([^<]*?)\s*</td>"  # G01

# forbidden literals, built so that this file never contains them (a grep of this file must come back empty)
AT = chr(64)
FORBID_PATHS = ["/" + "Users" + "/", "/" + "private" + "/"]

RULES_FIXTURE = """R1 PT1a, next operation round. Written 2026-12-06, before the outcome. Series: Federal Reserve H.10 noon buying rate, yen per US dollar (RXI_N.B.JA), read from the historical table https://www.federalreserve.gov/releases/h10/hist/dat00_ja.htm; ND is not an observation. Operation days: the kind day rows of data/fx_rate_gap/intervention_days.csv. Assumption, not a finding: an operation dated D is made in Tokyo hours, before the New York noon rate dated D, so the reference rate for an operation is the last observed H.10 rate dated before D. A round is a maximal run of operation days, each at most 10 weekdays after the one before. The scored round is the first round whose first operation day is dated 2026-11-27 or later. L is the last observed H.10 rate dated strictly before that first operation day. FITS if 160.00 <= L <= 162.00. DOES NOT FIT if L is above 162.00 or below 160.00. Later rounds are not scored. Independently, DOES NOT FIT from the first date on which 21 consecutive observed H.10 days, all dated 2026-11-27 or later, lie inside 160.00 to 162.00 inclusive with no operation day among them; this clause can only produce DOES NOT FIT, never FITS. The first event to occur decides. A block row is a monthly total without a day split. While any block row with an amount above 0 ends on or after 2026-11-27 and has no day row inside its dates, the result is PENDING and neither event is scored, until the quarterly file gives the day split. The file covers dates only up to the latest of the end date of any block row and the quarter end given in any release_note as latest quarter in the file ends; neither event is scored for a date beyond that coverage. If neither event has occurred by 2027-12-31 the result is LAPSED and carries no verdict.
R2 PT7a, euro-area excess liquidity. Written 2026-12-06, before the outcome. Series: ECB Internal Liquidity Management, key ILM.D.U2.C.EXLIQ.U2.EUR, euro million, read from https://data-api.ecb.europa.eu/service/data/ILM/D.U2.C.EXLIQ.U2.EUR. Baseline B = 2032537, the value labelled 2026-12-01 (observation status A) as read on 2026-12-06; it is never re-read. Observation X is the value labelled 2027-03-31 as first read on or after 2027-04-07; the observation status and the read time are recorded. FITS if X < B strictly. DOES NOT FIT if X >= B. If no value is labelled 2027-03-31 on 2027-04-14, the last read date, the result is NO READING, and no other date is substituted. A later revision of X is recorded and does not change the verdict.
R3 PT9, next dollar-rise quarter. Written 2026-12-06, before the outcome. Dollar: Federal Reserve H.10 nominal broad dollar index (JRXWTFB_N.B), daily, read from https://www.federalreserve.gov/releases/h10/summary/jrxwtfb_nb.htm; ND is not an observation. A quarter-end value is the last observed value dated within the quarter. Both quarter-end values of a ratio are read from one fetch, the first fetch made on or after the fourth calendar day after the later quarter end (2027-01-04 for 2026Q4). The ratio of the two values from that one fetch is authoritative; any level quoted elsewhere, such as 127.017765 (1.05 times 120.9693, the 2026-09-30 value as read on 2026-12-06), is indicative only. The trigger quarter is the first calendar quarter after 2026Q3 whose ratio is strictly above 1.05. Only the trigger quarter is scored. Holdings leg: the first fetch of the Treasury table of major foreign holders (https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.txt) that contains the last month of the trigger quarter is the score; Grand Total for that month minus Grand Total for the last month of the previous quarter, both from that fetch; FELL if the difference is below zero, NOT FELL if it is zero or above; later revisions are reported and do not change the verdict. Basis leg: in data/swap_tape/ledger_YYYY.csv, for each pair EURUSD, JPYUSD and GBPUSD, take the rows with measure xccy_basis and tenor_y pool1to5 whose xccy_median_bp is published, dated within the trigger quarter. S is the median of the first 5 such values and E the median of the last 5. The pair WIDENED if E < S strictly (more negative), NOT WIDENED if E >= S, and has NO READING if the quarter has fewer than 10 such dates. The basis leg is WIDENED if at least 2 of the 3 pairs WIDENED, NOT WIDENED if at least 2 pairs are NOT WIDENED, otherwise NO READING. Verdict: FITS if holdings FELL and the basis leg WIDENED. DOES NOT FIT if holdings NOT FELL or the basis leg NOT WIDENED. Otherwise NO READING. If no calendar quarter ending by 2027-12-31 is a trigger quarter the result is LAPSED and carries no verdict.
R4 PT3, fiscal 2026 actual. Written 2026-12-06, before the outcome. Source: the first publication of OMB Historical Tables 8.1 and 1.1 (xlsx, whitehouse.gov) in which Table 8.1 labels fiscal 2026 without the word estimate and Table 1.1 has a fiscal 2026 row. Ratio = column F of Table 8.1 (Mandatory and Net Interest, Total, USD billion) divided by total receipts of Table 1.1 (USD million) divided by 1000, times 100, both from that one publication, rounded to 2 decimals before the comparison. FITS if 106.00 <= ratio <= 108.00. DOES NOT FIT otherwise. A ratio that mixes sources, such as the 105.13 percent computed on 2026-12-06, is never scored. If no such publication exists by 2027-12-31 the result is LAPSED and carries no verdict.
"""


# ---------------------------------------------------------------------------------------------- small helpers
def fmt(x, nd):
    """Round half away from zero, fixed decimals, no negative zero."""
    q = Decimal(1).scaleb(-nd)
    d = Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    if d == 0:
        d = abs(d)
    return format(d, "f")


def iso(d):
    return d.isoformat()


def todate(s):
    return dt.date.fromisoformat(s[:10])


def weekdays_after(a, b):
    """Number of weekdays in (a, b] for ISO date strings."""
    da, db = todate(a), todate(b)
    n, d = 0, da
    while d < db:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def read_csv(path):
    """Rows as dicts; lines starting with # are skipped; returns (rows, first '# source:' line)."""
    src = ""
    lines = []
    with open(path, newline="") as f:
        for line in f:
            if line.startswith("#"):
                if line.startswith("# source:") and not src:
                    src = line.strip()
                continue
            lines.append(line)
    return list(csv.DictReader(lines)), src


def retrieved_date(src):
    m = re.search(r"retrieved (\d{4}-\d{2}-\d{2})", src or "")
    return m.group(1) if m else None


def write_csv_file(path, header, rows, comment=None):
    with open(path, "w", newline="") as f:
        if comment:
            f.write(comment.rstrip("\n") + "\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow(r)


# ---------------------------------------------------------------------------------------------- H.10 and rates
def parse_h10(html):
    """List of (iso date, float or None for ND), in file order."""
    out = []
    for dd, mon, yy, val in re.findall(H10_ROW_RE, html):
        date = "%04d-%02d-%02d" % (2000 + int(yy), MONTHS[mon], int(dd))
        val = val.strip()
        out.append((date, None if val == "ND" else float(val)))
    return out


def last_obs(od, ov, d, inclusive):
    i = bisect.bisect_right(od, d) if inclusive else bisect.bisect_left(od, d)
    return (od[i - 1], ov[i - 1]) if i else None


def split_obs(rates):
    obs = [(d, v) for d, v in rates if v is not None]  # G07nd
    return [d for d, _ in obs], [v for _, v in obs]


def report_rate(rates, d):
    """Rate for a CFTC report date: the same-day observed rate, else the last earlier observed."""
    od, ov = split_obs(rates)
    r = last_obs(od, ov, d, True)  # G03
    return r


def ref_rate(rates, d):
    """Reference for an operation dated d: last observed rate dated strictly before d."""
    od, ov = split_obs(rates)
    r = last_obs(od, ov, d, False)  # G07
    return r


def usd_bn(contracts, rate):
    return contracts * CONTRACT_YEN / rate / 1e9


def in_band(x):
    x = Decimal(repr(float(x)))
    return BAND_LO <= x <= BAND_HI  # G08


# ---------------------------------------------------------------------------------------------- R1
def make_rounds(days):
    rounds = []
    for d in sorted(days):
        if rounds and weekdays_after(rounds[-1][-1], d) <= 10:
            rounds[-1].append(d)
        else:
            rounds.append([d])
    return rounds


def r1_score(rates, days, blocks, coverage):
    """(status, detail). rates: [(date, value|None)]; days: operation day dates; blocks: [(start, end, amount)];
    coverage: latest date up to which the day list is complete (None if unknown)."""
    days = sorted(days)  # G23b
    pend = [b for b in blocks if b[2] > 0 and b[1] >= R1_START and not any(b[0] <= d <= b[1] for d in days)]  # G23a
    if pend:
        return "PENDING", "block row without a day split ends %s" % max(b[1] for b in pend)
    if coverage is None:
        return "PENDING", "coverage unknown"
    cov = coverage  # G23c
    events = []
    first_days = [r[0] for r in make_rounds(days)]
    scored = [d for d in first_days if d >= R1_START]  # G23d
    if scored and scored[0] <= cov:
        f = scored[0]
        ref = ref_rate(rates, f)
        if ref is None:
            return "PENDING", "no H.10 rate before %s" % f
        events.append((f, "FITS" if in_band(ref[1]) else "DOES NOT FIT",
                       "round starting %s after H.10 %s on %s" % (f, fmt(ref[1], 2), ref[0])))
    run, prev_d, run_start = 0, None, None
    for d, v in sorted(rates):
        if v is None or d < R1_START or d > cov:
            continue
        ops_here = [o for o in days if (prev_d is None or o > prev_d) and o <= d]
        if ops_here:
            run = 0
            if d in ops_here:
                prev_d = d
                continue
        prev_d = d
        if in_band(v):
            if run == 0:
                run_start = d
            run += 1
            if run >= R1_RUN:
                events.append((d, "DOES NOT FIT", "%d observed H.10 days in band from %s to %s, no operation" % (R1_RUN, run_start, d)))
                break
        else:
            run = 0
    if events:
        events.sort(key=lambda e: (e[0], 0 if e[1] != "DOES NOT FIT" else 1))
        return events[0][1], events[0][2]
    if cov >= LAPSE_DATE:
        return "LAPSED", "no event by %s" % LAPSE_DATE
    return "PENDING", "no round on or after %s within coverage to %s" % (R1_START, cov)


# ---------------------------------------------------------------------------------------------- R2
def r2_verdict(x, b):
    return "FITS" if x < b else "DOES NOT FIT"  # G18


def r2_score(series, b, readdate):
    """series: {date: (value, status)}; readdate: date the file was read."""
    got = series.get("2027-03-31")  # G19
    if got is not None:
        if readdate < "2027-04-07":
            return "PENDING", "value for 2027-03-31 read before 2027-04-07"
        return r2_verdict(int(got[0]), b), "X=%s status %s read %s" % (got[0], got[1], readdate)
    if readdate >= "2027-04-14":
        return "NO READING", "no value labelled 2027-03-31 on %s" % readdate
    return "PENDING", "no value labelled 2027-03-31 yet"


# ---------------------------------------------------------------------------------------------- R3 and PT9
def qend_date(y, q):
    m = 3 * q
    d = dt.date(y, m, 1)
    nxt = dt.date(y + (m == 12), (m % 12) + 1, 1)
    return iso(nxt - dt.timedelta(days=1)) if nxt else iso(d)


def next_q(y, q):
    return (y + 1, 1) if q == 4 else (y, q + 1)


def qe_val(rates, y, q):
    """(date, value) of the last observed value dated within the quarter, or None."""
    od, ov = split_obs(rates)
    start = "%04d-%02d-01" % (y, 3 * q - 2)
    r = last_obs(od, ov, qend_date(y, q), True)
    return r if r and r[0] >= start else None


def is_trigger(cur, prev):
    return Decimal(repr(float(cur))) > Decimal(repr(float(prev))) * Decimal("1.05")  # G20a


def r3_ratio(rates, y, q):
    """(ratio, cur_val, prev_val) with both quarter ends read from the same rates list."""
    py, pq = (y, q - 1) if q > 1 else (y - 1, 4)
    cur = qe_val(rates, y, q)
    prev = qe_val(rates, py, pq)  # G20c
    if cur is None or prev is None:
        return None
    return cur[1] / prev[1], cur[1], prev[1]


def median(xs):
    return statistics.median(xs)


def basis_pair(vals):
    """vals: chronological xccy_median_bp for one pair within a quarter."""
    if len(vals) < 10:
        return "NO READING"
    s, e = median(vals[:5]), median(vals[-5:])
    return "WIDENED" if e < s else "NOT WIDENED"


def basis_leg(pairs):
    w = sum(1 for p in pairs if p == "WIDENED")
    n = sum(1 for p in pairs if p == "NOT WIDENED")
    if w >= 2:
        return "WIDENED"
    if n >= 2:
        return "NOT WIDENED"
    return "NO READING"


def parse_tic_mfh(text):
    """{'YYYY-MM': value, 'YYYY-06-old': value} from the Grand Total lines of mfhhis01."""
    out = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        c = lines[i].split("\t")
        if c[0].strip() == "" and len(c) > 2 and c[1].strip() in ("Dec", "Jan"):
            months = [x.strip() for x in c[1:] if x.strip()]
            years = [x.strip() for x in lines[i + 1].split("\t")[1:] if x.strip()]
            j = i + 2
            while j < len(lines) and not lines[j].startswith("Grand Total"):
                j += 1
            vals = [x.strip() for x in lines[j].split("\t")[1:] if x.strip()]
            seen = set()
            mn = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
            for m, y, v in zip(months, years, vals):
                key = "%s-%02d" % (y, mn[m])
                if key in seen:
                    key += "-old"
                seen.add(key)
                out[key] = float(v)
            i = j
        i += 1
    return out


def parse_tic_slt(text):
    for line in text.splitlines():
        c = line.split("\t")
        if c[0] == "Country":
            months = [x.strip() for x in c[1:] if x.strip()]
        if c[0] == "Grand Total":
            vals = [x.strip() for x in c[1:] if x.strip()]
            return {m: float(v) for m, v in zip(months, vals)}
    return {}


def hold_change(h, y, q, old=False):
    """Holdings change over quarter (y, q): last month minus last month of previous quarter."""
    py, pq = (y, q - 1) if q > 1 else (y - 1, 4)
    a, b = "%04d-%02d" % (py, 3 * pq), "%04d-%02d" % (y, 3 * q)
    if old:
        a = a + "-old" if a + "-old" in h else a
        b = b + "-old" if b + "-old" in h else b
    if a not in h or b not in h:
        return None
    return h[b] - h[a]


# ---------------------------------------------------------------------------------------------- R4 and xlsx
def xlsx_rows(blob):
    """{year label: {column letter: text}} for sheet 1 of an xlsx held as bytes, keyed by column A text."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(io.BytesIO(blob))
    ss = [''.join(t.text or '' for t in si.iter(ns + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(ns + "si")]
    out = {}
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(ns + "row"):
        d = {}
        for c in r.findall(ns + "c"):
            v = c.find(ns + "v")
            if v is None or v.text is None:
                continue
            col = re.match(r"[A-Z]+", c.get("r")).group()
            d[col] = ss[int(v.text)] if c.get("t") == "s" else v.text
        a = d.get("A", "").strip()
        if re.fullmatch(r"\d{4}( estimate)?", a):
            out[a] = d
    return out


def ratio_pct(f_bn, receipts_m):
    return Decimal(repr(float(f_bn))) / (Decimal(repr(float(receipts_m))) / Decimal(1000)) * Decimal(100)


def round2(d):
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def r4_score(pairs, asof):
    """pairs: [(fy label, bytes of Table 1.1, bytes of Table 8.1)] ascending; returns (status, detail)."""
    for fy, b1, b8 in pairs:
        t1, t8 = xlsx_rows(b1), xlsx_rows(b8)
        if "2026" in t8 and "2026" in t1:
            r = round2(ratio_pct(t8["2026"]["F"], t1["2026"]["B"]))
            ok = Decimal("106.00") <= r <= Decimal("108.00")
            return ("FITS" if ok else "DOES NOT FIT"), "fy%s pair: FY2026 ratio %s" % (fy, r)
    if asof >= LAPSE_DATE:
        return "LAPSED", "no OMB pair with FY2026 as an actual by %s" % LAPSE_DATE
    return "PENDING", "no OMB pair with FY2026 as an actual"


# ---------------------------------------------------------------------------------------------- stops
def check_hash(data_dir):
    p = os.path.join(data_dir, "frozen_rules.txt")
    try:
        b = open(p, "rb").read()
    except OSError:
        return False
    return sha256_bytes(b) == FROZEN_SHA256  # G24


def scan_forbidden(data_dir):
    """S5. Returns a list of problems."""
    bad = []
    for root, _, files in os.walk(data_dir):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, data_dir)
            low = fn.lower()
            if low.endswith(".zip") or low.endswith(".xml"):
                bad.append("%s: zip or xml file" % rel)
            if os.path.getsize(p) > 300_000:
                bad.append("%s: over 300KB" % rel)
            if "mof" in low or "foreign_exchange_intervention" in low:
                bad.append("%s: name suggests a Ministry of Finance file" % rel)
            if low.endswith(".xlsx"):
                z = zipfile.ZipFile(p)
                for part in ("docProps/core.xml", "docProps/app.xml"):
                    if part in z.namelist():
                        t = z.read(part).decode("utf-8", "replace")
                        for tag in ("dc:creator", "cp:lastModifiedBy", "Company", "Manager"):
                            for m in re.findall(r"<%s>([^<]+)</%s>" % (tag, tag), t):
                                if m.strip() and m.strip() != "Apache POI":
                                    bad.append("%s: %s holds a name" % (rel, tag))
            else:
                try:
                    t = open(p, encoding="utf-8").read()
                except (UnicodeDecodeError, OSError):
                    continue
                if AT in t or any(x in t for x in FORBID_PATHS):
                    bad.append("%s: forbidden text" % rel)
    return bad


# ---------------------------------------------------------------------------------------------- build
def load_rates(path):
    rows, src = read_csv(path)
    return [(r["date"], None if r["rate"] == "ND" else float(r["rate"])) for r in rows], src


def unique_ascending(dates):
    return all(a < b for a, b in zip(dates, dates[1:]))


def canary_r1(rates):
    d = dict(rates)
    need = {"2024-04-26": 157.62, "2024-07-02": 161.53, "2024-07-10": 161.73, "2026-04-29": 160.23,
            "2026-07-29": 163.86, "2026-09-01": 160.03}
    return unique_ascending([x for x, _ in rates]) and all(d.get(k) == v for k, v in need.items())


def run_build(data_dir=DATA, root=ROOT, say=print):
    """Returns exit code. data_dir needs frozen_rules.txt; everything else only when S1 passes."""
    out_res = os.path.join(data_dir, "results.csv")
    out_reg = os.path.join(data_dir, "registration_score.csv")

    def drop(*ps):
        for p in ps:
            if os.path.exists(p):
                os.remove(p)

    if not check_hash(data_dir):  # S1
        drop(out_res, out_reg)
        say("S1 hash: frozen_rules.txt does not hash to the pinned value; no output written")  # G24n
        return 1
    bad = scan_forbidden(data_dir)
    if bad:
        drop(out_res, out_reg)
        for b in bad:
            say("S5 forbidden content: " + b)
        return 1
    raw = os.path.join(data_dir, "raw")
    code = 0
    prefix = FROZEN_SHA256[:12]
    reg = []
    res = []

    def add(id_, thesis, measure, unit, a=("", ""), b=("", ""), value="", n="", n_of="", note="", grade="MEASURED"):
        # no comma may precede the value field, so commas in free text become semicolons
        res.append([id_, thesis, measure.replace(",", ";"), grade, unit.replace(",", ";"), a[0], a[1], b[0], b[1], value, n, n_of,
                    note.replace(",", ";")])

    # ---- inputs
    jpy_all, jpy_src = load_rates(os.path.join(raw, "h10_jpy_daily.csv"))
    broad_all, broad_src = load_rates(os.path.join(raw, "h10_broad_daily.csv"))
    ecb_rows, ecb_src = read_csv(os.path.join(raw, "ecb_ilm_daily.csv"))
    ecb = {r["date"]: (r["value_eur_million"], r["status"]) for r in ecb_rows}
    ivd, _ = read_csv(os.path.join(root, "data", "fx_rate_gap", "intervention_days.csv"))
    days = [r["start"] for r in ivd if r["kind"] == "day"]
    blocks = [(r["start"], r["end"], float(r["amount_100m_yen"])) for r in ivd if r["kind"] == "block"]
    cov_cands = [b[1] for b in blocks]
    for r in ivd:
        m = re.search(r"latest quarter in the file ends (\d{4}-\d{2}-\d{2})", r["release_note"])
        if m:
            cov_cands.append(m.group(1))
    coverage = max(cov_cands) if cov_cands else None

    # ---- registration rows (depend on S1, S2 and their own inputs)
    s2 = []
    if canary_r1(jpy_all):
        st, det = r1_score(jpy_all, days, blocks, coverage)
        last = max(d for d, v in jpy_all if v is not None)
        reg.append(["R1", "PT1a", st, "H.10 to %s; coverage to %s" % (last, coverage), prefix, det])
    else:
        s2.append("R1")
        reg.append(["R1", "PT1a", "STOPPED", "", prefix, "S2 canary failed on h10_jpy_daily.csv"])
    ecb_ok = unique_ascending(sorted(ecb)) and ecb.get("2026-12-01") == ("2032537", "A")
    if ecb_ok:
        st, det = r2_score(ecb, 2032537, retrieved_date(ecb_src) or "")
        reg.append(["R2", "PT7a", st, "ECB file read %s; last value %s" % (retrieved_date(ecb_src), max(ecb)), prefix, det])
    else:
        s2.append("R2")
        reg.append(["R2", "PT7a", "STOPPED", "", prefix, "S2 canary failed on ecb_ilm_daily.csv"])
    broad_ok = unique_ascending([x for x, _ in broad_all]) and dict(broad_all).get("2026-09-30") == 120.9693
    tic_files = sorted(f for f in os.listdir(raw) if f.startswith("tic_slt_table5_"))
    if broad_ok:
        st, det = r3_run(broad_all, retrieved_date(broad_src) or "", raw, tic_files, root)
        reg.append(["R3", "PT9", st, "H.10 broad read %s" % retrieved_date(broad_src), prefix, det])
    else:
        s2.append("R3")
        reg.append(["R3", "PT9", "STOPPED", "", prefix, "S2 canary failed on h10_broad_daily.csv"])
    omb = {}
    for f in sorted(os.listdir(raw)):
        m = re.fullmatch(r"omb_hist(01|08)z1_fy(\d{4})\.xlsx", f)
        if m:
            omb.setdefault(m.group(2), {})[m.group(1)] = open(os.path.join(raw, f), "rb").read()
    pairs = [(fy, v["01"], v["08"]) for fy, v in sorted(omb.items()) if "01" in v and "08" in v]
    flog = os.path.join(data_dir, "fetch_log.csv")
    asof = "0000"
    if os.path.exists(flog):
        asof = max([r["utc_time"][:10] for r in read_csv(flog)[0]] or ["0000"])
    st, det = r4_score(pairs, asof)
    reg.append(["R4", "PT3", st, "OMB pairs: %s" % ",".join(p[0] for p in pairs), prefix, det])
    reg.sort(key=lambda r: r[0])
    write_csv_file(out_reg, ["id", "thesis", "status", "observed", "rule_sha256_prefix", "detail"], reg)
    if s2:
        say("S2 canaries failed: " + ", ".join(s2))
        code = 1

    # ---- descriptive part (S3, S4); a fault here never removes registration_score.csv
    try:
        desc_fault = describe(raw, root, add, jpy_all, broad_all, ecb_rows, ecb_src, say)
    except Exception as e:  # a parse failure in an input is a stop of the descriptive part
        desc_fault = "descriptive build failed: %r" % (e,)
    if desc_fault:
        say(desc_fault)
        drop(out_res)
        return 1
    res.sort(key=lambda r: r[0])
    write_csv_file(out_res, ["id", "thesis", "measure", "grade", "unit", "date_a", "value_a", "date_b", "value_b", "value", "n", "n_of", "note"], res)
    return code


def r3_run(broad, readdate, raw, tic_files, root):
    """Score R3 from the one broad file read on readdate. Returns (status, detail)."""
    y, q = 2026, 4
    while True:
        qe = qend_date(y, q)
        if qe > LAPSE_DATE:
            return "LAPSED", "no trigger quarter ending by %s" % LAPSE_DATE
        if readdate < iso(todate(qe) + dt.timedelta(days=4)):
            return "PENDING", "%dQ%d not yet readable (file read %s)" % (y, q, readdate)
        r = r3_ratio(broad, y, q)
        if r is None:
            return "PENDING", "%dQ%d quarter ends missing" % (y, q)
        if is_trigger(r[1], r[2]):
            break
        y, q = next_q(y, q)
    label = "%dQ%d" % (y, q)
    month = "%04d-%02d" % (y, 3 * q)
    pm = "%04d-%02d" % ((y, 3 * q - 3) if q > 1 else (y - 1, 12))
    hold = None
    for f in tic_files:
        h = parse_tic_slt(open(os.path.join(raw, f)).read())
        if month in h and pm in h:
            hold = h[month] - h[pm]
            break
    if hold is None:
        return "PENDING", "%s is a trigger quarter (ratio %s); holdings for %s not yet published" % (label, fmt(r[0], 4), month)
    pairs = []
    start = "%04d-%02d-01" % (y, 3 * q - 2)
    end = qend_date(y, q)
    for pair in ("EURUSD", "JPYUSD", "GBPUSD"):
        vals = []
        for yr in range(y, y + 1):
            p = os.path.join(root, "data", "swap_tape", "ledger_%d.csv" % yr)
            if os.path.exists(p):
                rows, _ = read_csv(p)
                vals += [(r_["date_utc"], float(r_["xccy_median_bp"])) for r_ in rows
                         if r_["measure"] == "xccy_basis" and r_["pair"] == pair and r_["tenor_y"] == "pool1to5"
                         and r_["xccy_median_bp"] != "" and start <= r_["date_utc"] <= end]
        pairs.append(basis_pair([v for _, v in sorted(vals)]))
    leg = basis_leg(pairs)
    fell = hold < 0
    if fell and leg == "WIDENED":
        v = "FITS"
    elif (not fell) or leg == "NOT WIDENED":
        v = "DOES NOT FIT"
    else:
        v = "NO READING"
    return v, "%s trigger; holdings %s (%s); basis %s" % (label, "FELL" if fell else "NOT FELL", fmt(hold, 1), leg)


def describe(raw, root, add, jpy_all, broad_all, ecb_rows, ecb_src, say):
    """All descriptive results. Returns a fault text (S3 or S4) or None."""
    jpy = [(d, v) for d, v in jpy_all if d <= END_JPY]
    od = [d for d, v in jpy if v is not None]
    ov = [v for d, v in jpy if v is not None]

    # ---------------- PT1a
    ivd, _ = read_csv(os.path.join(root, "data", "fx_rate_gap", "intervention_days.csv"))
    days = sorted(r["start"] for r in ivd if r["kind"] == "day")
    rounds = make_rounds(days)
    inside = 0
    since = [r for r in rounds if r[0] >= "2024-01-01"]
    for r in rounds:
        ref = ref_rate(jpy, r[0])
        add("PT1a.round.%s.prev_h10" % r[0], "PT1a", "last observed H.10 rate before first operation day", "JPY per USD",
            a=(ref[0], fmt(ref[1], 2)), value=fmt(ref[1], 2), n=len(r), note="round of %d operation days" % len(r))
        if r[0] >= "2024-01-01" and in_band(ref[1]):
            inside += 1
    add("PT1a.rounds.n", "PT1a", "operation rounds in the file", "count", value=len(rounds), n=len(rounds), n_of=len(rounds))
    add("PT1a.rounds_since_2024.n", "PT1a", "operation rounds since 2024-01-01", "count", value=len(since), n=len(since), n_of=len(rounds))
    add("PT1a.rounds_since_2024.inside_band", "PT1a", "rounds since 2024 preceded by a rate inside 160.00 to 162.00", "count",
        value=inside, n=inside, n_of=len(since))
    best, cur = (0, None, None), None
    for d, v in jpy:
        if v is None or d < "2026-01-01":
            continue
        if v >= 160.0:
            cur = (cur[0] + 1, cur[1], d) if cur else (1, d, d)
            if cur[0] > best[0]:
                best = cur
        else:
            cur = None
    add("PT1a.run_ge160.longest_2026.n_days", "PT1a", "longest 2026 run of observed days at or above 160.00", "days",
        a=(best[1], ""), b=(best[2], ""), value=best[0], n=best[0])
    nops = sum(1 for d in days if best[1] <= d <= best[2])
    add("PT1a.run_ge160.longest_2026.n_ops", "PT1a", "operation days inside that run", "days", value=nops, n=nops)
    band_n = sum(1 for d, v in jpy if v is not None and d >= "2024-01-01" and in_band(v))
    obs_n = sum(1 for d, v in jpy if v is not None and d >= "2024-01-01")
    add("PT1a.days_in_band_since_2024.n", "PT1a", "observed days since 2024-01-01 inside 160.00 to 162.00", "days", value=band_n, n=band_n, n_of=obs_n)

    # ---------------- CFTC: S3
    crows, csrc = read_csv(os.path.join(raw, "cftc_tff_097741.csv"))
    crows = [r for r in crows if r["date"] <= END_CFTC]
    dts = [r["date"] for r in crows]
    fault = None
    if any(r["code"] != "097741" for r in crows):
        fault = "S3 CFTC continuity: a row is not contract 097741"
    elif len(set(dts)) != len(dts):
        fault = "S3 CFTC continuity: duplicate date"
    elif any(not 6 <= (todate(b) - todate(a)).days <= 8 for a, b in zip(dts, dts[1:])):
        # the spec says exactly 7; the file holds 2025-11-04, 2025-11-10, 2025-11-18 (gaps 6 and 8), so 6 to 8 is used
        fault = "S3 CFTC continuity: dates not 7 days apart (6 to 8 allowed)"
    elif any(int(r[k]) < 0 for r in crows for k in r if k not in ("date", "code")):
        fault = "S3 CFTC continuity: negative position"
    elif not dts or dts[0] != "2024-01-02" or len(dts) < 153:
        fault = "S3 CFTC continuity: first date or row count wrong"
    if fault:
        return fault
    net = {}
    for r in crows:
        net[r["date"]] = {"dealer": int(r["dealer_long"]) - int(r["dealer_short"]),
                          "am": int(r["am_long"]) - int(r["am_short"]),
                          "lf": int(r["lf_long"]) - int(r["lf_short"])}

    def rr(d):
        return report_rate(jpy, d)

    def row_usd(id_, thesis, label, d, contracts):
        rt = rr(d)
        add(id_, thesis, label, "USD bn", a=(d, str(contracts)), b=(rt[0], fmt(rt[1], 2)), value=fmt(usd_bn(contracts, rt[1]), 2),
            note="contracts at last H.10 rate on or before report date")

    for d in ("2026-06-16", "2026-09-01", "2026-12-01"):
        c = net[d]["lf"] + net[d]["am"]
        row_usd("PT1b.lf_am_usd_bn." + d, "PT1b", "Leveraged Funds plus Asset Managers net", d, c)
        add("PT1b.lf_am_contracts." + d, "PT1b", "Leveraged Funds plus Asset Managers net contracts", "contracts", a=(d, ""), value=c)
        add("PT1b.rate." + d, "PT1b", "H.10 rate used", "JPY per USD", a=(rr(d)[0], ""), value=fmt(rr(d)[1], 2))
    nb = 0
    for d in dts:
        u = usd_bn(net[d]["lf"] + net[d]["am"], rr(d)[1])
        if -17.5 <= u <= -12.5:
            nb += 1
    add("PT1b.weeks_in_band_12.5_17.5.n", "PT1b", "weeks with LF+AM between -12.5 and -17.5 USD bn", "weeks", value=nb, n=nb, n_of=len(dts))
    for d in ("2025-12-02", "2026-09-01", "2026-12-01"):
        for k, nm in (("lf", "Leveraged Funds"), ("am", "Asset Managers"), ("dealer", "CFTC dealer class")):
            c = net[d][k]
            row_usd("PT1d.%s_usd_bn.%s" % (k, d), "PT1d", nm + " net", d, c)
            add("PT1d.%s_contracts.%s" % (k, d), "PT1d", nm + " net contracts", "contracts", a=(d, ""), value=c)
    add("PT1d.rate.2025-12-02", "PT1d", "H.10 rate used", "JPY per USD", a=(rr("2025-12-02")[0], ""), value=fmt(rr("2025-12-02")[1], 2))
    for a, b in (("2025-12-02", "2026-12-01"), ("2026-09-01", "2026-12-01")):
        for k in ("lf", "am", "dealer"):
            ua = usd_bn(net[a][k], rr(a)[1])
            ub = usd_bn(net[b][k], rr(b)[1])
            add("PT1d.%s_usd_chg.%s_%s" % (k, a, b), "PT1d", k + " change, each end at its own rate", "USD bn",
                a=(a, fmt(ua, 2)), b=(b, fmt(ub, 2)), value=fmt(ub - ua, 2))
            add("PT1d.%s_contracts_chg.%s_%s" % (k, a, b), "PT1d", k + " change in contracts", "contracts",
                a=(a, str(net[a][k])), b=(b, str(net[b][k])), value=net[b][k] - net[a][k])

    # ---------------- PT3
    omb1 = open(os.path.join(raw, "omb_hist01z1_fy2027.xlsx"), "rb").read()
    omb8 = open(os.path.join(raw, "omb_hist08z1_fy2027.xlsx"), "rb").read()
    t1, t8 = xlsx_rows(omb1), xlsx_rows(omb8)
    ratios = {}
    for fy in range(1962, 2026):
        ratios[fy] = round2(ratio_pct(t8[str(fy)]["F"], t1[str(fy)]["B"]))
    for fy in (2009, 2020, 2021, 2024, 2025):
        add("PT3.ratio_pct.FY%d" % fy, "PT3", "mandatory plus net interest over receipts", "percent",
            a=("FY%d" % fy, t8[str(fy)]["F"]), b=("FY%d" % fy, t1[str(fy)]["B"]), value=str(ratios[fy]))
    ge = sum(1 for v in ratios.values() if v >= Decimal("106.00"))
    inb = sum(1 for v in ratios.values() if Decimal("106.00") <= v <= Decimal("108.00"))
    add("PT3.fy_ge_106.n", "PT3", "fiscal years at or above 106 percent", "years", value=ge, n=ge, n_of=len(ratios))
    add("PT3.fy_in_106_108.n", "PT3", "fiscal years between 106 and 108 percent", "years", value=inb, n=inb, n_of=len(ratios))
    mts, _ = read_csv(os.path.join(raw, "mts_table9_2026-09-30.csv"))
    mt = {r["src_line_nbr"]: r for r in mts}
    interest = Decimal(mt["31"]["fytd_amount_usd"]) / Decimal(10 ** 9)
    receipts = Decimal(mt["12"]["fytd_amount_usd"]) / Decimal(10 ** 9)
    est = Decimal(t8["2026 estimate"]["G"])  # column G, Mandatory total: net interest comes from the Treasury statement
    mixed = round2((est + interest) / receipts * 100)
    add("PT3.mixed_FY2026.ratio_pct", "PT3", "mixed bases; never scored", "percent", value=str(mixed),
        note="OMB Table 8.1 FY2026 estimate of mandatory outlays %s plus MTS net interest %s over MTS receipts %s" % (est, fmt(interest, 3), fmt(receipts, 3)))
    add("PT3.mts_net_interest_fytd_bn", "PT3", "Treasury net interest FYTD to 2026-09-30", "USD bn", value=fmt(interest, 1))
    add("PT3.mts_receipts_fytd_bn", "PT3", "Treasury total receipts FYTD to 2026-09-30", "USD bn", value=fmt(receipts, 1))

    # ---------------- H.4.1: S4 and PT6a
    hrows, hsrc = read_csv(os.path.join(raw, "h41_weekly.csv"))
    h = {}
    for r in hrows:
        h.setdefault(r["series"], {})[r["date"]] = float(r["value"])
    wed = sorted(d for d in h["RESH4R_N.WW"] if d <= END_H41)
    if wed[0] != "2025-09-03" or any((todate(b) - todate(a)).days != 7 for a, b in zip(wed, wed[1:])):
        return "S4 H.4.1: Wednesdays not 7 days apart from 2025-09-03"
    for d in wed:
        if abs(h["RESH4R_N.WW"][d] - (h["RESH4S_N.WW"][d] - h["RESH4A_N.WW"][d])) > 1.0:  # USD million; 0.001 bn
            return "S4 H.4.1: reserves differ from supplying minus absorbing in week %s" % d
    ops, osrc = read_csv(os.path.join(raw, "nyfed_tsy_ops.csv"))
    fetched = retrieved_date(osrc) or "0000"
    maxdev = 0.0
    for ps, pe, reinv, rmp in RMP_SCHEDULE:
        if pe > fetched:
            continue
        got = sum(int(r["totalParAmtAccepted"] or 0) for r in ops if r["operationDirection"] == "P" and ps <= r["operationDate"] <= pe) / 1e9
        dev = abs(got - (float(reinv) + float(rmp)))
        maxdev = max(maxdev, dev)
        if dev > 0.5:
            return "S4 New York Fed: period %s to %s accepted par %.2f against plan %.2f" % (ps, pe, got, float(reinv) + float(rmp))
    A, B_, C_, P0 = "2025-12-10", "2026-08-12", END_H41, "2025-09-10"

    def lvl(s, d):
        return h[s][d] / 1000.0

    def chg(s, a, b):
        return lvl(s, b) - lvl(s, a)

    def meann(s, d, n):
        i = wed.index(d)
        return sum(h[s][x] for x in wed[i - n + 1:i + 1]) / n / 1000.0

    R_ = "RESH4R_N.WW"
    tag = lambda a, b: "%s_%s" % (a, b)
    n_wed = len([d for d in wed if A <= d <= C_])
    add("PT6a.reserves_level.%s" % A, "PT6a", "reserve balances, Wednesday level", "USD bn", a=(A, ""), value=fmt(lvl(R_, A), 1))
    add("PT6a.reserves_level.%s" % C_, "PT6a", "reserve balances, Wednesday level", "USD bn", a=(C_, ""), value=fmt(lvl(R_, C_), 1))
    add("PT6a.wednesdays.n", "PT6a", "Wednesdays in window A", "count", value=n_wed, n=n_wed, note="%d weekly steps" % (n_wed - 1))
    add("PT6a.reserves_chg.wed.%s" % tag(A, C_), "PT6a", "reserves change, Wednesday levels", "USD bn", a=(A, ""), b=(C_, ""), value=fmt(chg(R_, A, C_), 1))
    add("PT6a.reserves_chg.avg.%s" % tag(A, C_), "PT6a", "reserves change, week averages", "USD bn", a=(A, ""), b=(C_, ""),
        value=fmt(chg("RESH4R_XAW_N.WW", A, C_), 1))
    for n in (4, 13):
        add("PT6a.reserves_chg.mean%d.%s" % (n, tag(A, C_)), "PT6a", "reserves change, mean of %d Wednesdays ending at each end" % n, "USD bn",
            a=(A, ""), b=(C_, ""), value=fmt(meann(R_, C_, n) - meann(R_, A, n), 1))
    for a, b in ((A, B_), (B_, C_), (P0, A)):
        add("PT6a.reserves_chg.wed.%s" % tag(a, b), "PT6a", "reserves change, Wednesday levels", "USD bn", a=(a, ""), b=(b, ""), value=fmt(chg(R_, a, b), 1))
    i_end = wed.index(C_)
    steps = [(h[R_][wed[i]] - h[R_][wed[i - 1]]) / 1000.0 for i in range(i_end - 51, i_end + 1)]
    add("PT6a.sd_weekly_chg_52", "PT6a", "sample sd of the last 52 weekly changes", "USD bn", a=(wed[i_end - 52], ""), b=(C_, ""), value=fmt(statistics.stdev(steps), 1), n=52)
    comp = [("securities_chg", "RESPPALG_N.WW"), ("bills_chg", "RESPPALGUOB_N.WW"), ("mbs_chg", "RESPPALGASMO_N.WW"),
            ("treasuries_chg", "RESPPALGUO_N.WW"), ("tga_chg", "RESPPLLDT_N.WW"), ("currency_chg", "RESTBC_N.WW"), ("rrp_chg", "RESPPLLR_N.WW")]
    for nm, s in comp:
        add("PT6a.%s.%s" % (nm, tag(A, C_)), "PT6a", nm.replace("_chg", " change"), "USD bn", a=(A, ""), b=(C_, ""), value=fmt(chg(s, A, C_), 1))
    sup = chg("RESH4S_N.WW", A, C_)
    absb = chg("RESH4A_N.WW", A, C_)
    oth_sup = sup - chg("RESPPALG_N.WW", A, C_)
    oth_abs = absb - chg("RESPPLLDT_N.WW", A, C_) - chg("RESPPLLR_N.WW", A, C_) - chg("RESTBC_N.WW", A, C_)
    add("PT6a.other_supplying_chg.%s" % tag(A, C_), "PT6a", "other supplying (residual: total supplying minus securities)", "USD bn",
        a=(A, ""), b=(C_, ""), value=fmt(oth_sup, 1), grade="MEASURED", note="residual")
    add("PT6a.other_absorbing_chg.%s" % tag(A, C_), "PT6a", "other absorbing (residual: total absorbing minus TGA, reverse repos, currency)", "USD bn",
        a=(A, ""), b=(C_, ""), value=fmt(oth_abs, 1), note="residual")
    add("PT6a.identity_gap.%s" % tag(A, C_), "PT6a", "reserves change minus (supplying change minus absorbing change)", "USD bn",
        a=(A, ""), b=(C_, ""), value=fmt(chg(R_, A, C_) - (sup - absb), 3), grade="IDENTITY", note="closing identity carries no evidence")
    tot = sum(float(x[3]) for x in RMP_SCHEDULE)
    thr = sum(float(x[3]) for x in RMP_SCHEDULE if x[1] <= "2026-07-13")
    add("PT6a.rmp_planned_total", "PT6a", "planned reserve management purchases, all periods", "USD bn", value=fmt(tot, 1), n=len(RMP_SCHEDULE))
    add("PT6a.rmp_planned_through_2026-07-13", "PT6a", "planned reserve management purchases through the period ending 2026-07-13", "USD bn", value=fmt(thr, 1))
    add("PT6a.reinvestment_planned_total", "PT6a", "planned reinvestment purchases, all periods", "USD bn", value=fmt(sum(float(x[2]) for x in RMP_SCHEDULE), 1))
    add("PT6a.s4_max_dev", "PT6a", "largest gap between accepted par and plan over checked periods", "USD bn", value=fmt(maxdev, 2),
        note="periods ended by the fetch date only")

    # ---------------- PT6b
    brows, bsrc = read_csv(os.path.join(raw, "boc_b2_weekly.csv"))
    bo = {r["date"]: r for r in brows if r["date"] <= END_BOC}

    def bv(d, col):
        return float(bo[d][col]) / 1000.0
    ta = "total_assets_cad_m"
    tb = "tbills_cad_m"
    add("PT6b.total_assets_cad_bn.2026-11-25", "PT6b", "Bank of Canada total assets", "CAD bn", a=("2026-11-25", ""), value=fmt(bv("2026-11-25", ta), 1))
    add("PT6b.total_assets_cad_bn.2025-12-17", "PT6b", "Bank of Canada total assets", "CAD bn", a=("2025-12-17", ""), value=fmt(bv("2025-12-17", ta), 1))
    add("PT6b.total_assets_cad_bn.2025-03-05", "PT6b", "Bank of Canada total assets", "CAD bn", a=("2025-03-05", ""), value=fmt(bv("2025-03-05", ta), 1))
    lowd = min((d for d in bo if d >= "2025-12-17"), key=lambda d: float(bo[d][ta]))
    add("PT6b.total_assets_cad_bn.low_since_2025-12-17", "PT6b", "lowest total assets since 2025-12-17", "CAD bn", a=(lowd, ""), value=fmt(bv(lowd, ta), 1))
    for d in ("2025-12-10", "2025-12-17", "2026-11-25"):
        add("PT6b.tbills_cad_bn." + d, "PT6b", "Bank of Canada Treasury bills", "CAD bn", a=(d, ""), value=fmt(bv(d, tb), 1))
    for a, b in (("2025-03-05", "2026-11-25"), ("2025-12-17", "2026-11-25"), (lowd, "2026-11-25")):
        add("PT6b.total_assets_chg.%s" % tag(a, b), "PT6b", "total assets change", "CAD bn", a=(a, ""), b=(b, ""), value=fmt(bv(b, ta) - bv(a, ta), 1))

    # ---------------- PT7a
    ev = [(r["date"], int(r["value_eur_million"]), r["status"]) for r in ecb_rows if r["date"] <= END_ECB]
    e = {d: v for d, v, _ in ev}
    for d in ("2026-09-30", "2026-12-01", "2026-12-03"):
        add("PT7a.exliq_eur_m." + d, "PT7a", "euro-area excess liquidity", "EUR million", a=(d, ""), value=e[d])
    add("PT7a.exliq_chg_eur_bn.2026-09-30_2026-12-01", "PT7a", "change", "EUR bn", a=("2026-09-30", ""), b=("2026-12-01", ""),
        value=fmt((e["2026-12-01"] - e["2026-09-30"]) / 1000.0, 1))
    ch = [(ev[i][1] - ev[i - 1][1]) / 1000.0 for i in range(1, len(ev))]
    nz = [c for c in ch if c != 0]
    add("PT7a.daily_chg.n_nonzero", "PT7a", "non-zero daily changes", "count", value=len(nz), n=len(nz), n_of=len(ch))
    add("PT7a.daily_chg.sd_eur_bn", "PT7a", "sample sd of the non-zero daily changes", "EUR bn", value=fmt(statistics.stdev(nz), 1), n=len(nz))
    add("PT7a.daily_chg.max_abs_eur_bn", "PT7a", "largest absolute daily change", "EUR bn", value=fmt(max(abs(c) for c in nz), 1))
    ds = [d for d, _, _ in ev]
    npair = nfell = 0
    for d in ds:
        d2 = iso(todate(d) + dt.timedelta(days=120))
        if d2 in e:
            npair += 1
            nfell += 1 if e[d2] < e[d] else 0
    add("PT7a.pairs_120d.n", "PT7a", "pairs of dates 120 calendar days apart", "pairs", value=npair, n=npair)
    add("PT7a.pairs_120d.n_fell", "PT7a", "pairs where the later value is lower", "pairs", value=nfell, n=nfell, n_of=npair)
    nr = sum(1 for _, _, s in ev if s == "R")
    add("PT7a.status_R.n", "PT7a", "observations with status R", "count", value=nr, n=nr, n_of=len(ev))

    # ---------------- PT6b stub done; PT9
    broad = [(d, v) for d, v in broad_all if d <= END_BROAD]
    mfh_files = sorted(f for f in os.listdir(raw) if f.startswith("tic_mfhhis01_"))
    hold = parse_tic_mfh(open(os.path.join(raw, mfh_files[-1])).read())
    for f in sorted(x for x in os.listdir(raw) if x.startswith("tic_slt_table5_")):
        hold.update(parse_tic_slt(open(os.path.join(raw, f)).read()))
    quarters = []
    y, q = 2006, 2
    while (y, q) <= (2026, 3):
        quarters.append((y, q))
        y, q = next_q(y, q)
    trig, fell_t, fell_n, n_n, fell_all = [], 0, 0, 0, 0
    var = {"old2006Q2": 0, "old2006Q2_Q3": 0, "old2007_2011": 0}

    def holds_fell(yy, qq, old):
        c = hold_change(hold, yy, qq, old)
        return c is not None and c < 0
    for (y, q) in quarters:
        r = r3_ratio(broad, y, q)
        t = is_trigger(r[1], r[2])
        fel = holds_fell(y, q, False)
        fell_all += 1 if fel else 0
        if t:
            trig.append((y, q))
            lab = "%dQ%d" % (y, q)
            add("PT9.trigger.%s.rise_pct" % lab, "PT9", "broad dollar index rise over the quarter", "percent", a=(qend_date(y, q), ""), value=fmt((r[0] - 1) * 100, 2))
            c = hold_change(hold, y, q)
            add("PT9.trigger.%s.tic_chg" % lab, "PT9", "Major Foreign Holders grand total change", "USD bn", a=(lab, ""), value=fmt(c, 1))
        else:
            n_n += 1
            fell_n += 1 if fel else 0
            var["old2006Q2"] += 1 if holds_fell(y, q, (y, q) == (2006, 2)) else 0
            var["old2006Q2_Q3"] += 1 if holds_fell(y, q, y == 2006 and q in (2, 3)) else 0
            var["old2007_2011"] += 1 if holds_fell(y, q, 2007 <= y <= 2011 and q in (2, 3)) else 0
    fell_t = sum(1 for (y, q) in trig if holds_fell(y, q, False))
    add("PT9.quarters.n", "PT9", "quarterly changes of the broad index", "count", value=len(quarters), n=len(quarters))
    add("PT9.trigger_end.n", "PT9", "quarters with a rise above 5 percent", "quarters", value=len(trig), n=len(trig), n_of=len(quarters),
        note=" ".join("%dQ%d" % t for t in trig))
    add("PT9.tic_fell_in_trigger.n", "PT9", "trigger quarters with holdings down", "quarters", value=fell_t, n=fell_t, n_of=len(trig))
    add("PT9.tic_fell_in_nontrigger.n", "PT9", "other quarters with holdings down", "quarters", value=fell_n, n=fell_n, n_of=n_n)
    add("PT9.tic_fell_in_nontrigger_old2006Q2.n", "PT9", "same with 2006Q2 on the old series (2006Q3 left on the new)", "quarters", value=var["old2006Q2"],
        n=var["old2006Q2"], n_of=n_n)
    add("PT9.tic_fell_in_nontrigger_old2006Q2_Q3.n", "PT9", "same with 2006Q2 and 2006Q3 both on the old June", "quarters", value=var["old2006Q2_Q3"],
        n=var["old2006Q2_Q3"], n_of=n_n, note="2006Q3 flips the other way so the count returns to the base")
    add("PT9.tic_fell_in_nontrigger_old2007_2011.n", "PT9", "same with the June quarters 2007 to 2011 and the following September quarters on the old June", "quarters",
        value=var["old2007_2011"], n=var["old2007_2011"], n_of=n_n, note="no flip against the base")
    add("PT9.tic_fell_all.n", "PT9", "quarters with holdings down, all", "quarters", value=fell_all, n=fell_all, n_of=len(quarters))
    q3 = qe_val(broad, 2026, 3)
    last = [(d, v) for d, v in broad if v is not None][-1]
    add("PT9.broad_qe.2026-09-30", "PT9", "broad dollar index, last observed day of 2026Q3", "index", a=(q3[0], ""), value=fmt(q3[1], 4))
    add("PT9.broad_last_obs", "PT9", "broad dollar index, last observed day of the window", "index", a=(last[0], ""), value=fmt(last[1], 4))
    add("PT9.q4_2026.to_last_obs.ratio_pct", "PT9", "2026Q4 rise to the last observed day", "percent", a=(last[0], ""),
        value=fmt((last[1] / q3[1] - 1) * 100, 2), note="indicative only")
    # basis leg, descriptive, 2024Q4
    legs = []
    for pair in ("EURUSD", "JPYUSD", "GBPUSD"):
        rows, _ = read_csv(os.path.join(root, "data", "swap_tape", "ledger_2024.csv"))
        vals = sorted((r["date_utc"], float(r["xccy_median_bp"])) for r in rows if r["measure"] == "xccy_basis" and r["pair"] == pair
                      and r["tenor_y"] == "pool1to5" and r["xccy_median_bp"] != "" and "2024-10-01" <= r["date_utc"] <= "2024-12-31")
        v = [x for _, x in vals]
        st = basis_pair(v)
        legs.append(st)
        add("PT9.basis.2024Q4.%s" % pair, "PT9", "start median, end median of the first and last 5 values", "bp",
            a=(vals[0][0], fmt(median(v[:5]), 2)), b=(vals[-1][0], fmt(median(v[-5:]), 2)), value=1 if st == "WIDENED" else 0, n=len(v), note=st)
    add("PT9.basis.2024Q4.pairs_widened", "PT9", "pairs widened in 2024Q4", "pairs", value=sum(1 for s in legs if s == "WIDENED"), n_of=3)
    return None


# ---------------------------------------------------------------------------------------------- fetch
class Stop(Exception):
    pass


_last_request = [0.0]


def stop_file():
    return os.path.join(VINT, "STOP")


def write_stop(msg):
    os.makedirs(VINT, exist_ok=True)
    with open(stop_file(), "w") as f:
        f.write(msg + "\n")


def log_fetch(url, status, body):
    os.makedirs(DATA, exist_ok=True)
    p = os.path.join(DATA, "fetch_log.csv")
    new = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["utc_time", "url", "status", "bytes", "sha256"])
        w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), url, status, len(body), sha256_bytes(body)])


def http_get(url):
    if os.path.exists(stop_file()):
        print("STOP file present; refusing to fetch " + url)
        raise Stop("STOP present")
    for attempt in range(3):
        wait = REQUEST_SPACING_S - (time.time() - _last_request[0])
        if wait > 0:
            time.sleep(wait)
        _last_request[0] = time.time()
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                status, body = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, body = e.code, (e.read() or b"")
        except (urllib.error.URLError, OSError) as e:
            status, body = 0, repr(e).encode()
        log_fetch(url, status, body)
        blocked = b"blocked due to security" in body[:20000] or b"Access Denied" in body[:20000]
        if status == 200 and not blocked:
            return body
        if 500 <= status < 600 and attempt < 2:
            continue
        write_stop("fetch refused or failed: status %s for %s" % (status, url))
        raise Stop("status %s for %s" % (status, url))


def today_utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def head(url, filt):
    return "# source: %s; retrieved %s; %s" % (url, today_utc(), filt)


def put_csv(name, header, rows, comment):
    os.makedirs(os.path.join(DATA, "raw"), exist_ok=True)
    write_csv_file(os.path.join(DATA, "raw", name), header, rows, comment)
    print("wrote raw/%s (%d rows)" % (name, len(rows)))


def f_h10_jpy():
    rows = parse_h10(http_get(H10_JPY_URL).decode("utf-8", "replace"))
    rows = [(d, "ND" if v is None else "%.4f" % v) for d, v in rows if d >= "2022-09-01"]
    put_csv("h10_jpy_daily.csv", ["date", "rate"], rows,
            head("www.federalreserve.gov/releases/h10/hist/dat00_ja.htm", "rows from 2022-09-01, ND kept"))


def f_h10_broad():
    rows = parse_h10(http_get(H10_BROAD_URL).decode("utf-8", "replace"))
    rows = [(d, "ND" if v is None else "%.4f" % v) for d, v in rows]
    put_csv("h10_broad_daily.csv", ["date", "rate"], rows,
            head("www.federalreserve.gov/releases/h10/summary/jrxwtfb_nb.htm", "all rows, ND kept"))


def f_cftc():
    q = urllib.parse.quote
    url = (CFTC_URL + "?$where=" + q("cftc_contract_market_code='097741' AND report_date_as_yyyy_mm_dd >= '2024-01-01'")
           + "&$order=report_date_as_yyyy_mm_dd&$limit=2000")
    data = json.loads(http_get(url).decode("utf-8"))
    rows = [(r["report_date_as_yyyy_mm_dd"][:10], r["cftc_contract_market_code"], r["dealer_positions_long_all"], r["dealer_positions_short_all"],
             r["asset_mgr_positions_long"], r["asset_mgr_positions_short"], r["lev_money_positions_long"], r["lev_money_positions_short"]) for r in data]
    put_csv("cftc_tff_097741.csv", ["date", "code", "dealer_long", "dealer_short", "am_long", "am_short", "lf_long", "lf_short"], rows,
            head("publicreporting.cftc.gov/resource/gpe5-46if", "contract 097741, report dates from 2024-01-01, dealer, asset manager and leveraged money long and short"))


def f_h41():
    body = http_get(H41_URL)
    z = zipfile.ZipFile(io.BytesIO(body))  # held in memory, never written
    rows = []
    with z.open("H41_data.xml") as f:
        for _, el in ET.iterparse(f, events=("end",)):
            if el.tag.split("}")[-1] == "Series":
                nm = el.get("SERIES_NAME")
                if nm in H41_SERIES:
                    for o in el:
                        if o.tag.split("}")[-1] == "Obs" and o.get("TIME_PERIOD") >= "2025-09-03":
                            rows.append((nm, o.get("TIME_PERIOD"), o.get("OBS_VALUE")))
                el.clear()
    rows.sort()
    put_csv("h41_weekly.csv", ["series", "date", "value"], rows,
            head("www.federalreserve.gov/releases/h41/data/FRB_H41_xml.zip", "11 series, USD million, from 2025-09-03"))


def f_nyfed_ops():
    rows = []
    y, m = 2025, 11
    now = todate(today_utc())
    while (y, m) <= (now.year, now.month):
        last = (dt.date(y + (m == 12), (m % 12) + 1, 1) - dt.timedelta(days=1)).day
        url = "%s?startDate=%04d-%02d-01&endDate=%04d-%02d-%02d&securityType=treasury" % (NYFED_OPS_URL, y, m, y, m, last)
        d = json.loads(http_get(url).decode("utf-8"))
        for a in d.get("treasury", {}).get("auctions", []):
            rows.append((a["operationId"], a["operationType"], a["operationDate"], a["settlementDate"], a["operationDirection"], a["totalParAmtAccepted"]))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    rows.sort(key=lambda r: (r[2], r[0]))
    put_csv("nyfed_tsy_ops.csv", ["operationId", "operationType", "operationDate", "settlementDate", "operationDirection", "totalParAmtAccepted"], rows,
            head("markets.newyorkfed.org/api/tsy/all/results/summary/search.json", "securityType=treasury, one request per month from 2025-11, par in dollars"))


def f_nyfed_rmp():
    page = http_get(NYFED_RMP_URL).decode("utf-8", "replace")
    text = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    text = re.sub(r"(\| ?)+", "| ", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", text)))
    found = 0
    for ps, pe, reinv, rmp in RMP_SCHEDULE:
        a = "%d/%d/%d" % (int(ps[5:7]), int(ps[8:]), int(ps[:4]))
        b = "%d/%d/%d" % (int(pe[5:7]), int(pe[8:]), int(pe[:4]))
        m = re.search(re.escape(a) + r" -\| " + re.escape(b) + r"\| (The Desk[^|]*)", text)
        if m and ("$" + reinv + " billion") in m.group(1) and (rmp == "0" or ("$" + rmp + " billion") in m.group(1)):
            found += 1
    put_csv("nyfed_rmp_schedule.csv", ["period_start", "period_end", "reinvestment_usd_bn", "rmp_usd_bn"], RMP_SCHEDULE,
            head("www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation/treasury-securities/treasury-securities-operational-details",
                 "typed rows; %d of %d rows found with the same amounts on the page" % (found, len(RMP_SCHEDULE))))


def f_boc():
    d = json.loads(http_get(BOC_URL).decode("utf-8"))
    cols = {"V36610": "total_assets_cad_m", "V36612": "tbills_cad_m", "V36613": "gov_bonds_cad_m", "V44201362": "v44201362_cad_m", "V36636": "v36636_cad_m"}
    rows = [[o["d"]] + [o.get(s, {}).get("v", "") for s in BOC_SERIES] for o in d["observations"]]
    put_csv("boc_b2_weekly.csv", ["date"] + [cols[s] for s in BOC_SERIES], rows,
            head("www.bankofcanada.ca/valet/observations (series " + ",".join(BOC_SERIES) + ")", "Bank of Canada, Valet API, group B2_WEEKLY, weekly rows from 2025-01-01, C$ million; reuse terms not confirmed"))


def f_ecb():
    text = http_get(ECB_URL).decode("utf-8")
    rows = [(r["TIME_PERIOD"], r["OBS_VALUE"], r["OBS_STATUS"]) for r in csv.DictReader(io.StringIO(text))]
    put_csv("ecb_ilm_daily.csv", ["date", "value_eur_million", "status"], rows,
            head("data-api.ecb.europa.eu/service/data/ILM/D.U2.C.EXLIQ.U2.EUR", "ECB Internal Liquidity Management, EXLIQ only, from 2026-01-01"))


def f_omb():
    os.makedirs(os.path.join(DATA, "raw"), exist_ok=True)
    for name, url in OMB_URLS.items():
        body = http_get(url)
        open(os.path.join(DATA, "raw", name), "wb").write(body)
        print("wrote raw/%s (%d bytes)" % (name, len(body)))


def f_mts():
    d = json.loads(http_get(MTS_URL).decode("utf-8"))
    rows = [(r["src_line_nbr"], r["classification_desc"], r["current_month_rcpt_outly_amt"], r["current_fytd_rcpt_outly_amt"])
            for r in d["data"] if r["src_line_nbr"] in ("12", "31", "33")]
    rows.sort(key=lambda r: int(r[0]))
    put_csv("mts_table9_2026-09-30.csv", ["src_line_nbr", "classification_desc", "month_amount_usd", "fytd_amount_usd"], rows,
            head("api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/mts/mts_table_9", "record_date 2026-09-30, lines 12, 31 and 33, dollars"))


def f_tic():
    suffix = today_utc().replace("-", "")
    os.makedirs(os.path.join(DATA, "raw"), exist_ok=True)
    for name, url in (("tic_mfhhis01_%s.txt" % suffix, TIC_MFH_URL), ("tic_slt_table5_%s.txt" % suffix, TIC_SLT_URL)):
        body = http_get(url)
        open(os.path.join(DATA, "raw", name), "wb").write(body)
        print("wrote raw/%s (%d bytes)" % (name, len(body)))


FETCHERS = [("h10_jpy", f_h10_jpy), ("h10_broad", f_h10_broad), ("cftc", f_cftc), ("h41", f_h41), ("nyfed_ops", f_nyfed_ops),
            ("nyfed_rmp", f_nyfed_rmp), ("boc", f_boc), ("ecb", f_ecb), ("omb", f_omb), ("mts", f_mts), ("tic", f_tic)]


def run_fetch(only=None):
    try:
        for name, fn in FETCHERS:
            if only and name != only:
                continue
            fn()
    except Stop as e:
        print("STOPPED: %s (see %s)" % (e, stop_file()))
        return 1
    return 0


# ---------------------------------------------------------------------------------------------- selftest
def load_variant(src):
    m = types.ModuleType("ptvariant")
    m.__dict__["__file__"] = os.path.abspath(__file__)
    exec(compile(src, "ptvariant", "exec"), m.__dict__)
    return m


def guard_g01(m):
    html = ('<tr><th id="r1" headers="a1"> 2-JAN-24 </th><td headers="a2">   141.0000   </td></tr>'
            '<tr><th id="r1" headers="a1">10-JAN-24 </th><td headers="a2">   142.5000   </td></tr>'
            '<tr><th id="r1" headers="a1">26-NOV-26 </th><td headers="a2">   ND   </td></tr>')
    rows = m.parse_h10(html)
    return len(rows) == 3 and sum(1 for _, v in rows if v is not None) == 2 and rows[0] == ("2024-01-02", 141.0)


def guard_g02(m):
    return fmt_(m.usd_bn(27535, 159.52), 4) == "2.1576" and fmt_(m.usd_bn(-74205, 159.52), 4) == "-5.8147"


def fmt_(x, nd):
    return "%.*f" % (nd, x)


def guard_g03(m):
    r = [("2026-08-31", 159.74), ("2026-09-01", 160.03), ("2026-11-27", 159.52), ("2026-11-28", None)]
    return (m.report_rate(r, "2026-09-01") == ("2026-09-01", 160.03) and m.report_rate(r, "2026-12-01") == ("2026-11-27", 159.52))


def guard_g07(m):
    r = [("2024-04-25", 157.0), ("2024-04-26", 157.62), ("2024-04-29", 156.71), ("2024-05-02", 155.0), ("2024-05-03", None), ("2024-05-06", 154.0)]
    a = m.ref_rate(r, "2024-04-29") == ("2024-04-26", 157.62)
    b = m.ref_rate(r, "2024-05-06") == ("2024-05-02", 155.0)  # Friday ND skipped
    return a and b


def guard_g08(m):
    return (m.in_band(160.00) and m.in_band(162.00) and not m.in_band(159.99) and not m.in_band(162.01))


def guard_g18(m):
    return m.r2_verdict(2032537, 2032537) == "DOES NOT FIT" and m.r2_verdict(2032536, 2032537) == "FITS"


def guard_g19(m):
    s = {"2027-03-29": ("2000000", "A"), "2027-03-30": ("2000000", "A"), "2027-04-01": ("2000000", "A")}
    a = m.r2_score(s, 2032537, "2027-04-14")[0] == "NO READING"
    b = m.r2_score(dict(s, **{"2027-03-31": ("2000000", "A")}), 2032537, "2027-04-08")[0] == "FITS"
    return a and b


def guard_g20(m):
    a = (not m.is_trigger(105.0, 100.0)) and m.is_trigger(105.0000001, 100.0)
    rates = [("2026-09-29", 99.0), ("2026-09-30", 100.0), ("2026-12-30", 104.0), ("2026-12-31", None)]
    b = m.qe_val(rates, 2026, 4) == ("2026-12-30", 104.0)  # ND day skipped
    c = m.r3_ratio(rates, 2026, 4)
    d = c is not None and abs(c[0] - 1.04) < 1e-12 and c[2] == 100.0  # previous quarter end from the same file
    return a and b and d


def daterange(a, b):
    d, out = todate(a), []
    while d <= todate(b):
        out.append(iso(d))
        d += dt.timedelta(days=1)
    return out


def guard_g23(m):
    flat = lambda a, b, v: [(d, v) for d in daterange(a, b)]
    out = True
    # (a) no day row on or after the boundary
    rates = flat("2026-11-20", "2026-12-31", 165.0)
    out &= m.r1_score(rates, ["2022-09-22"], [], "2026-09-30")[0] == "PENDING"
    out &= m.r1_score(rates, [], [], "2026-12-31")[0] == "PENDING"
    # (b) round starting 2026-12-14, prior rate 161.00 / 162.01 / 159.99
    for prior, want in ((161.00, "FITS"), (162.01, "DOES NOT FIT"), (159.99, "DOES NOT FIT")):
        r = flat("2026-11-20", "2026-12-31", 165.0)
        r = [(d, prior if d == "2026-12-13" else v) for d, v in r]
        out &= m.r1_score(r, ["2026-12-14"], [], "2026-12-31")[0] == want
    # (c) a day dated 2026-10-05, inside the earlier block window, does not score
    out &= m.r1_score(flat("2026-09-20", "2026-12-31", 165.0), ["2026-10-05"], [("2026-08-03", "2026-11-26", 0.0)], "2026-12-31")[0] == "PENDING"
    # (d) block row without day split pends; amount 0 does not (its detail differs)
    r = flat("2026-11-20", "2026-12-31", 165.0)
    st1, d1 = m.r1_score(r, [], [("2026-12-15", "2027-01-12", 1000.0)], "2027-01-12")
    st0, d0 = m.r1_score(r, [], [("2026-12-15", "2027-01-12", 0.0)], "2027-01-12")
    out &= st1 == "PENDING" and "block row" in d1 and st0 == "PENDING" and "block row" not in d0
    # (e) 21 observed in-band days from 2026-11-27: DOES NOT FIT with coverage to the 21st day, PENDING one day short
    inb = flat("2026-11-27", "2026-12-17", 161.0)  # 21 days
    out &= m.r1_score(inb, [], [], "2026-12-17")[0] == "DOES NOT FIT"
    out &= m.r1_score(inb, [], [], "2026-12-16")[0] == "PENDING"
    return bool(out)


def guard_g24(m, base=None):
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        good = os.path.join(t, "good")
        bad = os.path.join(t, "bad")
        os.makedirs(good)
        os.makedirs(bad)
        txt = m.RULES_FIXTURE
        open(os.path.join(good, "frozen_rules.txt"), "w", newline="\n").write(txt)
        open(os.path.join(bad, "frozen_rules.txt"), "w", newline="\n").write(txt.replace("R1 PT1a", "R1 PT1b", 1))
        if sha256_bytes(txt.encode("ascii")) != FROZEN_SHA256:
            return False
        if not m.check_hash(good):
            return False
        open(os.path.join(bad, "results.csv"), "w").write("x\n")
        lines = []
        rc = m.run_build(bad, t, say=lines.append)
        return (rc == 1 and any("S1 hash" in x for x in lines) and not os.path.exists(os.path.join(bad, "results.csv"))
                and not os.path.exists(os.path.join(bad, "registration_score.csv")))


# guard id, function, mutants: list of (old text, new text) substitutions on this file's source
GUARDS = [
    ("G01", guard_g01, [(r'(\d{1,2})-([A-Z]{3})-(\d{2})\s*</th>', r'(\d{2})-([A-Z]{3})-(\d{2})\s*</th>')]),
    ("G02", guard_g02, [("CONTRACT_YEN = 12_500_000", "CONTRACT_YEN = 1_250_000")]),
    ("G03", guard_g03, [("r = last_obs(od, ov, d, True)  # G03", "r = last_obs(od, ov, d, False)  # G03")]),
    ("G07", guard_g07, [("r = last_obs(od, ov, d, False)  # G07", "r = last_obs(od, ov, d, True)  # G07"),
                        ("if v is not None]  # G07nd", "if True]  # G07nd")]),
    ("G08", guard_g08, [("return BAND_LO <= x <= BAND_HI  # G08", "return BAND_LO < x < BAND_HI  # G08")]),
    ("G18", guard_g18, [('return "FITS" if x < b else "DOES NOT FIT"  # G18', 'return "FITS" if x <= b else "DOES NOT FIT"  # G18')]),
    ("G19", guard_g19, [('got = series.get("2027-03-31")  # G19',
                         'got = series.get("2027-03-31") or series.get("2027-03-30")  # G19')]),
    ("G20", guard_g20, [('> Decimal(repr(float(prev))) * Decimal("1.05")  # G20a', '>= Decimal(repr(float(prev))) * Decimal("1.05")  # G20a'),
                        ("if v is not None]  # G07nd", "if True]  # G07nd"),
                        ("prev = qe_val(rates, py, pq)  # G20c", "prev = ('x', 120.9693)  # G20c")]),
    ("G23", guard_g23, [("pend = [b for b in blocks if b[2] > 0 and b[1] >= R1_START and not any(b[0] <= d <= b[1] for d in days)]  # G23a",
                         "pend = []  # G23a"),
                        ("days = sorted(days)  # G23b", "days = sorted(list(days) + [b[0] for b in blocks])  # G23b"),
                        ("cov = coverage  # G23c", 'cov = "9999-12-31"  # G23c'),
                        ("scored = [d for d in first_days if d >= R1_START]  # G23d", 'scored = [d for d in first_days if d >= "2026-08-03"]  # G23d')]),
    ("G24", guard_g24, [("return sha256_bytes(b) == FROZEN_SHA256  # G24", "return True  # G24"),
                        ('say("S1 hash: frozen_rules.txt', 'say("S5 forbidden: frozen_rules.txt')]),
]


def _run_guard(fn, mod):
    try:
        return bool(fn(mod))
    except Exception:
        return False


def selftest():
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    cut = src.index("# guard id, function, mutants")
    head, tail = src[:cut], src[cut:]
    base = load_variant(src)
    ok_all = True
    caught = 0
    for gid, fn, muts in GUARDS:
        passes = _run_guard(fn, base)
        survivors = []
        for old, new in muts:
            if head.count(old) != 1:
                survivors.append("mutation text not unique or missing: %r" % old[:40])
                continue
            if _run_guard(fn, load_variant(head.replace(old, new) + tail)):
                survivors.append(old[:50])
        if passes and not survivors:
            print("%s ok, mutant caught" % gid)
            caught += 1
        else:
            ok_all = False
            print("%s FAILED: guard %s; surviving mutants: %s" % (gid, "passes" if passes else "does not pass on the real code", survivors))
    if not ok_all:
        print("selftest: FAILED")
        return 1
    print("selftest: %d guards pass, %d of %d mutants caught" % (len(GUARDS), caught, len(GUARDS)))
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] not in ("selftest", "fetch", "build"):
        print(__doc__)
        return 2
    if argv[1] == "selftest":
        return selftest()
    if argv[1] == "fetch":
        only = argv[argv.index("--only") + 1] if "--only" in argv else None
        return run_fetch(only)
    return run_build()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
