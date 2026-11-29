#!/usr/bin/env python3
"""
Pre-registered Primary Dealer Flows test (DF1) — exact implementation of
`_research/2026-11-29-DF1-Dealer-Flows-Preregistration.md` (version 3).

Modes:
  selftest                       Run offline synthetic verification and mutant suite.
  fetch [--cap-asof YYYY-MM-DD]  Fetch NY Fed PD, Treasury Par Curve, and FiscalData
        [--no-cap]               auctions. Default cap is 2026-11-11 (primary-dealer
                                 rows with asofdate > cap are discarded in memory
                                 before anything is written or printed).
  build                          Offline build from data/df1_dealer_flows/raw/ to
                                 results.csv, registration_score.csv, and checks.csv.

AMBIGUITIES (every place where an interpretation was chosen, tied to the spec v3 text):

1. First SBN2024 report week span (index 0, 2024-07-03):
   Spec: "A report week's span is the day after the previous as-of date to its own
   as-of date." and "The report week runs Thursday to Wednesday."
   Choice: Because SBN2024 starts on 2024-07-03 with no prior as-of date in the series
   break, index 0 uses the standard 7-day Thursday-to-Wednesday span
   `(asof_0 - 6 days)` through `asof_0` inclusive for session counting and auction-week
   matching. Position changes at index 0 remain uncomputable (no prior SBN2024 level).

2. Master report-week calendar across the 26 NY Fed series:
   Spec: "Report weeks are the as-of dates the API publishes, in order."
   Choice: The ordered report-week calendar is the sorted union of all distinct
   `asofdate` values across all fetched SBN2024 series. If an individual series omits a
   date present in the union, that series's value on that date is treated as missing.

3. Resolving the secondary (18 Nov) and primary (25 Nov) window as-of dates:
   Spec: "The 'week ending 11 November' is the latest as-of date on or before
   11 November 2026, whatever its label." and "Primary window: the report week ending
   25 November. Secondary window: the week ending 18 November."
   Choice: Applying the same label-agnostic rule to all three dates: yardstick end
   ("week ending 11 November") = latest as-of date <= 2026-11-11; secondary window =
   latest as-of date in (2026-11-11, 2026-11-18]; primary window = latest as-of date
   in (2026-11-18, 2026-11-25].

4. T1 per-session level yardstick sample vs. T1 trading ratio yardstick sample:
   Spec: "All: every report week with a computable value from the start of SBN2024 to
   the week ending 11 November 2026. Auction weeks (T1 only): the report weeks whose
   span contains both the 2-year note and the 5-year note auction of their month..."
   and "T1 | Treasury trading with others (PDGSWOEXT): the trading ratio is High on the
   auction-week yardstick AND the per-session level is High on the same yardstick".
   Choice: "the same yardstick" refers to the auction-week yardstick (as opposed to
   all-weeks), and each component uses every auction week up to the week ending
   11 November 2026 for which that component itself has a computable value. Thus T1
   per-session level uses all valid auction weeks from July 2024 through 11 November
   2026 (~28 weeks, matching the spec's "about 28 auction weeks for T1"), while T1
   trading ratio uses the subset with a valid 13-week baseline w-14..w-2 (~25 weeks).

5. Gap > 8 days for non-baseline single-week measures (position changes and levels):
   Spec: "If any of those 13 weeks is missing, null or dropped, or two consecutive
   as-of dates among w-14 to w are more than 8 days apart, week w is dropped
   (yardstick) or NO READING (scored)." and "Corporate position change = the change
   from the previous as-of date in the sum of the four buckets, each read as a level."
   Choice (revised by the supervisor, 29 Nov, after Grok's code review): the >8-day gap
   rule is applied only where version 3 puts it, to baseline ratios (w-14..w). It is NOT
   applied to the per-session trading level or to the corporate position change, which
   version 3 defines without it. The first build had applied it there too. No week in
   SBN2024 to 11 Nov 2026 has a gap over 8 days, so the change does not move any
   yardstick on that data. A prior week w-1 with < 3 sessions does not invalidate
   `level[w] - level[w-1]` so long as `level[w-1]` is non-null (positions are stocks).
   T2 (also revised): FIRED when the sum is High and at least one leg is High, even if
   the other leg is unavailable; NO READING only when that leaves the rule unsettled.

6. Zero baseline mean in ratio measures:
   Spec: "Trading ratio = per-session value divided by the baseline mean of per-session
   values. ... fails ratio = that sum divided by the baseline mean of sums."
   Choice: If the 13-week baseline mean equals 0.0, the ratio is treated as
   uncomputable (dropped from yardstick / NO READING if scored).

7. Multi-condition scored lines (T1, T2) when one component is NO READING:
   Spec: "A line fires only if every condition in its rule holds."
   Choice: If any required component of T1 (trading ratio or per-session level) or T2
   (sum fails ratio, FTD leg ratio, or FTR leg ratio) is NO READING, the scored line
   records NO READING rather than NOT_FIRED.

8. Brier score when any scored line is PENDING or NO READING:
   Spec: "The published result is each line's fire bit, and the Brier score of the four
   credences against those bits. No line is quoted without the other three." and
   "Before the week ending 25 November is in the file, every scored line records
   PENDING; the script scores once, when it is."
   Choice: Brier score = mean((credence_i - fire_bit_i)^2) over T1, T2, C2, C3 with
   fire_bit = 1 for FIRED and 0 for NOT_FIRED. The Brier score cell is blank whenever
   any of the four lines is PENDING or NO READING.

9. Identity tolerance "number of parts":
   Spec: "Two identities are REPORTED, never used to stop the build or to drop a week:
   PDGSWOEXTTOT against PDGSIDBEXT plus PDGSWOEXT, and PDPOSGST-TOT against bills
   (PDPOSGS-B), FRNs (PDPOSGS-BFRN) and the seven coupon buckets. Tolerance is
   $1 million times the number of parts."
   Choice: "number of parts" is the count of summand parts on the component side:
   2 parts for Identity 1 (`PDGSIDBEXT + PDGSWOEXT`, tolerance $2 million) and 9 parts
   for Identity 2 (`PDPOSGS-B`, `PDPOSGS-BFRN`, and the 7 `PDPOSGSC-*` buckets,
   tolerance $9 million). Discrepancy is `abs(total - sum(parts))`, within tolerance
   iff `<= tolerance`.

10. Reported-no-verdict series measures and PENDING status:
    Spec: "Every Treasury position bucket, change and percentile; Treasury trading
    total and with inter-dealer brokers; fails to deliver and to receive separately;
    corporate fails (PDFTD-CS, PDFTR-CS); T1 on the all-weeks yardstick; both windows
    for every line; the two identities."
    Choice: Trading series (`PDGSWOEXT`, `PDGSWOEXTTOT`, `PDGSIDBEXT`, `PDWOCS`) are
    reported as both trading ratio and per-session level on `all_weeks` (and
    `PDGSWOEXT` additionally on `auction_weeks`), for both primary and secondary
    windows. Fails series (`PDFTD-USTET + PDFTR-USTET`, `PDFTD-USTET`, `PDFTR-USTET`,
    `PDFTD-CS + PDFTR-CS`, `PDFTD-CS`, `PDFTR-CS`) are reported as fails ratios on
    `all_weeks` for both windows. Position series (IG corp 4-bucket sum, below-IG corp
    4-bucket sum, and all 10 Treasury position series) are reported as weekly changes on
    `all_weeks` for both windows. When a window's as-of row is absent from the raw
    files, its lines record PENDING with blank value and percentile.

11. Auction-month coverage check range:
    Spec: "Auction weeks (T1 only): the report weeks whose span contains both the
    2-year note and the 5-year note auction of their month, by auction date (FiscalData
    auctions_query, actual results; for a month not yet in that file, Treasury's
    tentative schedule)."
    Choice (revised 29 Nov after Grok's code review): every calendar month from 2024-07
    through the yardstick-end month must have both a 2-Year and a 5-Year fixed-rate,
    non-TIPS Treasury Note auction date from FiscalData or the frozen fallback table
    (which fills only a tenor FiscalData lacks); otherwise `build` stops and names the
    missing month(s). June 2024
    (touched only by the pre-July-1 tail of 2024-07-03's inferred 7-day span) is
    outside the `auction_date:gte:2024-07-01` query window and is not required.

12. Exact rational comparison for the >= 0.90 High threshold:
    Spec: "Percentile of a value x = (number of yardstick values less than or equal to
    x) / (number of yardstick values), the scored week excluded, no interpolation. High
    means at or above 0.90."
    Choice: High is evaluated via exact integer arithmetic `count * 10 >= 9 * n`
    (mathematically equivalent to `count / n >= 0.90`) so IEEE 754 floating-point
    rounding cannot misclassify an exact 0.90 boundary.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import json
import math
from pathlib import Path
import sys
import tempfile
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Constants and fixed specification tables
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "df1_dealer_flows"
RAW_DIR = DATA_DIR / "raw"

DEFAULT_CAP_ASOF = "2026-11-11"
YARDSTICK_END_TARGET = date(2026, 11, 11)
SECONDARY_TARGET = date(2026, 11, 18)
PRIMARY_TARGET = date(2026, 11, 25)
SBN2024_START_MONTH = (2024, 7)

USER_AGENT = (
    "Mozilla/5.0 (compatible; ThirdDerivativeResearch/1.0; non-commercial research)"
)
REQUEST_INTERVAL_SEC = 1.05
REQUEST_TIMEOUT_SEC = 60

NYFED_URL_TEMPLATE = (
    "https://markets.newyorkfed.org/api/pd/get/SBN2024/timeseries/{key}.json"
)
TREASURY_PAR_URL_TEMPLATE = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve"
    "&field_tdr_date_value={year}&page&_format=csv"
)
TREASURY_PAR_YEARS = (2024, 2025, 2026)
FISCALDATA_AUCTIONS_URL = (
    "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/"
    "accounting/od/auctions_query?filter=auction_date:gte:2024-07-01,"
    "security_type:eq:Note&fields=auction_date,security_term,floating_rate,inflation_index_security"
    "&page[size]=1000&sort=auction_date"
)

# Frozen fallback table for months missing from FiscalData auctions_query.
# November 2026: U.S. Treasury Tentative Auction Schedule for Q4 2026 (cited in the pre-registration, version 3).
# October 2026 (added by the supervisor, 29 Nov 2026): FiscalData's file then ended at 23 Oct and held only the 5-year
# TIPS of 22 Oct; the nominal 2-Year (26 Oct, CUSIP 91282CRU7) and 5-Year (27 Oct, CUSIP 91282CRT0) auction dates are
# from TreasuryDirect's securities search (treasurydirect.gov/TA_WS/securities/search), which also confirms November.
AUCTION_FALLBACK: Dict[Tuple[int, int], Dict[str, date]] = {
    (2026, 10): {
        "2-Year": date(2026, 10, 26),
        "5-Year": date(2026, 10, 27),
    },
    (2026, 11): {
        "2-Year": date(2026, 11, 23),
        "5-Year": date(2026, 11, 24),
    },
}

# NY Fed Primary Dealer SBN2024 series keys named in the specification.
IG_CORP_POS_KEYS = (
    "PDPOSCSBND-L13",
    "PDPOSCSBND-G13",
    "PDPOSCSBND-G5L10",
    "PDPOSCSBND-G10",
)
BELOW_IG_CORP_POS_KEYS = (
    "PDPOSCSBND-BELL13",
    "PDPOSCSBND-BELG13",
    "PDPOSCSBND-BELG5L10",
    "PDPOSCSBND-BELG10",
)
UST_POS_PART_KEYS = (
    "PDPOSGS-B",
    "PDPOSGS-BFRN",
    "PDPOSGSC-L2",
    "PDPOSGSC-G2L3",
    "PDPOSGSC-G3L6",
    "PDPOSGSC-G6L7",
    "PDPOSGSC-G7L11",
    "PDPOSGSC-G11L21",
    "PDPOSGSC-G21",
)
# TIPS position buckets. Despite its catalogue label ("excluding TIPS"), PDPOSGST-TOT equals the
# nine nominal parts plus these four buckets to the dollar in all 124 weeks 3 Jul 2024 - 11 Nov 2026
# (supervisor check, 29 Nov, data capped at 11 Nov). Identity 3 reports that closure; Identity 2
# stays as pre-registered.
UST_TIPS_POS_KEYS = (
    "PDPOSTIPS-L2",
    "PDPOSTIPS-G2",
    "PDPOSTIPS-G6L11",
    "PDPOSTIPS-G11",
)
UST_POS_ALL_KEYS = ("PDPOSGST-TOT",) + UST_POS_PART_KEYS + UST_TIPS_POS_KEYS

NYFED_KEYS: Tuple[str, ...] = (
    # Treasury trading (with others, total, inter-dealer brokers for identity & report)
    "PDGSWOEXT",
    "PDGSWOEXTTOT",
    "PDGSIDBEXT",
    # Treasury fails (deliver, receive)
    "PDFTD-USTET",
    "PDFTR-USTET",
    # Corporate trading with others
    "PDWOCS",
    # Corporate fails (reported, no verdict)
    "PDFTD-CS",
    "PDFTR-CS",
) + IG_CORP_POS_KEYS + BELOW_IG_CORP_POS_KEYS + UST_POS_ALL_KEYS

SCORED_CREDENCES: Dict[str, float] = {
    "T1": 0.45,
    "T2": 0.25,
    "C2": 0.35,
    "C3": 0.35,
}

# Identity definitions: (id, total_key, part_keys, description)
# Tolerance = $1 million * len(part_keys)
IDENTITIES: Tuple[Tuple[str, str, Tuple[str, ...], str], ...] = (
    (
        "identity_1_ust_trading",
        "PDGSWOEXTTOT",
        ("PDGSIDBEXT", "PDGSWOEXT"),
        "PDGSWOEXTTOT vs PDGSIDBEXT + PDGSWOEXT",
    ),
    (
        "identity_2_ust_positions",
        "PDPOSGST-TOT",
        UST_POS_PART_KEYS,
        "PDPOSGST-TOT vs bills + FRNs + 7 coupon buckets",
    ),
    (
        "identity_3_ust_positions_incl_tips",
        "PDPOSGST-TOT",
        UST_POS_PART_KEYS + UST_TIPS_POS_KEYS,
        "PDPOSGST-TOT vs bills + FRNs + 7 coupon buckets + 4 TIPS buckets (added 29 Nov, after registration)",
    ),
)


# ---------------------------------------------------------------------------
# Rule configuration (defaults = exact spec; overrides used only by selftest mutants)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RuleConfig:
    baseline_start_lag: int = 14
    baseline_end_lag: int = 2
    max_gap_days: int = 8
    min_sessions: int = 3
    percentile_mode: str = "exact"  # "exact" or "interpolated" (mutant)
    include_scored_in_yardstick: bool = False
    null_as_zero: bool = False
    t1_require_level: bool = True
    t2_require_leg: bool = True
    count_early_closes: bool = True
    include_nov18_in_primary_baseline: bool = False
    check_gaps: bool = True
    auction_require_both: bool = True


DEFAULT_RULES = RuleConfig()


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class Dataset:
    # Mapping key -> {asof_date: Optional[float]}
    series: Dict[str, Dict[date, Optional[float]]]
    # Raw string values kept for suppressed/missing counts: key -> {asof_date: str}
    raw_values: Dict[str, Dict[date, str]]
    # Dates with a row in Treasury Daily Par Yield Curve CSV
    par_curve_dates: Set[date]
    # Optional early-close dates (synthetic fixtures only, for mutant testing)
    early_close_dates: Set[date]
    # FiscalData auction rows: list of dicts with auction_date, security_term, floating_rate
    auction_rows: List[Dict[str, Any]]
    # Cap metadata from fetch_log.csv if present
    fetch_cap_asof: Optional[str] = None


class MissingAuctionMonthError(RuntimeError):
    """Raised when a calendar month in the yardstick range lacks 2y or 5y auctions."""


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

def parse_iso_date(s: str) -> date:
    return date.fromisoformat(s.strip())


def parse_nyfed_value(raw_val: Any, null_as_zero: bool = False) -> Optional[float]:
    if raw_val is None:
        return 0.0 if null_as_zero else None
    s = str(raw_val).strip()
    if s == "" or s == "*" or s.lower() in ("null", "na", "n/a", "none"):
        return 0.0 if null_as_zero else None
    val = float(s.replace(",", ""))
    if not math.isfinite(val):
        return 0.0 if null_as_zero else None
    return val


def parse_treasury_csv_dates(csv_text: str) -> Set[date]:
    dates: Set[date] = set()
    reader = csv.reader(csv_text.splitlines())
    header = next(reader, None)
    if not header:
        return dates
    for row in reader:
        if not row or not row[0].strip():
            continue
        raw_d = row[0].strip().lstrip("\ufeff")
        try:
            d = datetime.strptime(raw_d, "%m/%d/%Y").date()
        except ValueError:
            # Fallback if ISO format ever appears
            d = date.fromisoformat(raw_d)
        dates.add(d)
    return dates


def month_range(start_ym: Tuple[int, int], end_ym: Tuple[int, int]) -> List[Tuple[int, int]]:
    out: List[Tuple[int, int]] = []
    y, m = start_ym
    ey, em = end_ym
    while (y, m) <= (ey, em):
        out.append((y, m))
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


# ---------------------------------------------------------------------------
# Fetch mode (the ONLY network mode)
# ---------------------------------------------------------------------------

class PoliteFetcher:
    """Rate-limited HTTP client with strict no-retry, no-bypass refusal handling."""

    def __init__(self) -> None:
        self._last_req_ts: Optional[float] = None

    def get_bytes(self, url: str) -> Tuple[int, bytes]:
        if self._last_req_ts is not None:
            elapsed = time.monotonic() - self._last_req_ts
            wait = REQUEST_INTERVAL_SEC - elapsed
            if wait > 0:
                time.sleep(wait)
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json, text/csv, */*",
            },
            method="GET",
        )
        self._last_req_ts = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SEC) as resp:
                status = getattr(resp, "status", resp.getcode())
                body = resp.read()
        except urllib.error.HTTPError as exc:
            print(
                f"FETCH REFUSED/ERROR: HTTP {exc.code} for {url}",
                file=sys.stderr,
            )
            sys.exit(1)
        except urllib.error.URLError as exc:
            print(
                f"FETCH NETWORK ERROR: {exc.reason} for {url}",
                file=sys.stderr,
            )
            sys.exit(1)
        except OSError as exc:
            print(
                f"FETCH OS/TIMEOUT ERROR: {exc} for {url}",
                file=sys.stderr,
            )
            sys.exit(1)

        if status != 200:
            print(
                f"FETCH REFUSED/ERROR: HTTP {status} for {url}",
                file=sys.stderr,
            )
            sys.exit(1)
        return status, body


def cmd_fetch(cap_asof: Optional[date], no_cap: bool) -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    cap_label = "NONE" if no_cap else cap_asof.isoformat()  # type: ignore[union-attr]
    fetcher = PoliteFetcher()
    log_rows: List[Dict[str, Any]] = []

    print(f"DF1 fetch starting (cap_asof={cap_label})")

    # 1. New York Fed Primary Dealer SBN2024 series
    for key in NYFED_KEYS:
        url = NYFED_URL_TEMPLATE.format(key=key)
        status, body = fetcher.get_bytes(url)
        fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            print(f"FETCH PARSE ERROR: {exc} for {url}", file=sys.stderr)
            return 1

        ts = payload.get("pd", {}).get("timeseries")
        if not isinstance(ts, list):
            print(
                f"FETCH SHAPE ERROR: missing pd.timeseries list for {url}",
                file=sys.stderr,
            )
            return 1

        # STRICT BLIND CAP: discard rows with asofdate > cap_asof in memory
        # before anything is written or printed.
        kept: List[Dict[str, Any]] = []
        for row in ts:
            asof_str = str(row.get("asofdate", "")).strip()
            if not asof_str:
                continue
            row_date = parse_iso_date(asof_str)
            if not no_cap and cap_asof is not None and row_date > cap_asof:
                continue
            kept.append(
                {
                    "asofdate": row_date.isoformat(),
                    "keyid": row.get("keyid", key),
                    "value": row.get("value"),
                }
            )
        kept.sort(key=lambda r: r["asofdate"])
        last_kept = kept[-1]["asofdate"] if kept else ""

        out_path = RAW_DIR / f"nyfed_{key}.json"
        out_payload = {"pd": {"timeseries": kept}}
        out_path.write_text(
            json.dumps(out_payload, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(
            f"[HTTP {status}] nyfed/{key} rows_kept={len(kept)} "
            f"last_asof_kept={last_kept or 'NONE'} url={url}"
        )
        log_rows.append(
            {
                "fetched_at_utc": fetched_at,
                "source": "nyfed_pd_sbn2024",
                "key": key,
                "url": url,
                "http_status": status,
                "cap_asof": cap_label,
                "rows_kept": len(kept),
                "last_date_kept": last_kept,
                "output_file": out_path.name,
            }
        )

    # 2. U.S. Treasury Daily Treasury Par Yield Curve CSVs (2024, 2025, 2026)
    for year in TREASURY_PAR_YEARS:
        url = TREASURY_PAR_URL_TEMPLATE.format(year=year)
        status, body = fetcher.get_bytes(url)
        fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        csv_text = body.decode("utf-8-sig")
        parsed_dates = parse_treasury_csv_dates(csv_text)
        last_d = max(parsed_dates).isoformat() if parsed_dates else ""
        out_path = RAW_DIR / f"treasury_par_curve_{year}.csv"
        out_path.write_text(csv_text, encoding="utf-8")
        print(
            f"[HTTP {status}] treasury_par/{year} rows_kept={len(parsed_dates)} "
            f"last_date_kept={last_d or 'NONE'} url={url}"
        )
        log_rows.append(
            {
                "fetched_at_utc": fetched_at,
                "source": "treasury_par_yield_curve",
                "key": str(year),
                "url": url,
                "http_status": status,
                "cap_asof": cap_label,
                "rows_kept": len(parsed_dates),
                "last_date_kept": last_d,
                "output_file": out_path.name,
            }
        )

    # 3. Treasury FiscalData Auctions (2-Year and 5-Year Notes)
    all_auction_rows: List[Dict[str, Any]] = []
    page_num = 1
    total_pages = 1
    last_status = 200
    last_fetched_at = ""
    while page_num <= total_pages:
        url = (
            FISCALDATA_AUCTIONS_URL
            if page_num == 1
            else f"{FISCALDATA_AUCTIONS_URL}&page[number]={page_num}"
        )
        status, body = fetcher.get_bytes(url)
        last_status = status
        last_fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            print(f"FETCH PARSE ERROR: {exc} for {url}", file=sys.stderr)
            return 1
        rows = payload.get("data", [])
        if not isinstance(rows, list):
            print(f"FETCH SHAPE ERROR: missing data list for {url}", file=sys.stderr)
            return 1
        all_auction_rows.extend(rows)
        meta = payload.get("meta", {})
        total_pages = int(meta.get("total-pages", 1))
        print(
            f"[HTTP {status}] fiscaldata/auctions page={page_num}/{total_pages} "
            f"rows_kept={len(rows)} url={url}"
        )
        page_num += 1

    auction_dates = [
        str(r.get("auction_date", "")).strip()
        for r in all_auction_rows
        if r.get("auction_date")
    ]
    last_auction = max(auction_dates) if auction_dates else ""
    out_path = RAW_DIR / "fiscaldata_auctions.json"
    out_path.write_text(
        json.dumps({"data": all_auction_rows}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    log_rows.append(
        {
            "fetched_at_utc": last_fetched_at,
            "source": "treasury_fiscaldata_auctions",
            "key": "auctions_query",
            "url": FISCALDATA_AUCTIONS_URL,
            "http_status": last_status,
            "cap_asof": cap_label,
            "rows_kept": len(all_auction_rows),
            "last_date_kept": last_auction,
            "output_file": out_path.name,
        }
    )

    # Write fetch_log.csv only after all requests succeeded.
    log_path = RAW_DIR / "fetch_log.csv"
    fieldnames = [
        "fetched_at_utc",
        "source",
        "key",
        "url",
        "http_status",
        "cap_asof",
        "rows_kept",
        "last_date_kept",
        "output_file",
    ]
    with log_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(log_rows)

    print(
        f"DF1 fetch complete: {len(log_rows)} sources saved to {RAW_DIR} "
        f"(cap_asof={cap_label})"
    )
    return 0


# ---------------------------------------------------------------------------
# Offline raw-file loader
# ---------------------------------------------------------------------------

def load_raw_dataset(raw_dir: Path, cfg: RuleConfig = DEFAULT_RULES) -> Dataset:
    series: Dict[str, Dict[date, Optional[float]]] = {}
    raw_values: Dict[str, Dict[date, str]] = {}

    for key in NYFED_KEYS:
        path = raw_dir / f"nyfed_{key}.json"
        if not path.exists():
            raise FileNotFoundError(f"Missing raw NY Fed file: {path}")
        payload = json.loads(path.read_text(encoding="utf-8"))
        ts = payload.get("pd", {}).get("timeseries", [])
        key_map: Dict[date, Optional[float]] = {}
        raw_map: Dict[date, str] = {}
        for row in ts:
            asof = parse_iso_date(str(row["asofdate"]))
            raw_v = "" if row.get("value") is None else str(row.get("value")).strip()
            raw_map[asof] = raw_v
            key_map[asof] = parse_nyfed_value(row.get("value"), null_as_zero=cfg.null_as_zero)
        series[key] = key_map
        raw_values[key] = raw_map

    par_dates: Set[date] = set()
    for year in TREASURY_PAR_YEARS:
        path = raw_dir / f"treasury_par_curve_{year}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Missing raw Treasury par curve file: {path}")
        par_dates |= parse_treasury_csv_dates(path.read_text(encoding="utf-8-sig"))

    auction_path = raw_dir / "fiscaldata_auctions.json"
    if not auction_path.exists():
        raise FileNotFoundError(f"Missing raw FiscalData auctions file: {auction_path}")
    auction_payload = json.loads(auction_path.read_text(encoding="utf-8"))
    auction_rows = list(auction_payload.get("data", []))

    fetch_cap: Optional[str] = None
    log_path = raw_dir / "fetch_log.csv"
    if log_path.exists():
        with log_path.open("r", newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            caps = {row.get("cap_asof", "") for row in reader if row.get("cap_asof")}
            if len(caps) == 1:
                fetch_cap = next(iter(caps))
            elif caps:
                fetch_cap = ",".join(sorted(caps))

    return Dataset(
        series=series,
        raw_values=raw_values,
        par_curve_dates=par_dates,
        early_close_dates=set(),
        auction_rows=auction_rows,
        fetch_cap_asof=fetch_cap,
    )


# ---------------------------------------------------------------------------
# Core DF1 statistical engine (pure functions, no I/O)
# ---------------------------------------------------------------------------

def get_report_weeks(ds: Dataset) -> List[date]:
    all_dates: Set[date] = set()
    for key_map in ds.series.values():
        all_dates.update(key_map.keys())
    return sorted(all_dates)


def get_week_spans(weeks: Sequence[date]) -> List[Tuple[date, date]]:
    """Return inclusive [span_start, span_end] for each report week."""
    spans: List[Tuple[date, date]] = []
    for i, d in enumerate(weeks):
        if i == 0:
            # Ambiguity 1: first SBN2024 week uses standard 7-day Thu..Wed span.
            spans.append((d - timedelta(days=6), d))
        else:
            spans.append((weeks[i - 1] + timedelta(days=1), d))
    return spans


def count_sessions_per_week(
    spans: Sequence[Tuple[date, date]],
    par_curve_dates: Set[date],
    early_close_dates: Set[date],
    cfg: RuleConfig,
) -> List[int]:
    effective_dates = (
        par_curve_dates
        if cfg.count_early_closes
        else (par_curve_dates - early_close_dates)
    )
    out: List[int] = []
    for start, end in spans:
        cnt = 0
        cur = start
        while cur <= end:
            if cur.weekday() < 5 and cur in effective_dates:
                cnt += 1
            cur += timedelta(days=1)
        out.append(cnt)
    return out


def resolve_window_indices(
    weeks: Sequence[date],
) -> Tuple[Optional[int], Optional[int], Optional[int]]:
    """
    Resolve (yardstick_end_idx, secondary_idx, primary_idx):
    - yardstick_end ("week ending 11 November"): latest as-of date <= 2026-11-11
    - secondary ("week ending 18 November"): latest as-of date in (2026-11-11, 2026-11-18]
    - primary ("week ending 25 November"): latest as-of date in (2026-11-18, 2026-11-25]
    """
    yard_idx: Optional[int] = None
    sec_idx: Optional[int] = None
    pri_idx: Optional[int] = None
    for i, d in enumerate(weeks):
        if d <= YARDSTICK_END_TARGET:
            yard_idx = i
        elif d <= SECONDARY_TARGET:
            sec_idx = i
        elif d <= PRIMARY_TARGET:
            pri_idx = i
    return yard_idx, sec_idx, pri_idx


def build_monthly_auctions(
    auction_rows: Sequence[Dict[str, Any]],
    required_months: Sequence[Tuple[int, int]],
    fallback_table: Dict[Tuple[int, int], Dict[str, date]] = AUCTION_FALLBACK,
) -> Tuple[Dict[Tuple[int, int], Dict[str, List[date]]], List[str]]:
    """
    Parse FiscalData 2-Year and 5-Year fixed-rate Note auctions by (year, month).
    Apply frozen fallback for months missing from FiscalData.
    STOP (raise MissingAuctionMonthError) if any required month lacks 2-Year or 5-Year.
    """
    by_month: Dict[Tuple[int, int], Dict[str, Set[date]]] = {}
    for row in auction_rows:
        term = str(row.get("security_term", "")).strip()
        if term not in ("2-Year", "5-Year"):
            continue
        fr = str(row.get("floating_rate", "")).strip().lower()
        if fr != "no":
            continue
        # TIPS are filed as security_type Note with term 5-Year; they are not the 5-year note auction.
        if str(row.get("inflation_index_security", "No")).strip().lower() == "yes":
            continue
        raw_d = str(row.get("auction_date", "")).strip()
        if not raw_d:
            continue
        ad = parse_iso_date(raw_d)
        ym = (ad.year, ad.month)
        by_month.setdefault(ym, {"2-Year": set(), "5-Year": set()})[term].add(ad)

    fallback_used: List[str] = []
    missing_months: List[str] = []

    for ym in required_months:
        entry = by_month.setdefault(ym, {"2-Year": set(), "5-Year": set()})
        used_fb = False
        if (not entry["2-Year"] or not entry["5-Year"]) and ym in fallback_table:
            fb = fallback_table[ym]
            for term in ("2-Year", "5-Year"):
                if term in fb and not entry[term]:   # only a tenor FiscalData does not have yet
                    entry[term].add(fb[term])
                    used_fb = True
        if used_fb:
            fallback_used.append(f"{ym[0]:04d}-{ym[1]:02d}")
        if not entry["2-Year"] or not entry["5-Year"]:
            missing_terms = [t for t in ("2-Year", "5-Year") if not entry[t]]
            missing_months.append(
                f"{ym[0]:04d}-{ym[1]:02d} (missing: {', '.join(missing_terms)})"
            )

    if missing_months:
        raise MissingAuctionMonthError(
            "STOP: Missing 2-Year/5-Year Treasury Note auction dates in both "
            "FiscalData and fallback table for month(s): " + "; ".join(missing_months)
        )

    out: Dict[Tuple[int, int], Dict[str, List[date]]] = {
        ym: {
            "2-Year": sorted(v["2-Year"]),
            "5-Year": sorted(v["5-Year"]),
        }
        for ym, v in by_month.items()
    }
    return out, fallback_used


def classify_auction_weeks(
    spans: Sequence[Tuple[date, date]],
    monthly_auctions: Dict[Tuple[int, int], Dict[str, List[date]]],
    cfg: RuleConfig,
) -> List[bool]:
    """
    A report week is an auction week iff its span contains BOTH the 2-year note
    and the 5-year note auction of their month.
    """
    flags: List[bool] = []
    for start, end in spans:
        is_auc = False
        for ym, terms in monthly_auctions.items():
            d2s = terms["2-Year"]
            d5s = terms["5-Year"]
            has_2y = any(start <= d <= end for d in d2s)
            has_5y = any(start <= d <= end for d in d5s)
            if cfg.auction_require_both:
                if has_2y and has_5y:
                    is_auc = True
                    break
            else:
                if has_2y or has_5y:
                    is_auc = True
                    break
        flags.append(is_auc)
    return flags


def has_valid_gaps(
    weeks: Sequence[date], start_idx: int, end_idx: int, cfg: RuleConfig
) -> bool:
    if not cfg.check_gaps:
        return True
    for j in range(start_idx + 1, end_idx + 1):
        if (weeks[j] - weeks[j - 1]).days > cfg.max_gap_days:
            return False
    return True


def compute_single_week_per_session(
    weeks: Sequence[date],
    sessions: Sequence[int],
    raw_series: Dict[date, Optional[float]],
    cfg: RuleConfig,
) -> List[Optional[float]]:
    vals: List[Optional[float]] = []
    for i, d in enumerate(weeks):
        if sessions[i] < cfg.min_sessions:
            vals.append(None)
            continue
        # Version 3 applies the >8-day gap rule only to baseline ratios (compute_baseline_ratio_series), not to the
        # per-session level itself (supervisor, after Grok's code review of 29 Nov).
        v = raw_series.get(d)
        if v is None:
            vals.append(None)
            continue
        vals.append(v / float(sessions[i]))
    return vals


def compute_baseline_ratio_series(
    weeks: Sequence[date],
    sessions: Sequence[int],
    base_values: Sequence[Optional[float]],
    cfg: RuleConfig,
    primary_idx: Optional[int] = None,
) -> List[Optional[float]]:
    """
    For each week w:
    - baseline = mean of base_values[w - start_lag .. w - end_lag] (default w-14..w-2, 13 weeks)
    - If any of those 13 weeks is missing, null, or dropped (sessions < 3 or base_values is None),
      or two consecutive as-of dates among w-start_lag..w are > 8 days apart, returns None.
    - Also requires week w itself to have sessions[w] >= 3 and base_values[w] is not None.
    """
    out: List[Optional[float]] = []
    for i in range(len(weeks)):
        start_lag = cfg.baseline_start_lag
        end_lag = cfg.baseline_end_lag
        if cfg.include_nov18_in_primary_baseline and primary_idx is not None and i == primary_idx:
            # Mutant: mistakenly includes w-1 (Nov 18) in the primary baseline (w-13..w-1)
            start_lag = 13
            end_lag = 1

        if i < start_lag:
            out.append(None)
            continue
        if sessions[i] < cfg.min_sessions or base_values[i] is None:
            out.append(None)
            continue
        if not has_valid_gaps(weeks, i - start_lag, i, cfg):
            out.append(None)
            continue

        window_vals: List[float] = []
        valid = True
        for k in range(i - start_lag, i - end_lag + 1):
            if sessions[k] < cfg.min_sessions or base_values[k] is None:
                valid = False
                break
            window_vals.append(base_values[k])  # type: ignore[arg-type]
        if not valid or not window_vals:
            out.append(None)
            continue
        mean_val = sum(window_vals) / float(len(window_vals))
        if mean_val == 0.0:
            out.append(None)
            continue
        out.append(base_values[i] / mean_val)  # type: ignore[operator]
    return out


def compute_fails_base_sum(
    weeks: Sequence[date],
    sessions: Sequence[int],
    leg_a: Dict[date, Optional[float]],
    leg_b: Dict[date, Optional[float]],
    cfg: RuleConfig,
) -> List[Optional[float]]:
    out: List[Optional[float]] = []
    for i, d in enumerate(weeks):
        if sessions[i] < cfg.min_sessions:
            out.append(None)
            continue
        va = leg_a.get(d)
        vb = leg_b.get(d)
        if va is None or vb is None:
            out.append(None)
            continue
        out.append(va + vb)
    return out


def compute_fails_base_single(
    weeks: Sequence[date],
    sessions: Sequence[int],
    leg: Dict[date, Optional[float]],
    cfg: RuleConfig,
) -> List[Optional[float]]:
    out: List[Optional[float]] = []
    for i, d in enumerate(weeks):
        if sessions[i] < cfg.min_sessions:
            out.append(None)
            continue
        out.append(leg.get(d))
    return out


def compute_bucket_sum_change(
    weeks: Sequence[date],
    sessions: Sequence[int],
    series: Dict[str, Dict[date, Optional[float]]],
    bucket_keys: Sequence[str],
    cfg: RuleConfig,
) -> List[Optional[float]]:
    """
    Weekly change = sum(buckets at w) - sum(buckets at w-1).
    Any null/missing bucket at w or w-1 makes the change None (never zero unless mutant).
    A week with < 3 sessions or gap > 8 days from w-1 is None.
    """
    sums: List[Optional[float]] = []
    for d in weeks:
        total = 0.0
        ok = True
        for k in bucket_keys:
            v = series[k].get(d)
            if v is None:
                if cfg.null_as_zero:
                    v = 0.0
                else:
                    ok = False
                    break
            total += v
        sums.append(total if ok else None)

    changes: List[Optional[float]] = [None]
    for i in range(1, len(weeks)):
        if sessions[i] < cfg.min_sessions:
            changes.append(None)
            continue
        # No gap test here: version 3 gives none for the corporate change (supervisor, after Grok's review).
        if sums[i] is None or sums[i - 1] is None:
            changes.append(None)
            continue
        changes.append(sums[i] - sums[i - 1])  # type: ignore[operator]
    return changes


def compute_percentile(
    x: Optional[float],
    yardstick_vals: Sequence[float],
    cfg: RuleConfig,
) -> Tuple[Optional[float], Optional[bool], int]:
    """
    Percentile = count(y <= x) / n, scored week excluded, no interpolation.
    High iff count * 10 >= 9 * n (exact rational >= 0.90).
    Returns (percentile, is_high, n).
    """
    vals = list(yardstick_vals)
    if x is None:
        return None, None, len(vals)
    if cfg.include_scored_in_yardstick:
        vals.append(x)
    n = len(vals)
    if n == 0:
        return None, None, 0

    if cfg.percentile_mode == "exact":
        count_le = sum(1 for y in vals if y <= x)
        pct = count_le / float(n)
        is_high = (count_le * 10) >= (9 * n)
        return pct, is_high, n

    if cfg.percentile_mode == "interpolated":
        # Mutant: linear interpolation on sorted yardstick values (0..(n-1) rank scale)
        s = sorted(vals)
        if n == 1:
            pct = 1.0 if x >= s[0] else 0.0
        elif x <= s[0]:
            pct = 0.0
        elif x >= s[-1]:
            pct = 1.0
        else:
            # Find position with linear interpolation
            idx = 0
            while idx + 1 < n and s[idx + 1] < x:
                idx += 1
            if s[idx + 1] == x:
                # rightmost equal
                r = idx + 1
                while r + 1 < n and s[r + 1] == x:
                    r += 1
                pct = r / float(n - 1)
            else:
                frac = (x - s[idx]) / (s[idx + 1] - s[idx])
                pct = (idx + frac) / float(n - 1)
        return pct, (pct >= 0.90), n

    raise ValueError(f"Unknown percentile_mode: {cfg.percentile_mode}")


def collect_yardstick_values(
    values: Sequence[Optional[float]],
    yardstick_end_idx: Optional[int],
    exclude_idx: Optional[int],
    auction_flags: Optional[Sequence[bool]] = None,
) -> List[float]:
    if yardstick_end_idx is None:
        return []
    out: List[float] = []
    for i in range(0, yardstick_end_idx + 1):
        if exclude_idx is not None and i == exclude_idx:
            continue
        if auction_flags is not None and not auction_flags[i]:
            continue
        v = values[i]
        if v is not None:
            out.append(v)
    return out


# ---------------------------------------------------------------------------
# Full evaluation & report builder (pure, used by both `build` and `selftest`)
# ---------------------------------------------------------------------------

@dataclass
class BuildOutput:
    results_rows: List[Dict[str, Any]]
    score_rows: List[Dict[str, Any]]
    checks_rows: List[Dict[str, Any]]
    summary: Dict[str, Any]


def fmt_num(v: Optional[float], digits: int = 6) -> str:
    if v is None:
        return ""
    return f"{v:.{digits}f}"


def evaluate_dataset(
    ds: Dataset,
    cfg: RuleConfig = DEFAULT_RULES,
    fallback_table: Dict[Tuple[int, int], Dict[str, date]] = AUCTION_FALLBACK,
) -> BuildOutput:
    weeks = get_report_weeks(ds)
    if not weeks:
        raise RuntimeError("No report weeks found in dataset.")
    spans = get_week_spans(weeks)
    sessions = count_sessions_per_week(spans, ds.par_curve_dates, ds.early_close_dates, cfg)
    yard_idx, sec_idx, pri_idx = resolve_window_indices(weeks)

    # Determine required months for auction coverage check:
    # From SBN2024 start (2024-07) through the latest report week month
    # (and at least through yardstick_end month if present).
    # Coverage is required only through the yardstick-end month: the auction-week yardstick stops at 11 November
    # (supervisor, after Grok's review). Without a yardstick end, fall back to the last week.
    end_d = weeks[yard_idx] if yard_idx is not None else weeks[-1]
    req_end_ym = (end_d.year, end_d.month)
    req_start_ym = SBN2024_START_MONTH if SBN2024_START_MONTH <= req_end_ym else (weeks[0].year, weeks[0].month)
    required_months = month_range(req_start_ym, req_end_ym)

    monthly_auctions, auction_fallback_used = build_monthly_auctions(
        ds.auction_rows, required_months, fallback_table=fallback_table
    )
    auction_flags = classify_auction_weeks(spans, monthly_auctions, cfg)

    # Precompute all measure time series
    # 1. Trading per session & ratios
    pdgswoext_ps = compute_single_week_per_session(weeks, sessions, ds.series["PDGSWOEXT"], cfg)
    pdgswoext_rat = compute_baseline_ratio_series(weeks, sessions, pdgswoext_ps, cfg, primary_idx=pri_idx)

    pdgswoexttot_ps = compute_single_week_per_session(weeks, sessions, ds.series["PDGSWOEXTTOT"], cfg)
    pdgswoexttot_rat = compute_baseline_ratio_series(weeks, sessions, pdgswoexttot_ps, cfg, primary_idx=pri_idx)

    pdgsidbext_ps = compute_single_week_per_session(weeks, sessions, ds.series["PDGSIDBEXT"], cfg)
    pdgsidbext_rat = compute_baseline_ratio_series(weeks, sessions, pdgsidbext_ps, cfg, primary_idx=pri_idx)

    pdwocs_ps = compute_single_week_per_session(weeks, sessions, ds.series["PDWOCS"], cfg)
    pdwocs_rat = compute_baseline_ratio_series(weeks, sessions, pdwocs_ps, cfg, primary_idx=pri_idx)

    # 2. Treasury fails (sum + legs)
    ust_fails_sum_base = compute_fails_base_sum(
        weeks, sessions, ds.series["PDFTD-USTET"], ds.series["PDFTR-USTET"], cfg
    )
    ust_fails_sum_rat = compute_baseline_ratio_series(
        weeks, sessions, ust_fails_sum_base, cfg, primary_idx=pri_idx
    )
    ust_ftd_base = compute_fails_base_single(weeks, sessions, ds.series["PDFTD-USTET"], cfg)
    ust_ftd_rat = compute_baseline_ratio_series(
        weeks, sessions, ust_ftd_base, cfg, primary_idx=pri_idx
    )
    ust_ftr_base = compute_fails_base_single(weeks, sessions, ds.series["PDFTR-USTET"], cfg)
    ust_ftr_rat = compute_baseline_ratio_series(
        weeks, sessions, ust_ftr_base, cfg, primary_idx=pri_idx
    )

    # 3. Corporate fails (sum + legs, reported no verdict)
    corp_fails_sum_base = compute_fails_base_sum(
        weeks, sessions, ds.series["PDFTD-CS"], ds.series["PDFTR-CS"], cfg
    )
    corp_fails_sum_rat = compute_baseline_ratio_series(
        weeks, sessions, corp_fails_sum_base, cfg, primary_idx=pri_idx
    )
    corp_ftd_base = compute_fails_base_single(weeks, sessions, ds.series["PDFTD-CS"], cfg)
    corp_ftd_rat = compute_baseline_ratio_series(
        weeks, sessions, corp_ftd_base, cfg, primary_idx=pri_idx
    )
    corp_ftr_base = compute_fails_base_single(weeks, sessions, ds.series["PDFTR-CS"], cfg)
    corp_ftr_rat = compute_baseline_ratio_series(
        weeks, sessions, corp_ftr_base, cfg, primary_idx=pri_idx
    )

    # 4. Corporate position 4-bucket sum changes
    ig_corp_chg = compute_bucket_sum_change(weeks, sessions, ds.series, IG_CORP_POS_KEYS, cfg)
    bel_corp_chg = compute_bucket_sum_change(weeks, sessions, ds.series, BELOW_IG_CORP_POS_KEYS, cfg)

    # 5. Treasury position changes (all 10 series)
    ust_pos_chgs: Dict[str, List[Optional[float]]] = {
        k: compute_bucket_sum_change(weeks, sessions, ds.series, (k,), cfg)
        for k in UST_POS_ALL_KEYS
    }

    # Helper to score a single (series, window, yardstick)
    def eval_single(
        values: Sequence[Optional[float]],
        win_idx: Optional[int],
        use_auction_yardstick: bool,
    ) -> Tuple[Optional[float], Optional[float], Optional[bool], int]:
        ys = collect_yardstick_values(
            values,
            yardstick_end_idx=yard_idx,
            exclude_idx=win_idx,
            auction_flags=auction_flags if use_auction_yardstick else None,
        )
        if win_idx is None:
            return None, None, None, len(ys)
        x = values[win_idx]
        pct, is_high, n = compute_percentile(x, ys, cfg)
        return x, pct, is_high, n

    results_rows: List[Dict[str, Any]] = []

    def add_result(
        line_id: str,
        window: str,
        measure: str,
        val: Optional[float],
        yardstick: str,
        n: int,
        pct: Optional[float],
        rule: str,
        status: str,
    ) -> None:
        results_rows.append(
            {
                "id": line_id,
                "window": window,
                "measure": measure,
                "value": fmt_num(val),
                "yardstick": yardstick,
                "n": str(n) if n > 0 else "0",
                "percentile": fmt_num(pct),
                "rule": rule,
                "status": status,
            }
        )

    # -----------------------------------------------------------------------
    # Evaluate scored lines (primary window) + secondary counterparts
    # -----------------------------------------------------------------------
    scored_statuses: Dict[str, str] = {}

    # --- T1 (primary scored, secondary reported) ---
    for win_name, w_idx, is_scored in (
        ("primary", pri_idx, True),
        ("secondary", sec_idx, False),
    ):
        prefix = "T1" if is_scored else "T1s"
        r_val, r_pct, r_high, r_n = eval_single(pdgswoext_rat, w_idx, use_auction_yardstick=True)
        l_val, l_pct, l_high, l_n = eval_single(pdgswoext_ps, w_idx, use_auction_yardstick=True)

        if w_idx is None:
            t1_status = "PENDING"
            r_stat = "PENDING"
            l_stat = "PENDING"
        else:
            r_stat = "NO READING" if r_high is None else ("HIGH" if r_high else "NOT_HIGH")
            l_stat = "NO READING" if l_high is None else ("HIGH" if l_high else "NOT_HIGH")
            if is_scored:
                if cfg.t1_require_level:
                    if r_high is None or l_high is None:
                        t1_status = "NO READING"
                    elif r_high and l_high:
                        t1_status = "FIRED"
                    else:
                        t1_status = "NOT_FIRED"
                else:
                    # Mutant: ratio-only
                    if r_high is None:
                        t1_status = "NO READING"
                    elif r_high:
                        t1_status = "FIRED"
                    else:
                        t1_status = "NOT_FIRED"
            else:
                t1_status = "NO READING" if (r_high is None or l_high is None) else "REPORTED"

        if is_scored:
            scored_statuses["T1"] = t1_status

        add_result(
            prefix,
            win_name,
            "PDGSWOEXT trading ratio AND per-session level",
            r_val,
            "auction_weeks",
            r_n,
            r_pct,
            "ratio>=0.90 AND level>=0.90 (scored)" if is_scored else "reported_no_verdict (was T1s)",
            t1_status,
        )
        add_result(
            f"{prefix}_ratio",
            win_name,
            "PDGSWOEXT trading ratio",
            r_val,
            "auction_weeks",
            r_n,
            r_pct,
            "component>=0.90" if is_scored else "reported_no_verdict",
            r_stat if is_scored else ("PENDING" if w_idx is None else ("NO READING" if r_high is None else "REPORTED")),
        )
        add_result(
            f"{prefix}_level",
            win_name,
            "PDGSWOEXT trading per-session level ($M)",
            l_val,
            "auction_weeks",
            l_n,
            l_pct,
            "component>=0.90" if is_scored else "reported_no_verdict",
            l_stat if is_scored else ("PENDING" if w_idx is None else ("NO READING" if l_high is None else "REPORTED")),
        )

        # Reported, no verdict: T1 on all-weeks yardstick (both windows)
        ra_val, ra_pct, ra_high, ra_n = eval_single(pdgswoext_rat, w_idx, use_auction_yardstick=False)
        la_val, la_pct, la_high, la_n = eval_single(pdgswoext_ps, w_idx, use_auction_yardstick=False)
        add_result(
            f"{prefix}_allweeks_ratio",
            win_name,
            "PDGSWOEXT trading ratio",
            ra_val,
            "all_weeks",
            ra_n,
            ra_pct,
            "reported_no_verdict",
            "PENDING" if w_idx is None else ("NO READING" if ra_high is None else "REPORTED"),
        )
        add_result(
            f"{prefix}_allweeks_level",
            win_name,
            "PDGSWOEXT trading per-session level ($M)",
            la_val,
            "all_weeks",
            la_n,
            la_pct,
            "reported_no_verdict",
            "PENDING" if w_idx is None else ("NO READING" if la_high is None else "REPORTED"),
        )

    # --- T2 (primary scored, secondary reported) ---
    for win_name, w_idx, is_scored in (
        ("primary", pri_idx, True),
        ("secondary", sec_idx, False),
    ):
        prefix = "T2" if is_scored else "T2_sec"
        s_val, s_pct, s_high, s_n = eval_single(ust_fails_sum_rat, w_idx, use_auction_yardstick=False)
        d_val, d_pct, d_high, d_n = eval_single(ust_ftd_rat, w_idx, use_auction_yardstick=False)
        r_val, r_pct, r_high, r_n = eval_single(ust_ftr_rat, w_idx, use_auction_yardstick=False)

        if w_idx is None:
            t2_status = "PENDING"
            s_stat = d_stat = r_stat = "PENDING"
        else:
            s_stat = "NO READING" if s_high is None else ("HIGH" if s_high else "NOT_HIGH")
            d_stat = "NO READING" if d_high is None else ("HIGH" if d_high else "NOT_HIGH")
            r_stat = "NO READING" if r_high is None else ("HIGH" if r_high else "NOT_HIGH")
            if is_scored:
                if cfg.t2_require_leg:
                    # Fires iff the sum is High AND at least one leg is affirmatively High (version 3). An
                    # unavailable leg blocks a verdict only when the other leg does not settle it.
                    if s_high is None:
                        t2_status = "NO READING"
                    elif not s_high:
                        t2_status = "NOT_FIRED"
                    elif d_high is True or r_high is True:
                        t2_status = "FIRED"
                    elif d_high is None or r_high is None:
                        t2_status = "NO READING"
                    else:
                        t2_status = "NOT_FIRED"
                else:
                    # Mutant: sum-only
                    if s_high is None:
                        t2_status = "NO READING"
                    elif s_high:
                        t2_status = "FIRED"
                    else:
                        t2_status = "NOT_FIRED"
            else:
                t2_status = "NO READING" if (s_high is None or d_high is None or r_high is None) else "REPORTED"

        if is_scored:
            scored_statuses["T2"] = t2_status

        add_result(
            prefix,
            win_name,
            "PDFTD-USTET + PDFTR-USTET fails sum ratio AND >=1 leg ratio",
            s_val,
            "all_weeks",
            s_n,
            s_pct,
            "sum>=0.90 AND (ftd>=0.90 OR ftr>=0.90) (scored)" if is_scored else "reported_no_verdict",
            t2_status,
        )
        add_result(
            f"{prefix}_sum_ratio",
            win_name,
            "PDFTD-USTET + PDFTR-USTET fails sum ratio",
            s_val,
            "all_weeks",
            s_n,
            s_pct,
            "component>=0.90" if is_scored else "reported_no_verdict",
            s_stat if is_scored else ("PENDING" if w_idx is None else ("NO READING" if s_high is None else "REPORTED")),
        )
        add_result(
            f"{prefix}_ftd_ratio",
            win_name,
            "PDFTD-USTET fails to deliver ratio",
            d_val,
            "all_weeks",
            d_n,
            d_pct,
            "component>=0.90" if is_scored else "reported_no_verdict",
            d_stat if is_scored else ("PENDING" if w_idx is None else ("NO READING" if d_high is None else "REPORTED")),
        )
        add_result(
            f"{prefix}_ftr_ratio",
            win_name,
            "PDFTR-USTET fails to receive ratio",
            r_val,
            "all_weeks",
            r_n,
            r_pct,
            "component>=0.90" if is_scored else "reported_no_verdict",
            r_stat if is_scored else ("PENDING" if w_idx is None else ("NO READING" if r_high is None else "REPORTED")),
        )

    # --- C2 & C3 (primary scored, secondary reported) ---
    for cid, label, chg_series in (
        ("C2", "IG corporate 4-bucket position sum change ($M)", ig_corp_chg),
        ("C3", "Below-IG corporate 4-bucket position sum change ($M)", bel_corp_chg),
    ):
        for win_name, w_idx, is_scored in (
            ("primary", pri_idx, True),
            ("secondary", sec_idx, False),
        ):
            line_id = cid if is_scored else f"{cid}_sec"
            v, pct, is_high, n = eval_single(chg_series, w_idx, use_auction_yardstick=False)
            if w_idx is None:
                stat = "PENDING"
            elif is_high is None:
                stat = "NO READING"
            elif is_scored:
                stat = "FIRED" if is_high else "NOT_FIRED"
            else:
                stat = "REPORTED"
            if is_scored:
                scored_statuses[cid] = stat
            add_result(
                line_id,
                win_name,
                label,
                v,
                "all_weeks",
                n,
                pct,
                "change>=0.90 (scored)" if is_scored else "reported_no_verdict",
                stat,
            )

    # -----------------------------------------------------------------------
    # Reported, no verdict lines (both windows)
    # -----------------------------------------------------------------------
    reported_series_specs: List[Tuple[str, str, Sequence[Optional[float]]]] = [
        ("C1_pdwocs_ratio", "PDWOCS corporate trading with others ratio (incl. CP)", pdwocs_rat),
        ("C1_pdwocs_level", "PDWOCS corporate trading with others per-session ($M, incl. CP)", pdwocs_ps),
        ("ust_trading_tot_ratio", "PDGSWOEXTTOT Treasury trading total ratio", pdgswoexttot_rat),
        ("ust_trading_tot_level", "PDGSWOEXTTOT Treasury trading total per-session ($M)", pdgswoexttot_ps),
        ("ust_trading_idb_ratio", "PDGSIDBEXT Treasury trading with IDBs ratio", pdgsidbext_rat),
        ("ust_trading_idb_level", "PDGSIDBEXT Treasury trading with IDBs per-session ($M)", pdgsidbext_ps),
        ("corp_fails_sum_ratio", "PDFTD-CS + PDFTR-CS corporate fails sum ratio", corp_fails_sum_rat),
        ("corp_ftd_ratio", "PDFTD-CS corporate fails to deliver ratio", corp_ftd_rat),
        ("corp_ftr_ratio", "PDFTR-CS corporate fails to receive ratio", corp_ftr_rat),
    ]
    for k in UST_POS_ALL_KEYS:
        reported_series_specs.append(
            (f"ust_pos_chg_{k}", f"{k} Treasury position change ($M)", ust_pos_chgs[k])
        )

    for line_id, measure_desc, seq in reported_series_specs:
        for win_name, w_idx in (("primary", pri_idx), ("secondary", sec_idx)):
            v, pct, is_high, n = eval_single(seq, w_idx, use_auction_yardstick=False)
            stat = "PENDING" if w_idx is None else ("NO READING" if is_high is None else "REPORTED")
            add_result(
                line_id,
                win_name,
                measure_desc,
                v,
                "all_weeks",
                n,
                pct,
                "reported_no_verdict",
                stat,
            )

    # -----------------------------------------------------------------------
    # Identities (REPORTED ONLY; never stops build, never drops a week)
    # -----------------------------------------------------------------------
    checks_rows: List[Dict[str, Any]] = []
    identity_summaries: Dict[str, Dict[str, Any]] = {}

    for ident_id, total_key, part_keys, desc in IDENTITIES:
        tol = float(len(part_keys))  # $1 million * number of parts
        n_checked = 0
        n_within = 0
        max_diff: Optional[float] = None
        worst_asof = ""
        per_week_diff: Dict[date, Optional[float]] = {}

        for d in weeks:
            tot = ds.series[total_key].get(d)
            parts = [ds.series[pk].get(d) for pk in part_keys]
            if tot is None or any(p is None for p in parts):
                per_week_diff[d] = None
                continue
            diff = abs(tot - sum(parts))  # type: ignore[arg-type]
            per_week_diff[d] = diff
            n_checked += 1
            if diff <= tol + 1e-9:
                n_within += 1
            if max_diff is None or diff > max_diff:
                max_diff = diff
                worst_asof = d.isoformat()

        ident_status = (
            "REPORTED_NO_DATA"
            if n_checked == 0
            else ("REPORTED_OK" if n_within == n_checked else "REPORTED_EXCEEDS_TOLERANCE")
        )
        checks_rows.append(
            {
                "check_id": ident_id,
                "category": "identity_reported_only",
                "status": ident_status,
                "detail": desc,
                "value": fmt_num(max_diff, 3),
                "tolerance": fmt_num(tol, 1),
                "n_checked": str(n_checked),
                "n_within_tolerance": str(n_within),
                "max_abs_diff": fmt_num(max_diff, 3),
                "worst_asof": worst_asof,
            }
        )
        identity_summaries[ident_id] = {
            "status": ident_status,
            "n_checked": n_checked,
            "n_within": n_within,
            "tol": tol,
            "max_diff": max_diff,
            "worst_asof": worst_asof,
        }

        # Also emit identity rows in results.csv for primary & secondary windows
        for win_name, w_idx in (("primary", pri_idx), ("secondary", sec_idx)):
            if w_idx is None:
                add_result(
                    ident_id,
                    win_name,
                    f"{desc} abs discrepancy ($M, tol=${tol:.0f}M)",
                    None,
                    "none",
                    0,
                    None,
                    "identity_reported_only",
                    "PENDING",
                )
            else:
                d_val = per_week_diff.get(weeks[w_idx])
                add_result(
                    ident_id,
                    win_name,
                    f"{desc} abs discrepancy ($M, tol=${tol:.0f}M)",
                    d_val,
                    "none",
                    n_checked,
                    None,
                    "identity_reported_only",
                    "NO READING" if d_val is None else "REPORTED",
                )

    # -----------------------------------------------------------------------
    # Registration score table & Brier score
    # -----------------------------------------------------------------------
    score_rows: List[Dict[str, Any]] = []
    fire_bits: List[float] = []
    cred_list: List[float] = []
    any_pending = False
    any_no_reading = False

    for sid in ("T1", "T2", "C2", "C3"):
        st = scored_statuses[sid]
        cred = SCORED_CREDENCES[sid]
        if st == "FIRED":
            outcome = "RIGHT"
            fire_bits.append(1.0)
            cred_list.append(cred)
        elif st == "NOT_FIRED":
            outcome = "WRONG"
            fire_bits.append(0.0)
            cred_list.append(cred)
        elif st == "PENDING":
            outcome = "n/a"
            any_pending = True
        else:
            outcome = "n/a"
            any_no_reading = True

        score_rows.append(
            {
                "id": sid,
                "status": st,
                "prediction": "fires",
                "outcome": outcome,
                "credence": f"{cred:.2f}",
                "brier_score": "",
            }
        )

    brier: Optional[float] = None
    if not any_pending and not any_no_reading and len(fire_bits) == 4:
        brier = sum((p - y) ** 2 for p, y in zip(cred_list, fire_bits)) / 4.0
        brier_status = "SCORED"
    elif any_pending:
        brier_status = "PENDING"
    else:
        brier_status = "NO READING"

    score_rows.append(
        {
            "id": "BRIER_SCORE",
            "status": brier_status,
            "prediction": "n/a",
            "outcome": "n/a",
            "credence": "",
            "brier_score": fmt_num(brier, 6),
        }
    )

    # -----------------------------------------------------------------------
    # Data quality checks for checks.csv
    # -----------------------------------------------------------------------
    gaps_over_8 = [
        (weeks[j - 1].isoformat(), weeks[j].isoformat(), (weeks[j] - weeks[j - 1]).days)
        for j in range(1, len(weeks))
        if (weeks[j] - weeks[j - 1]).days > cfg.max_gap_days
    ]
    short_weeks = [
        (weeks[i].isoformat(), sessions[i])
        for i in range(len(weeks))
        if sessions[i] < cfg.min_sessions
    ]
    suppressed_count = 0
    missing_count = 0
    for k in NYFED_KEYS:
        raw_m = ds.raw_values.get(k, {})
        ser_m = ds.series.get(k, {})
        for d in weeks:
            if d not in ser_m:
                missing_count += 1
            elif raw_m.get(d) == "*":
                suppressed_count += 1
            elif ser_m.get(d) is None:
                missing_count += 1

    par_min = min(ds.par_curve_dates) if ds.par_curve_dates else None
    par_max = max(ds.par_curve_dates) if ds.par_curve_dates else None
    par_covers = bool(
        par_min is not None
        and par_max is not None
        and spans[0][0] >= par_min
        and spans[-1][1] <= par_max
    )
    yardstick_all_count = (yard_idx + 1) if yard_idx is not None else 0
    yardstick_auc_count = (
        sum(1 for i in range(yard_idx + 1) if auction_flags[i])
        if yard_idx is not None
        else 0
    )

    checks_rows.extend(
        [
            {
                "check_id": "data_window_coverage",
                "category": "data_check",
                "status": "OK",
                "detail": (
                    f"cap={ds.fetch_cap_asof or 'unknown'}; weeks={len(weeks)}; "
                    f"first={weeks[0].isoformat()}; last={weeks[-1].isoformat()}; "
                    f"yardstick_end={weeks[yard_idx].isoformat() if yard_idx is not None else 'NONE'}; "
                    f"secondary={weeks[sec_idx].isoformat() if sec_idx is not None else 'ABSENT'}; "
                    f"primary={weeks[pri_idx].isoformat() if pri_idx is not None else 'ABSENT'}"
                ),
                "value": str(len(weeks)),
                "tolerance": "",
                "n_checked": str(len(weeks)),
                "n_within_tolerance": str(len(weeks)),
                "max_abs_diff": "",
                "worst_asof": "",
            },
            {
                "check_id": "data_gaps_over_8d",
                "category": "data_check",
                "status": "OK" if not gaps_over_8 else "INFO_GAPS_FOUND",
                "detail": (
                    "none"
                    if not gaps_over_8
                    else "; ".join(f"{a}->{b} ({g}d)" for a, b, g in gaps_over_8)
                ),
                "value": str(len(gaps_over_8)),
                "tolerance": str(cfg.max_gap_days),
                "n_checked": str(max(0, len(weeks) - 1)),
                "n_within_tolerance": str(max(0, len(weeks) - 1 - len(gaps_over_8))),
                "max_abs_diff": str(
                    max(((weeks[j] - weeks[j - 1]).days for j in range(1, len(weeks))), default=0)
                ),
                "worst_asof": gaps_over_8[0][1] if gaps_over_8 else "",
            },
            {
                "check_id": "data_short_weeks_lt3_sessions",
                "category": "data_check",
                "status": "OK" if not short_weeks else "INFO_SHORT_WEEKS_DROPPED",
                "detail": (
                    "none"
                    if not short_weeks
                    else "; ".join(f"{d} ({s}s)" for d, s in short_weeks)
                ),
                "value": str(len(short_weeks)),
                "tolerance": str(cfg.min_sessions),
                "n_checked": str(len(weeks)),
                "n_within_tolerance": str(len(weeks) - len(short_weeks)),
                "max_abs_diff": "",
                "worst_asof": short_weeks[0][0] if short_weeks else "",
            },
            {
                "check_id": "data_suppressed_and_missing",
                "category": "data_check",
                "status": "OK" if (suppressed_count == 0 and missing_count == 0) else "INFO_NULLS_FOUND",
                "detail": f"suppressed_star={suppressed_count}; missing_or_null={missing_count}",
                "value": str(suppressed_count + missing_count),
                "tolerance": "",
                "n_checked": str(len(weeks) * len(NYFED_KEYS)),
                "n_within_tolerance": str(
                    len(weeks) * len(NYFED_KEYS) - suppressed_count - missing_count
                ),
                "max_abs_diff": "",
                "worst_asof": "",
            },
            {
                "check_id": "data_par_curve_coverage",
                "category": "data_check",
                "status": "OK" if par_covers else "WARN_INCOMPLETE_PAR_CURVE",
                "detail": f"par_dates={len(ds.par_curve_dates)}; covers_all_spans={par_covers}",
                "value": str(len(ds.par_curve_dates)),
                "tolerance": "",
                "n_checked": str(len(weeks)),
                "n_within_tolerance": str(len(weeks) if par_covers else 0),
                "max_abs_diff": "",
                "worst_asof": "",
            },
            {
                "check_id": "data_auction_months_coverage",
                "category": "data_check",
                "status": "OK",
                "detail": (
                    f"months_checked={required_months[0][0]:04d}-{required_months[0][1]:02d}"
                    f"..{required_months[-1][0]:04d}-{required_months[-1][1]:02d} "
                    f"(n={len(required_months)}); "
                    f"fallback_used={','.join(auction_fallback_used) if auction_fallback_used else 'none'}; "
                    f"yardstick_auction_weeks={yardstick_auc_count}"
                ),
                "value": str(yardstick_auc_count),
                "tolerance": "",
                "n_checked": str(len(required_months)),
                "n_within_tolerance": str(len(required_months)),
                "max_abs_diff": "",
                "worst_asof": "",
            },
        ]
    )

    summary = {
        "fetch_cap_asof": ds.fetch_cap_asof or "unknown",
        "n_weeks": len(weeks),
        "first_asof": weeks[0].isoformat(),
        "last_asof": weeks[-1].isoformat(),
        "yardstick_end_asof": weeks[yard_idx].isoformat() if yard_idx is not None else "NONE",
        "secondary_asof": weeks[sec_idx].isoformat() if sec_idx is not None else "ABSENT",
        "primary_asof": weeks[pri_idx].isoformat() if pri_idx is not None else "ABSENT",
        "yardstick_all_weeks": yardstick_all_count,
        "yardstick_auction_weeks": yardstick_auc_count,
        "auction_months_checked": (
            f"{required_months[0][0]:04d}-{required_months[0][1]:02d}"
            f"..{required_months[-1][0]:04d}-{required_months[-1][1]:02d}"
        ),
        "auction_fallback_used": auction_fallback_used,
        "gaps_over_8d": len(gaps_over_8),
        "short_weeks": len(short_weeks),
        "suppressed_star": suppressed_count,
        "missing_or_null": missing_count,
        "identities": identity_summaries,
        "scored": {r["id"]: r for r in score_rows},
        "brier_score": brier,
    }
    return BuildOutput(
        results_rows=results_rows,
        score_rows=score_rows,
        checks_rows=checks_rows,
        summary=summary,
    )


# ---------------------------------------------------------------------------
# Build mode (offline)
# ---------------------------------------------------------------------------

def write_csv(path: Path, fieldnames: Sequence[str], rows: Sequence[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def cmd_build() -> int:
    try:
        ds = load_raw_dataset(RAW_DIR, cfg=DEFAULT_RULES)
        out = evaluate_dataset(ds, cfg=DEFAULT_RULES)
    except (FileNotFoundError, MissingAuctionMonthError, RuntimeError) as exc:
        print(f"BUILD STOPPED: {exc}", file=sys.stderr)
        return 1

    results_path = DATA_DIR / "results.csv"
    score_path = DATA_DIR / "registration_score.csv"
    checks_path = DATA_DIR / "checks.csv"

    write_csv(
        results_path,
        ["id", "window", "measure", "value", "yardstick", "n", "percentile", "rule", "status"],
        out.results_rows,
    )
    write_csv(
        score_path,
        ["id", "status", "prediction", "outcome", "credence", "brier_score"],
        out.score_rows,
    )
    write_csv(
        checks_path,
        [
            "check_id",
            "category",
            "status",
            "detail",
            "value",
            "tolerance",
            "n_checked",
            "n_within_tolerance",
            "max_abs_diff",
            "worst_asof",
        ],
        out.checks_rows,
    )

    s = out.summary
    print(f"DF1 build complete (offline, raw_dir={RAW_DIR})")
    print(
        f"  fetch_cap_asof={s['fetch_cap_asof']} report_weeks={s['n_weeks']} "
        f"range={s['first_asof']}..{s['last_asof']}"
    )
    print(
        f"  windows: yardstick_end={s['yardstick_end_asof']} "
        f"secondary={s['secondary_asof']} primary={s['primary_asof']}"
    )
    fb_str = ",".join(s["auction_fallback_used"]) if s["auction_fallback_used"] else "none"
    print(
        f"  yardsticks: all_weeks_calendar={s['yardstick_all_weeks']} "
        f"auction_weeks_calendar={s['yardstick_auction_weeks']} "
        f"auction_months={s['auction_months_checked']} fallback={fb_str}"
    )
    print(
        f"  data_checks: gaps_over_8d={s['gaps_over_8d']} "
        f"short_weeks_lt3={s['short_weeks']} "
        f"suppressed_star={s['suppressed_star']} missing={s['missing_or_null']}"
    )
    for ident_id, info in s["identities"].items():
        print(
            f"  {ident_id}: status={info['status']} "
            f"within_tol={info['n_within']}/{info['n_checked']} "
            f"tol=${info['tol']:.0f}M max_abs_diff=${fmt_num(info['max_diff'], 3)}M "
            f"worst_asof={info['worst_asof']}"
        )
    print("  registration_score:")
    for row in out.score_rows:
        if row["id"] == "BRIER_SCORE":
            brier_disp = row["brier_score"] if row["brier_score"] else "BLANK"
            print(f"    BRIER_SCORE: status={row['status']} value={brier_disp}")
        else:
            print(
                f"    {row['id']}: status={row['status']} prediction={row['prediction']} "
                f"outcome={row['outcome']} credence={row['credence']}"
            )
    print(
        f"  outputs: {results_path.name} ({len(out.results_rows)} rows), "
        f"{score_path.name} ({len(out.score_rows)} rows), "
        f"{checks_path.name} ({len(out.checks_rows)} rows)"
    )
    return 0


# ---------------------------------------------------------------------------
# Selftest mode (offline synthetic fixtures + mutant testing)
# ---------------------------------------------------------------------------

def make_synthetic_dataset(
    *,
    cap_asof: Optional[date] = None,
    t1_mode: str = "fire",          # "fire", "ratio_only", "nov18_spike"
    t2_mode: str = "fire",          # "fire", "sum_only"
    c2_mode: str = "fire",          # "fire", "not_fire", "null_bucket"
    c3_mode: str = "not_fire",      # "fire", "not_fire"
    primary_short_week: bool = False,
    primary_baseline_null: bool = False,
    primary_baseline_gap: bool = False,
    omit_auction_month: Optional[Tuple[int, int]] = None,
    cfg_for_parsing: RuleConfig = DEFAULT_RULES,
) -> Dataset:
    """
    Build a deterministic synthetic dataset of ~130 weekly as-of dates starting
    Wednesday 2024-07-03 through 2026-12-30 with:
      - One holiday-labelled Tuesday as-of date: 2026-11-10 (instead of Wed 2026-11-11)
      - One missing week: 2025-10-08 omitted (14-day gap 2025-10-01 -> 2025-10-15)
      - One null "*" value: 2025-01-15 (in PDGSWOEXT and PDPOSCSBND-G10)
      - One short week (< 3 sessions): 2025-06-11 (2 sessions only)
      - One early-close date: 2025-07-02 in a 3-session week (2 full + 1 early close)
      - One split-auction month (2025-02): 2y on Wed 2025-02-26, 5y on Thu 2025-02-27
      - One identity violation week: 2025-08-06 (exceeds tolerance on both identities)
    """
    # Generate 131 Wednesdays from 2024-07-03 to 2026-12-30, drop 2025-10-08 -> 130 weeks
    start_d = date(2024, 7, 3)
    raw_weeks: List[date] = []
    cur = start_d
    for _ in range(131):
        if cur == date(2025, 10, 8):
            cur += timedelta(days=7)
            continue
        if primary_baseline_gap and cur == date(2026, 10, 21):
            cur += timedelta(days=7)
            continue
        if cur == date(2026, 11, 11):
            # Holiday-labelled Tuesday as-of date (Veterans Day shifted to Tue 2026-11-10)
            raw_weeks.append(date(2026, 11, 10))
        else:
            raw_weeks.append(cur)
        cur += timedelta(days=7)

    if cap_asof is not None:
        weeks = [d for d in raw_weeks if d <= cap_asof]
    else:
        weeks = raw_weeks

    # Build par curve dates: every weekday from 2024-06-24 to 2026-12-31,
    # minus full closes for the synthetic short week (2025-06-11) and 3-session early-close week.
    par_dates: Set[date] = set()
    d = date(2024, 6, 24)
    while d <= date(2026, 12, 31):
        if d.weekday() < 5:
            par_dates.add(d)
        d += timedelta(days=1)

    # Short week 2025-06-11 (span 2025-06-05..2025-06-11): keep only 2 sessions (drop 3 weekdays)
    for drop_d in (date(2025, 6, 5), date(2025, 6, 6), date(2025, 6, 9)):
        par_dates.discard(drop_d)

    # Early-close test week 2025-07-02 (span 2025-06-26..2025-07-02):
    # Remove 2 weekdays so there are exactly 3 sessions, one of which (2025-07-02) is an early close.
    for drop_d in (date(2025, 6, 26), date(2025, 6, 27)):
        par_dates.discard(drop_d)
    early_close_dates: Set[date] = {date(2025, 7, 2)}

    # Veterans Day 2026-11-11 is a full bond-market close (not in par_dates)
    par_dates.discard(date(2026, 11, 11))

    if primary_short_week:
        # Primary week 2026-11-25 span is 2026-11-19..2026-11-25 (5 weekdays).
        # Drop 3 weekdays -> only 2 sessions (< 3) -> NO READING.
        for drop_d in (date(2026, 11, 19), date(2026, 11, 20), date(2026, 11, 23)):
            par_dates.discard(drop_d)

    # Build FiscalData auction rows for 2024-07 .. 2026-12 (omitting 2026-11 so fallback is exercised)
    auction_rows: List[Dict[str, Any]] = []
    for ym in month_range((2024, 7), (2026, 12)):
        if ym == (2026, 11):
            # Leave 2026-11 out of FiscalData to exercise frozen fallback table
            continue
        if omit_auction_month is not None and ym == omit_auction_month:
            continue
        y, m = ym
        if ym == (2025, 2):
            # Split across two report weeks: Wed 2025-02-26 (2y) and Thu 2025-02-27 (5y)
            d2, d5 = date(2025, 2, 26), date(2025, 2, 27)
        else:
            # Find the 4th Monday of the month (so Mon and Tue fall in the same Thu..Wed report week)
            first_of_month = date(y, m, 1)
            days_to_mon = (0 - first_of_month.weekday()) % 7
            mon4 = first_of_month + timedelta(days=days_to_mon + 21)
            # Keep inside the month
            if mon4.month != m or (mon4 + timedelta(days=1)).month != m:
                mon4 -= timedelta(days=7)
            d2, d5 = mon4, mon4 + timedelta(days=1)
        auction_rows.append(
            {"auction_date": d2.isoformat(), "security_term": "2-Year", "floating_rate": "No"}
        )
        auction_rows.append(
            {"auction_date": d5.isoformat(), "security_term": "5-Year", "floating_rate": "No"}
        )
        # Add a floating-rate 2-Year Note on a different day that MUST be ignored
        frn_d = date(y, m, 10)
        auction_rows.append(
            {"auction_date": frn_d.isoformat(), "security_term": "2-Year", "floating_rate": "Yes"}
        )

    # Construct deterministic synthetic series
    raw_str_series: Dict[str, Dict[date, str]] = {k: {} for k in NYFED_KEYS}

    # Pre-compute sessions for scaling levels cleanly
    spans = get_week_spans(weeks)
    sessions = count_sessions_per_week(spans, par_dates, early_close_dates, DEFAULT_RULES)

    # Cumulative levels for corporate and Treasury positions
    ig_level = 10000.0
    bel_level = 4000.0
    ust_part_levels = [5000.0 + 100.0 * idx for idx in range(len(UST_POS_PART_KEYS))]

    for i, d in enumerate(weeks):
        sess = max(sessions[i], 1)
        # Base deterministic smooth variation (small cycle)
        cyc = (i % 7) - 3.0  # -3..+3

        # --- Treasury trading with others (PDGSWOEXT) ---
        # Baseline per-session ~ 1000 + small cycle (~985..1015)
        ps_wo = 1000.0 + 5.0 * cyc
        if t1_mode == "ratio_only":
            # Keep primary week baseline slightly lower (around 700) in Aug-Nov 2026
            # so primary per-session = 950 gives high ratio (950/700 = 1.357)
            # while per-session level 950 is BELOW historical auction-week levels (~1000)!
            if date(2026, 8, 1) <= d <= date(2026, 11, 15):
                ps_wo = 700.0
            if d == date(2026, 11, 25):
                ps_wo = 950.0
        elif t1_mode == "nov18_spike":
            # Normal history ~1000; Nov 18 spikes massively (4000); Nov 25 is 1100
            # With w-14..w-2 (skipping Nov 18): baseline ~1000, ratio = 1.10 (High!), level = 1100 (High!) -> FIRED
            # With Nov 18 included (w-13..w-1): baseline ~ (12*1000 + 4000)/13 = 1230.77, ratio = 0.894 (NOT High!) -> NOT_FIRED
            if d == date(2026, 11, 18):
                ps_wo = 4000.0
            elif d == date(2026, 11, 25):
                ps_wo = 1100.0
        else:  # "fire"
            if d == date(2026, 11, 18):
                ps_wo = 1020.0
            elif d == date(2026, 11, 25):
                ps_wo = 1350.0

        wo_val = ps_wo * sess
        idb_val = (300.0 + 2.0 * cyc) * sess
        tot_val = wo_val + idb_val
        if d == date(2025, 8, 6):
            # Identity 1 violation: $5M discrepancy > $2M tolerance
            tot_val += 5.0

        # --- Treasury fails (PDFTD-USTET, PDFTR-USTET) ---
        # In normal weeks, legs alternate mild spikes so that in t2_mode="sum_only":
        # each leg individually reaches 140 regularly, while their sum stays around 220;
        # on 2026-11-25 both legs are 130 (neither leg >= 90th pct, since 140 > 130 in ~50% of weeks),
        # yet their sum = 260 is at 100th percentile!
        if t2_mode == "sum_only":
            if i % 2 == 0:
                ftd_val, ftr_val = 140.0, 80.0
            else:
                ftd_val, ftr_val = 80.0, 140.0
            if d == date(2026, 11, 25):
                ftd_val, ftr_val = 130.0, 130.0
        else:  # "fire"
            ftd_val = 100.0 + 2.0 * cyc
            ftr_val = 100.0 - 2.0 * cyc
            if d == date(2026, 11, 25):
                ftd_val = 160.0
                ftr_val = 115.0

        # --- Corporate trading & corporate fails ---
        pdwocs_val = (250.0 + 3.0 * cyc) * sess
        c_ftd_val = 40.0 + 1.0 * cyc
        c_ftr_val = 38.0 - 1.0 * cyc

        # --- Corporate position changes (IG and Below-IG) ---
        ig_chg = 10.0 * cyc  # -30..+30
        if d == date(2026, 11, 25):
            if c2_mode == "fire":
                ig_chg = 120.0
            elif c2_mode == "not_fire":
                ig_chg = -10.0
            else:
                ig_chg = 120.0
        ig_level += ig_chg

        bel_chg = 5.0 * cyc  # -15..+15
        if d == date(2026, 11, 25):
            bel_chg = 80.0 if c3_mode == "fire" else -5.0
        bel_level += bel_chg

        # Split corporate sums across 4 buckets
        ig_b = [ig_level * 0.25] * 4
        bel_b = [bel_level * 0.25] * 4

        # --- Treasury positions (9 parts + total) ---
        for p_idx in range(len(ust_part_levels)):
            ust_part_levels[p_idx] += (p_idx + 1) * cyc
        ust_tot_val = sum(ust_part_levels)
        if d == date(2025, 8, 6):
            # Identity 2 violation: $15M discrepancy > $9M tolerance
            ust_tot_val += 15.0

        # Store formatted strings
        raw_str_series["PDGSWOEXT"][d] = f"{wo_val:.2f}"
        raw_str_series["PDGSIDBEXT"][d] = f"{idb_val:.2f}"
        raw_str_series["PDGSWOEXTTOT"][d] = f"{tot_val:.2f}"
        raw_str_series["PDFTD-USTET"][d] = f"{ftd_val:.2f}"
        raw_str_series["PDFTR-USTET"][d] = f"{ftr_val:.2f}"
        raw_str_series["PDWOCS"][d] = f"{pdwocs_val:.2f}"
        raw_str_series["PDFTD-CS"][d] = f"{c_ftd_val:.2f}"
        raw_str_series["PDFTR-CS"][d] = f"{c_ftr_val:.2f}"
        for k, bv in zip(IG_CORP_POS_KEYS, ig_b):
            raw_str_series[k][d] = f"{bv:.2f}"
        for k, bv in zip(BELOW_IG_CORP_POS_KEYS, bel_b):
            raw_str_series[k][d] = f"{bv:.2f}"
        raw_str_series["PDPOSGST-TOT"][d] = f"{ust_tot_val:.2f}"
        for k, pv in zip(UST_POS_PART_KEYS, ust_part_levels):
            raw_str_series[k][d] = f"{pv:.2f}"

        # Inject synthetic null "*" at 2025-01-15
        if d == date(2025, 1, 15):
            raw_str_series["PDGSWOEXT"][d] = "*"
            raw_str_series["PDPOSCSBND-G10"][d] = "*"

        # Optional primary-week null injections for targeted NO READING tests
        if primary_baseline_null and d == date(2026, 9, 16):
            raw_str_series["PDGSWOEXT"][d] = "*"
            raw_str_series["PDFTD-USTET"][d] = "*"
        if c2_mode == "null_bucket" and d == date(2026, 11, 25):
            raw_str_series["PDPOSCSBND-G10"][d] = "*"

    # Parse raw strings into float/None using cfg_for_parsing (so null_as_zero mutant applies cleanly!)
    parsed_series: Dict[str, Dict[date, Optional[float]]] = {
        k: {
            dt: parse_nyfed_value(val_s, null_as_zero=cfg_for_parsing.null_as_zero)
            for dt, val_s in m.items()
        }
        for k, m in raw_str_series.items()
    }

    return Dataset(
        series=parsed_series,
        raw_values=raw_str_series,
        par_curve_dates=par_dates,
        early_close_dates=early_close_dates,
        auction_rows=auction_rows,
        fetch_cap_asof=cap_asof.isoformat() if cap_asof is not None else "NONE",
    )


def cmd_selftest() -> int:
    passed = 0
    failed = 0

    def check(name: str, condition: bool, detail: str = "") -> None:
        nonlocal passed, failed
        tag = "PASS" if condition else "FAIL"
        if condition:
            passed += 1
        else:
            failed += 1
        suffix = f" ({detail})" if detail else ""
        print(f"{tag}: {name}{suffix}")

    # -----------------------------------------------------------------------
    # Part 1: Core specification checks on synthetic ~130-week fixture
    # -----------------------------------------------------------------------
    ds = make_synthetic_dataset()
    weeks = get_report_weeks(ds)
    spans = get_week_spans(weeks)
    sessions = count_sessions_per_week(spans, ds.par_curve_dates, ds.early_close_dates, DEFAULT_RULES)
    yard_idx, sec_idx, pri_idx = resolve_window_indices(weeks)

    check(
        "fixture_size_and_anomalies",
        len(weeks) == 130
        and date(2026, 11, 10) in weeks
        and date(2026, 11, 11) not in weeks
        and date(2025, 10, 8) not in weeks
        and ds.raw_values["PDGSWOEXT"][date(2025, 1, 15)] == "*",
        f"n_weeks={len(weeks)}",
    )

    # 1. Holiday-labelled Tuesday as-of date resolves "week ending 11 November"
    check(
        "holiday_tuesday_11nov_resolution",
        yard_idx is not None
        and weeks[yard_idx] == date(2026, 11, 10)
        and sec_idx is not None
        and weeks[sec_idx] == date(2026, 11, 18)
        and pri_idx is not None
        and weeks[pri_idx] == date(2026, 11, 25),
        f"yard_end={weeks[yard_idx] if yard_idx else None}",
    )

    # 2. Sessions from par-curve dates (short week = 2, early-close week = 3, normal = 5)
    idx_short = weeks.index(date(2025, 6, 11))
    idx_early = weeks.index(date(2025, 7, 2))
    idx_pri = weeks.index(date(2026, 11, 25))
    check(
        "sessions_from_par_curve_dates",
        sessions[idx_short] == 2 and sessions[idx_early] == 3 and sessions[idx_pri] == 5,
        f"short={sessions[idx_short]}, early={sessions[idx_early]}, pri={sessions[idx_pri]}",
    )

    # 3. Baseline w-14..w-2 drop rules (null "*", short week <3, gap >8 days)
    ps_wo = compute_single_week_per_session(weeks, sessions, ds.series["PDGSWOEXT"], DEFAULT_RULES)
    rat_wo = compute_baseline_ratio_series(weeks, sessions, ps_wo, DEFAULT_RULES, primary_idx=pri_idx)
    ust_sum_all = compute_fails_base_sum(weeks, sessions, ds.series["PDFTD-USTET"], ds.series["PDFTR-USTET"], DEFAULT_RULES)
    ust_sum_r_all = compute_baseline_ratio_series(weeks, sessions, ust_sum_all, DEFAULT_RULES, primary_idx=pri_idx)
    idx_null = weeks.index(date(2025, 1, 15))
    idx_post_gap = weeks.index(date(2025, 10, 15))
    # Verify:
    # - null week itself is None; w+1 (skipping w as w-1!) IS computable; w+2..w+14 are None; w+15 IS computable!
    # - short week itself is None; w+2..w+14 are None; w+15 IS computable!
    # - post-gap week 2025-10-15:
    #   * trading ratio: 15 weeks (0..14) dropped because ps_wo[idx_post_gap] is itself dropped (14-day span), +15 valid
    #   * fails ratio: 14 weeks (0..13) dropped because gap (idx_post_gap-1, idx_post_gap) is in w-14..w, +14 valid
    # - primary week 2026-11-25 IS computable despite Tue 2026-11-10 (gaps 6d and 8d <= 8d)!
    null_drops_ok = (
        rat_wo[idx_null] is None
        and rat_wo[idx_null + 1] is not None
        and all(rat_wo[idx_null + k] is None for k in range(2, 15))
        and rat_wo[idx_null + 15] is not None
    )
    short_drops_ok = (
        rat_wo[idx_short] is None
        and all(rat_wo[idx_short + k] is None for k in range(2, 15))
        and rat_wo[idx_short + 15] is not None
    )
    # After Grok's code review (29 Nov): the >8-day gap rule belongs to the baseline ratio only, so the trading ratio,
    # like the fails ratio, is dropped for exactly 14 weeks (0..13), and the per-session level of the gapped week is kept.
    gap_drops_ok = (
        all(rat_wo[idx_post_gap + k] is None for k in range(0, 14))
        and rat_wo[idx_post_gap + 14] is not None
        and all(ust_sum_r_all[idx_post_gap + k] is None for k in range(0, 14))
        and ust_sum_r_all[idx_post_gap + 14] is not None
        and ps_wo[idx_post_gap] is not None
    )
    check(
        "baseline_w14_w2_drop_rules_null_short_gap",
        null_drops_ok and short_drops_ok and gap_drops_ok and rat_wo[idx_pri] is not None,
        f"null={null_drops_ok}, short={short_drops_ok}, gap={gap_drops_ok}",
    )

    # Review fix 2: no gap rule on the corporate four-bucket change (version 3 gives none).
    _ig_chg = compute_bucket_sum_change(weeks, sessions, ds.series, IG_CORP_POS_KEYS, DEFAULT_RULES)
    check("corp_change_kept_across_gap", _ig_chg[idx_post_gap] is not None,
          f"ig_change_at_gap_week={_ig_chg[idx_post_gap]}")

    # Review fix 3: the fallback fills only a tenor FiscalData lacks; it never adds a second date for a tenor it has.
    _ma, _fb = build_monthly_auctions(
        [{"auction_date": "2026-10-22", "security_term": "5-Year", "floating_rate": "No", "inflation_index_security": "No"}],
        [(2026, 10)],
        {(2026, 10): {"2-Year": date(2026, 10, 26), "5-Year": date(2026, 10, 27)}},
    )
    check("fallback_fills_only_missing_tenor",
          _ma[(2026, 10)]["5-Year"] == [date(2026, 10, 22)] and _ma[(2026, 10)]["2-Year"] == [date(2026, 10, 26)],
          f"oct={_ma[(2026, 10)]}")
    # TIPS rows are ignored.
    _mt, _ = build_monthly_auctions(
        [{"auction_date": "2026-10-22", "security_term": "5-Year", "floating_rate": "No", "inflation_index_security": "Yes"}],
        [(2026, 10)],
        {(2026, 10): {"2-Year": date(2026, 10, 26), "5-Year": date(2026, 10, 27)}},
    )
    check("tips_rows_ignored", _mt[(2026, 10)]["5-Year"] == [date(2026, 10, 27)], f"oct={_mt[(2026, 10)]}")

    # 4. Primary week NO READING rules (short week, baseline null, baseline gap > 8d)
    out_pri_short = evaluate_dataset(make_synthetic_dataset(primary_short_week=True))
    out_pri_null = evaluate_dataset(make_synthetic_dataset(primary_baseline_null=True))
    out_pri_gap = evaluate_dataset(make_synthetic_dataset(primary_baseline_gap=True))
    check(
        "primary_no_reading_rules",
        all(out_pri_short.summary["scored"][k]["status"] == "NO READING" for k in ("T1", "T2", "C2", "C3"))
        and out_pri_null.summary["scored"]["T1"]["status"] == "NO READING"
        and out_pri_null.summary["scored"]["T2"]["status"] == "NO READING"
        and out_pri_gap.summary["scored"]["T1"]["status"] == "NO READING"
        and out_pri_gap.summary["scored"]["T2"]["status"] == "NO READING",
        "short/null/gap all give NO READING",
    )

    # 5. Per-session trading and trading ratio arithmetic check
    expected_pri_ps = ds.series["PDGSWOEXT"][date(2026, 11, 25)] / 5.0  # type: ignore[operator]
    expected_pri_base = sum(ps_wo[k] for k in range(idx_pri - 14, idx_pri - 1)) / 13.0  # type: ignore[misc]
    expected_pri_rat = expected_pri_ps / expected_pri_base
    check(
        "per_session_trading_and_ratio",
        ps_wo[idx_pri] is not None
        and rat_wo[idx_pri] is not None
        and abs(ps_wo[idx_pri] - expected_pri_ps) < 1e-9
        and abs(rat_wo[idx_pri] - expected_pri_rat) < 1e-9,
        f"ps={ps_wo[idx_pri]:.2f}, ratio={rat_wo[idx_pri]:.4f}",
    )

    # 6. Fails sum and leg ratios (no session adjustment)
    ust_sum = compute_fails_base_sum(weeks, sessions, ds.series["PDFTD-USTET"], ds.series["PDFTR-USTET"], DEFAULT_RULES)
    ust_sum_r = compute_baseline_ratio_series(weeks, sessions, ust_sum, DEFAULT_RULES, primary_idx=pri_idx)
    ust_ftd_r = compute_baseline_ratio_series(
        weeks, sessions, compute_fails_base_single(weeks, sessions, ds.series["PDFTD-USTET"], DEFAULT_RULES),
        DEFAULT_RULES, primary_idx=pri_idx
    )
    expected_sum_base = sum(ust_sum[k] for k in range(idx_pri - 14, idx_pri - 1)) / 13.0  # type: ignore[misc]
    check(
        "fails_sum_and_leg_ratios",
        ust_sum[idx_pri] == 275.0
        and ust_sum_r[idx_pri] is not None
        and abs(ust_sum_r[idx_pri] - 275.0 / expected_sum_base) < 1e-9
        and ust_ftd_r[idx_pri] is not None,
        f"sum={ust_sum[idx_pri]}, ratio={ust_sum_r[idx_pri]:.4f}",
    )

    # 7. Corporate 4-bucket sum change: null bucket gives missing/NO READING, never zero
    ig_chg = compute_bucket_sum_change(weeks, sessions, ds.series, IG_CORP_POS_KEYS, DEFAULT_RULES)
    out_null_bkt = evaluate_dataset(make_synthetic_dataset(c2_mode="null_bucket"))
    check(
        "corp_4bucket_null_gives_missing_never_zero",
        ig_chg[idx_null] is None
        and ig_chg[idx_null + 1] is None
        and out_null_bkt.summary["scored"]["C2"]["status"] == "NO READING",
        f"null_week={ig_chg[idx_null]}, next_week={ig_chg[idx_null+1]}, primary_C2={out_null_bkt.summary['scored']['C2']['status']}",
    )

    # 8. Auction-week yardstick (both 2y & 5y in span; split month 2025-02 gives 0 auction weeks; fallback 2026-11 works; missing month STOPS)
    req_months = month_range((2024, 7), (2026, 12))
    m_auc, fb_used = build_monthly_auctions(ds.auction_rows, req_months)
    auc_flags = classify_auction_weeks(spans, m_auc, DEFAULT_RULES)
    feb25_auc = any(
        auc_flags[i] for i, (s, e) in enumerate(spans) if s <= date(2025, 2, 27) and e >= date(2025, 2, 26)
    )
    missing_month_stopped = False
    try:
        evaluate_dataset(make_synthetic_dataset(omit_auction_month=(2025, 9)))
    except MissingAuctionMonthError as exc:
        missing_month_stopped = "2025-09" in str(exc)
    check(
        "auction_week_yardstick_and_missing_month_stop",
        (not feb25_auc)
        and auc_flags[idx_pri]
        and "2026-11" in fb_used
        and missing_month_stopped,
        f"feb25_split_excluded={not feb25_auc}, pri_is_auc={auc_flags[idx_pri]}, fallback={fb_used}, stop_on_missing={missing_month_stopped}",
    )

    # 9. Exact percentile = count(y <= x)/n, scored week excluded, no interpolation, High >= 0.90
    pct_eq, high_eq, n_eq = compute_percentile(9.0, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], DEFAULT_RULES)
    pct_below, high_below, n_below = compute_percentile(9.0, [1, 2, 3, 4, 5, 6, 7, 8, 10], DEFAULT_RULES)
    check(
        "percentile_exact_no_interpolation_high_090",
        pct_eq == 0.9 and high_eq is True and n_eq == 10
        and abs(pct_below - 8.0 / 9.0) < 1e-12 and high_below is False and n_below == 9,
        f"9/10={pct_eq}({high_eq}), 8/9={pct_below:.4f}({high_below})",
    )

    # 10. T1 needs ratio AND level High; T2 needs sum ratio High AND >= 1 leg ratio High
    out_base = evaluate_dataset(ds)
    out_t1_ratio_only = evaluate_dataset(make_synthetic_dataset(t1_mode="ratio_only"))
    out_t2_sum_only = evaluate_dataset(make_synthetic_dataset(t2_mode="sum_only"))
    check(
        "t1_requires_ratio_and_level_high",
        out_base.summary["scored"]["T1"]["status"] == "FIRED"
        and out_t1_ratio_only.summary["scored"]["T1"]["status"] == "NOT_FIRED",
        f"both_high={out_base.summary['scored']['T1']['status']}, ratio_only={out_t1_ratio_only.summary['scored']['T1']['status']}",
    )
    check(
        "t2_requires_sum_and_at_least_one_leg_high",
        out_base.summary["scored"]["T2"]["status"] == "FIRED"
        and out_t2_sum_only.summary["scored"]["T2"]["status"] == "NOT_FIRED",
        f"sum_and_leg={out_base.summary['scored']['T2']['status']}, sum_only={out_t2_sum_only.summary['scored']['T2']['status']}",
    )

    # 11. PENDING before 2026-11-25 exists (capped at 2026-11-11 AND capped at 2026-11-18)
    out_cap_11 = evaluate_dataset(make_synthetic_dataset(cap_asof=date(2026, 11, 11)))
    out_cap_18 = evaluate_dataset(make_synthetic_dataset(cap_asof=date(2026, 11, 18)))
    check(
        "pending_before_2026_11_25_exists",
        all(out_cap_11.summary["scored"][k]["status"] == "PENDING" for k in ("T1", "T2", "C2", "C3"))
        and out_cap_11.summary["scored"]["BRIER_SCORE"]["brier_score"] == ""
        and all(out_cap_18.summary["scored"][k]["status"] == "PENDING" for k in ("T1", "T2", "C2", "C3"))
        and out_cap_18.summary["scored"]["BRIER_SCORE"]["brier_score"] == "",
        "both cap=2026-11-11 and cap=2026-11-18 give all PENDING & blank Brier",
    )

    # 12. Brier score over (T1=0.45, T2=0.25, C2=0.35, C3=0.35)
    # In out_base: T1=FIRED(1), T2=FIRED(1), C2=FIRED(1), C3=NOT_FIRED(0)
    expected_brier = ((0.45 - 1.0) ** 2 + (0.25 - 1.0) ** 2 + (0.35 - 1.0) ** 2 + (0.35 - 0.0) ** 2) / 4.0
    actual_brier = out_base.summary["brier_score"]
    check(
        "brier_score_exact",
        actual_brier is not None
        and abs(actual_brier - expected_brier) < 1e-12
        and out_base.summary["scored"]["T1"]["outcome"] == "RIGHT"
        and out_base.summary["scored"]["C3"]["outcome"] == "WRONG",
        f"actual={actual_brier:.6f}, expected={expected_brier:.6f}",
    )

    # 13. Two identities REPORTED only (tolerance $1M * number of parts), never stopping build or dropping weeks
    id1 = out_base.summary["identities"]["identity_1_ust_trading"]
    id2 = out_base.summary["identities"]["identity_2_ust_positions"]
    check(
        "identities_reported_only_never_stop_build",
        id1["tol"] == 2.0
        and id1["status"] == "REPORTED_EXCEEDS_TOLERANCE"
        and id1["worst_asof"] == "2025-08-06"
        and abs(id1["max_diff"] - 5.0) < 1e-9
        and id2["tol"] == 9.0
        and id2["status"] == "REPORTED_EXCEEDS_TOLERANCE"
        and id2["worst_asof"] == "2025-08-06"
        and abs(id2["max_diff"] - 15.0) < 1e-9
        and out_base.summary["scored"]["T1"]["status"] == "FIRED",
        f"id1_tol={id1['tol']}, id2_tol={id2['tol']}, build_succeeded=True",
    )

    # 14. End-to-end raw-file load & CSV output roundtrip in an isolated temp directory
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_raw = Path(tmpdir) / "raw"
        tmp_raw.mkdir(parents=True, exist_ok=True)
        for k in NYFED_KEYS:
            ts_rows = [
                {"asofdate": dt.isoformat(), "keyid": k, "value": ds.raw_values[k][dt]}
                for dt in sorted(ds.raw_values[k].keys())
            ]
            (tmp_raw / f"nyfed_{k}.json").write_text(
                json.dumps({"pd": {"timeseries": ts_rows}}), encoding="utf-8"
            )
        for yr in TREASURY_PAR_YEARS:
            yr_dates = sorted(dt for dt in ds.par_curve_dates if dt.year == yr)
            lines = ["Date,1 Mo"] + [f"{dt.strftime('%m/%d/%Y')},4.50" for dt in yr_dates]
            (tmp_raw / f"treasury_par_curve_{yr}.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (tmp_raw / "fiscaldata_auctions.json").write_text(
            json.dumps({"data": ds.auction_rows}), encoding="utf-8"
        )
        loaded_ds = load_raw_dataset(tmp_raw, cfg=DEFAULT_RULES)
        loaded_out = evaluate_dataset(loaded_ds, cfg=DEFAULT_RULES)
        tmp_res = Path(tmpdir) / "results.csv"
        tmp_scr = Path(tmpdir) / "registration_score.csv"
        tmp_chk = Path(tmpdir) / "checks.csv"
        write_csv(
            tmp_res,
            ["id", "window", "measure", "value", "yardstick", "n", "percentile", "rule", "status"],
            loaded_out.results_rows,
        )
        write_csv(
            tmp_scr,
            ["id", "status", "prediction", "outcome", "credence", "brier_score"],
            loaded_out.score_rows,
        )
        write_csv(
            tmp_chk,
            [
                "check_id",
                "category",
                "status",
                "detail",
                "value",
                "tolerance",
                "n_checked",
                "n_within_tolerance",
                "max_abs_diff",
                "worst_asof",
            ],
            loaded_out.checks_rows,
        )
        res_hdr = tmp_res.read_text(encoding="utf-8").splitlines()[0]
        scr_lines = tmp_scr.read_text(encoding="utf-8").splitlines()
        chk_hdr = tmp_chk.read_text(encoding="utf-8").splitlines()[0]
        roundtrip_ok = (
            res_hdr == "id,window,measure,value,yardstick,n,percentile,rule,status"
            and len(scr_lines) == 6
            and scr_lines[0] == "id,status,prediction,outcome,credence,brier_score"
            and chk_hdr.startswith("check_id,category,status,detail,")
            and loaded_out.summary["scored"]["T1"]["status"] == "FIRED"
            and loaded_out.summary["brier_score"] == out_base.summary["brier_score"]
        )
    check(
        "raw_load_and_csv_roundtrip",
        roundtrip_ok,
        f"results={len(loaded_out.results_rows)}, score={len(loaded_out.score_rows)}, checks={len(loaded_out.checks_rows)}",
    )

    # -----------------------------------------------------------------------
    # Part 2: Mutant suite (>= 8 mutants applied one at a time; each MUST be caught)
    # -----------------------------------------------------------------------
    mutants: List[Tuple[str, bool, str]] = []

    # Mutant 1: interpolated percentile instead of count(y <= x)/n
    m1_cfg = RuleConfig(percentile_mode="interpolated")
    # 18 values <= 18 out of 20: exact = 18/20 = 0.90 (High), interpolated rank = 17/19 = 0.8947 (NOT High)
    ys20 = list(range(1, 21))
    _, exact_h, _ = compute_percentile(18.0, ys20, DEFAULT_RULES)
    _, mut_h, _ = compute_percentile(18.0, ys20, m1_cfg)
    mutants.append(
        (
            "mutant_01_interpolated_percentile",
            (exact_h is True) and (mut_h is False),
            f"exact_high={exact_h}, mutant_high={mut_h}",
        )
    )

    # Mutant 2: baseline w-13..w-1 instead of w-14..w-2
    m2_cfg = RuleConfig(baseline_start_lag=13, baseline_end_lag=1)
    ds_m2 = make_synthetic_dataset(t1_mode="nov18_spike")
    out_m2_true = evaluate_dataset(ds_m2, DEFAULT_RULES)
    out_m2_mut = evaluate_dataset(ds_m2, m2_cfg)
    mutants.append(
        (
            "mutant_02_baseline_w13_to_w1",
            out_m2_true.summary["scored"]["T1"]["status"] == "FIRED"
            and out_m2_mut.summary["scored"]["T1"]["status"] == "NOT_FIRED",
            f"true={out_m2_true.summary['scored']['T1']['status']}, mutant={out_m2_mut.summary['scored']['T1']['status']}",
        )
    )

    # Mutant 3: null "*" treated as zero in corporate 4-bucket sum
    m3_cfg = RuleConfig(null_as_zero=True)
    ds_m3_true = make_synthetic_dataset(c2_mode="null_bucket", cfg_for_parsing=DEFAULT_RULES)
    ds_m3_mut = make_synthetic_dataset(c2_mode="null_bucket", cfg_for_parsing=m3_cfg)
    out_m3_true = evaluate_dataset(ds_m3_true, DEFAULT_RULES)
    out_m3_mut = evaluate_dataset(ds_m3_mut, m3_cfg)
    mutants.append(
        (
            "mutant_03_null_treated_as_zero",
            out_m3_true.summary["scored"]["C2"]["status"] == "NO READING"
            and out_m3_mut.summary["scored"]["C2"]["status"] != "NO READING",
            f"true={out_m3_true.summary['scored']['C2']['status']}, mutant={out_m3_mut.summary['scored']['C2']['status']}",
        )
    )

    # Mutant 4: T1 ratio-only (ignores per-session level High requirement)
    m4_cfg = RuleConfig(t1_require_level=False)
    ds_m4 = make_synthetic_dataset(t1_mode="ratio_only")
    out_m4_true = evaluate_dataset(ds_m4, DEFAULT_RULES)
    out_m4_mut = evaluate_dataset(ds_m4, m4_cfg)
    mutants.append(
        (
            "mutant_04_t1_ratio_only",
            out_m4_true.summary["scored"]["T1"]["status"] == "NOT_FIRED"
            and out_m4_mut.summary["scored"]["T1"]["status"] == "FIRED",
            f"true={out_m4_true.summary['scored']['T1']['status']}, mutant={out_m4_mut.summary['scored']['T1']['status']}",
        )
    )

    # Mutant 5: T2 sum-only (ignores leg High requirement)
    m5_cfg = RuleConfig(t2_require_leg=False)
    ds_m5 = make_synthetic_dataset(t2_mode="sum_only")
    out_m5_true = evaluate_dataset(ds_m5, DEFAULT_RULES)
    out_m5_mut = evaluate_dataset(ds_m5, m5_cfg)
    mutants.append(
        (
            "mutant_05_t2_sum_only",
            out_m5_true.summary["scored"]["T2"]["status"] == "NOT_FIRED"
            and out_m5_mut.summary["scored"]["T2"]["status"] == "FIRED",
            f"true={out_m5_true.summary['scored']['T2']['status']}, mutant={out_m5_mut.summary['scored']['T2']['status']}",
        )
    )

    # Mutant 6: early close not counted as a session
    m6_cfg = RuleConfig(count_early_closes=False)
    sess_true = count_sessions_per_week(spans, ds.par_curve_dates, ds.early_close_dates, DEFAULT_RULES)
    sess_mut = count_sessions_per_week(spans, ds.par_curve_dates, ds.early_close_dates, m6_cfg)
    mutants.append(
        (
            "mutant_06_early_close_not_session",
            sess_true[idx_early] == 3 and sess_mut[idx_early] == 2,
            f"true_sessions={sess_true[idx_early]} (valid), mutant_sessions={sess_mut[idx_early]} (falsely dropped)",
        )
    )

    # Mutant 7: week 2026-11-18 included in the 25-Nov primary baseline
    m7_cfg = RuleConfig(include_nov18_in_primary_baseline=True)
    ds_m7 = make_synthetic_dataset(t1_mode="nov18_spike")
    out_m7_true = evaluate_dataset(ds_m7, DEFAULT_RULES)
    out_m7_mut = evaluate_dataset(ds_m7, m7_cfg)
    mutants.append(
        (
            "mutant_07_nov18_in_primary_baseline",
            out_m7_true.summary["scored"]["T1"]["status"] == "FIRED"
            and out_m7_mut.summary["scored"]["T1"]["status"] == "NOT_FIRED",
            f"true={out_m7_true.summary['scored']['T1']['status']}, mutant={out_m7_mut.summary['scored']['T1']['status']}",
        )
    )

    # Mutant 8: scored week included in its own yardstick
    m8_cfg = RuleConfig(include_scored_in_yardstick=True)
    # 8 values <= 9 out of 9 yardstick values: exact = 8/9 = 0.8889 (NOT High);
    # with scored week included: 9/10 = 0.90 (HIGH!)
    ys9 = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0]
    _, true_h8, _ = compute_percentile(9.0, ys9, DEFAULT_RULES)
    _, mut_h8, _ = compute_percentile(9.0, ys9, m8_cfg)
    mutants.append(
        (
            "mutant_08_scored_week_in_yardstick",
            (true_h8 is False) and (mut_h8 is True),
            f"true_high={true_h8} (8/9), mutant_high={mut_h8} (9/10)",
        )
    )

    # Mutant 9: gap > 8 days not checked in baseline
    m9_cfg = RuleConfig(check_gaps=False)
    ds_m9 = make_synthetic_dataset(primary_baseline_gap=True)
    out_m9_true = evaluate_dataset(ds_m9, DEFAULT_RULES)
    out_m9_mut = evaluate_dataset(ds_m9, m9_cfg)
    mutants.append(
        (
            "mutant_09_gap_over_8d_ignored",
            out_m9_true.summary["scored"]["T1"]["status"] == "NO READING"
            and out_m9_mut.summary["scored"]["T1"]["status"] != "NO READING",
            f"true={out_m9_true.summary['scored']['T1']['status']}, mutant={out_m9_mut.summary['scored']['T1']['status']}",
        )
    )

    # Mutant 10: auction week requires 2y OR 5y instead of BOTH
    m10_cfg = RuleConfig(auction_require_both=False)
    auc_true = classify_auction_weeks(spans, m_auc, DEFAULT_RULES)
    auc_mut = classify_auction_weeks(spans, m_auc, m10_cfg)
    mutants.append(
        (
            "mutant_10_auction_or_instead_of_and",
            sum(auc_true) < sum(auc_mut),
            f"true_auction_weeks={sum(auc_true)}, mutant_auction_weeks={sum(auc_mut)}",
        )
    )

    for m_name, caught, detail in mutants:
        check(
            f"{m_name} [CAUGHT]" if caught else f"{m_name} [NOT CAUGHT]",
            caught,
            detail,
        )

    total = passed + failed
    print(f"SELFTEST SUMMARY: {passed}/{total} PASSED, {failed} FAILED ({len(mutants)} mutants tested)")
    return 0 if failed == 0 else 1


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="DF1 Primary Dealer Flows pre-registered test (spec version 3)."
    )
    sub = parser.add_subparsers(dest="mode", required=True)

    sub.add_parser("selftest", help="Run offline synthetic checks and mutant suite.")

    p_fetch = sub.add_parser(
        "fetch",
        help="Fetch raw data from NY Fed, Treasury Par Curve, and FiscalData (network mode).",
    )
    p_fetch.add_argument(
        "--cap-asof",
        default=None,
        help=f"Discard NY Fed primary-dealer rows after YYYY-MM-DD (default: {DEFAULT_CAP_ASOF}).",
    )
    p_fetch.add_argument(
        "--no-cap",
        action="store_true",
        help="Lift the as-of date cap (supervisor use only after release).",
    )

    sub.add_parser("build", help="Offline build from raw files to output CSVs.")

    args = parser.parse_args(argv)

    if args.mode == "selftest":
        return cmd_selftest()

    if args.mode == "fetch":
        if args.no_cap and args.cap_asof is not None:
            parser.error("Cannot combine --no-cap with --cap-asof.")
        if args.no_cap:
            return cmd_fetch(cap_asof=None, no_cap=True)
        cap_str = args.cap_asof or DEFAULT_CAP_ASOF
        try:
            cap_d = parse_iso_date(cap_str)
        except ValueError:
            parser.error(f"Invalid --cap-asof date (expected YYYY-MM-DD): {cap_str}")
        return cmd_fetch(cap_asof=cap_d, no_cap=False)

    if args.mode == "build":
        return cmd_build()

    parser.error(f"Unknown mode: {args.mode}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
