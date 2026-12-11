#!/usr/bin/env python3
"""Offline D1/D2/D3 series refresh: 23 Aug 2026 vintage vs 11 Dec 2026 vintage.

Reads data/series.tsv (append-only) and data/history/<key>.csv. No network.
Writes:
  data/d123_refresh/vintage_diff_20260823_20261211.csv   (the vintage diff, every key)
  and, if _research/2026-12-11-D1-D2-D3-Series-Refresh.md exists, replaces the
  blocks between  <!-- GEN:name -->  and  <!-- /GEN:name -->  with regenerated tables.
Text outside the markers (the verdict tables) is hand-written and is NOT regenerated.

Usage:  python3 bin/d123_refresh.py            (from the repo root, or anywhere)
"""
import csv, os, re, sys, datetime, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSV = os.path.join(ROOT, "data", "series.tsv")
HIST = os.path.join(ROOT, "data", "history")
OUT_CSV = os.path.join(ROOT, "data", "d123_refresh", "vintage_diff_20260823_20261211.csv")
NOTE = os.path.join(ROOT, "_research", "2026-12-11-D1-D2-D3-Series-Refresh.md")
AUG, DEC = "2026-08-23", "2026-12-11"
REV_TOL = 0.6   # series.tsv stores some values rounded to $1bn (e.g. uninsured 8373.0 vs history 8373.5)


def load():
    rows = []
    with open(TSV, encoding="utf-8") as f:
        next(f)
        for ln in f:
            p = ln.rstrip("\n").split("\t", 6)
            if len(p) < 6:
                continue
            p += [""] * (7 - len(p))
            try:
                val = float(p[3])
            except ValueError:      # WITHDRAWN / ranges / verdict strings: not numeric, never in the two vintages used
                continue
            rows.append(dict(pulled=p[0], key=p[1], asof=p[2], value=val, unit=p[4], source=p[5], note=p[6]))
    return rows


def latest(rows, prefix):
    out, cnt, vals = {}, {}, {}
    for r in rows:
        if r["pulled"].startswith(prefix):
            cnt[r["key"]] = cnt.get(r["key"], 0) + 1
            vals.setdefault(r["key"], []).append((r["pulled"], r["asof"], r["value"]))
            if r["key"] not in out or r["pulled"] >= out[r["key"]]["pulled"]:
                out[r["key"]] = r
    return out, cnt, vals


def period_end(s):
    """'2026-07-31' -> date; '2026-07' -> last day of month."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return datetime.date.fromisoformat(s)
    if re.fullmatch(r"\d{4}-\d{2}", s):
        y, m = int(s[:4]), int(s[5:])
        return (datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1))
    raise ValueError(s)


_hist = {}
def history(key):
    if key not in _hist:
        p = os.path.join(HIST, key + ".csv")
        d = {}
        if os.path.exists(p):
            with open(p) as f:
                next(f)
                for ln in f:
                    a, b = ln.strip().split(",", 1)
                    d[a] = float(b)
        _hist[key] = d
    return _hist[key]


def last_in_month(key, ym):
    """Last observation dated within calendar month ym ('2023-06'). Same rule reproduces every printed base."""
    h = history(key)
    ds = [d for d in h if d.startswith(ym)]
    return (max(ds), h[max(ds)]) if ds else (None, None)


def fmt(x, nd=1):
    return "" if x is None else f"{x:,.{nd}f}"


def rnd(x):
    return int(math.floor(abs(x) + 0.5)) * (1 if x >= 0 else -1)


# ------------------------------------------------------------------ vintage diff
def vintage_diff(rows):
    aug, _, _ = latest(rows, AUG)
    dec, dcnt, dvals = latest(rows, DEC)
    first = {}
    for r in rows:
        first.setdefault(r["key"], r["pulled"])
    out = []
    for k in sorted(set(aug) | set(dec)):
        a, d = aug.get(k), dec.get(k)
        rec = dict(key=k, unit=(a or d)["unit"],
                   aug_pulled_at=a["pulled"] if a else "", aug_period=a["asof"] if a else "", aug_value=a["value"] if a else None,
                   dec_pulled_at=d["pulled"] if d else "", dec_period=d["asof"] if d else "", dec_value=d["value"] if d else None,
                   change=None, pct_change=None, status="", flags="")
        fl = []
        if a and d:
            rec["change"] = d["value"] - a["value"]
            rec["pct_change"] = (100 * rec["change"] / a["value"]) if a["value"] else None
            if a["unit"] != d["unit"]:
                fl.append("UNIT_MISMATCH")
            if a["source"] != d["source"]:
                fl.append("SOURCE_STRING_CHANGED")
            stale = period_end(d["asof"]) <= period_end(a["asof"])
            rec["status"] = "stale" if stale else "updated"
            if stale:
                fl.append("dec_period_not_later_than_aug")
                if d["value"] != a["value"]:
                    fl.append("same_period_value_changed(revision)")
        elif a:
            rec["status"] = "dropped"
        else:
            rec["status"] = "new"
            fl.append("first_pulled_" + first[k][:10])
        if d and dcnt[k] > 1:
            vs = {(x[1], x[2]) for x in dvals[k]}
            fl.append(f"{dcnt[k]}_dec_pulls" + ("_DIFFER" if len(vs) > 1 else "_identical"))
        # restatement: current history value at the Aug period vs the value printed in the Aug vintage
        rec["aug_period_value_now"] = None
        rec["revision_of_aug_period"] = None
        if a:
            h = history(k)
            if a["asof"] in h:
                rec["aug_period_value_now"] = h[a["asof"]]
                diff = h[a["asof"]] - a["value"]
                rec["revision_of_aug_period"] = diff
                if abs(diff) > REV_TOL:
                    fl.append("AUG_PERIOD_RESTATED_IN_HISTORY")
        rec["flags"] = ";".join(fl)
        out.append(rec)
    return out


def write_csv(vd):
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    cols = ["key", "unit", "aug_pulled_at", "aug_period", "aug_value", "dec_pulled_at", "dec_period", "dec_value",
            "change", "pct_change", "status", "aug_period_value_now", "revision_of_aug_period", "flags"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        for r in vd:
            row = []
            for c in cols:
                v = r[c]
                if v is None:
                    v = ""
                elif isinstance(v, float):
                    v = f"{v:.4f}".rstrip("0").rstrip(".") if c == "pct_change" else repr(round(v, 6))
                row.append(v)
            w.writerow(row)


def counts(vd):
    n = lambda s: sum(1 for r in vd if r["status"] == s)
    aug_n = n("updated") + n("stale") + n("dropped")
    dec_n = n("updated") + n("stale") + n("new")
    return dict(aug=aug_n, dec=dec_n, matched=n("updated") + n("stale"), updated=n("updated"), stale=n("stale"),
                dropped=n("dropped"), new=n("new"), union=len(vd))


def block_vintage(vd):
    c = counts(vd)
    L = [f"Keys in the 2026-08-23 vintage: {c['aug']}. Keys in the 2026-12-11 vintage (latest pull per key): {c['dec']}. "
         f"Matched (in both): {c['matched']} of {c['aug']} August keys; of those, {c['updated']} have a later period and "
         f"{c['stale']} are stale (Dec period not later than Aug period). Dropped (in Aug, absent in Dec): {c['dropped']} of {c['aug']}. "
         f"New (in Dec, not in the Aug-23 vintage): {c['new']} of {c['dec']}.", "",
         "| key | unit | Aug period | Aug value | Dec period | Dec value | change | % change | status | flags |", "|---|---|---|---:|---|---:|---:|---:|---|---|"]
    order = {"updated": 0, "stale": 1, "dropped": 2, "new": 3}
    for r in sorted(vd, key=lambda r: (order[r["status"]], r["key"])):
        pc = "" if r["pct_change"] is None else f"{r['pct_change']:+.1f}%"
        ch = "" if r["change"] is None else f"{r['change']:+,.2f}".rstrip("0").rstrip(".")
        L.append(f"| {r['key']} | {r['unit']} | {r['aug_period']} | {fmt(r['aug_value'])} | {r['dec_period']} | {fmt(r['dec_value'])} | {ch} | {pc} | {r['status']} | {r['flags']} |")
    return "\n".join(L)


# ------------------------------------------------------------------ base-date deltas
# (label, key or formula, printed base, printed Aug latest, printed delta, where printed)
D1S3 = "D1 s.3 (findings/2026-08-22-D1-Bill-Supply-vs-Shadow-Money.md:63-79)"
JUN23 = [
    ("Bills outstanding", "bills_outstanding_total_bn", 4467, 6989, 2522),
    ("ON RRP", "fed_on_rrp_bn", 2034, 0.2, -2034),
    ("MMF repo with the Fed", "mmf_repo_with_fed_bn", 1906, 7, -1899),
    ("MMF Treasuries", "mmf_treasuries_bn", 1244, 3453, 2209),
    ("MMF total", "mmf_total_investments_bn", 5919, 8412, 2493),
    ("MMF Treasury repo, all cpty", "mmf_treasury_repo_bn", 2613, 1798, -815),
    ("implied Treasury repo non-Fed", "mmf_treasury_repo_bn-mmf_repo_with_fed_bn", 707, 1791, 1084),
    ("MMF FICC-cleared repo", "mmf_repo_ficc_cleared_bn", 335, 1076, 741),
    ("MMF agency repo", "mmf_agency_repo_bn", 553, 958, 405),
    ("MMF agency securities", "mmf_agency_securities_bn", 755, 1215, 460),
    ("MMF private-collateral repo", "mmf_repo_other_collateral_bn", 67, 169, 102),
    ("Uninsured deposits", "uninsured_deposits_all_insts_bn", 7330, 8373, 1043),
    ("Large time deposits", "large_time_deposits_bn", 1963, 2538, 575),
    ("Financial CP", "financial_cp_bn", 597, 623, 26),
    ("ABCP", "abcp_outstanding_bn", 289, 488, 199),
    ("Reserve balances", "reserve_balances_bn", 3172, 2935, -237),
    ("Foreign-official RRP", "foreign_official_rrp_bn", 327, 373, 47),
    ("Private stack (uninsured+LTD+FinCP+ABCP)", "uninsured_deposits_all_insts_bn+large_time_deposits_bn+financial_cp_bn+abcp_outstanding_bn", 10179, 12022, 1843),
]
# YE2021 bases printed in D1 s.2 line 41-53 (col 2021) and D3 s.8 / s.9
YE21 = [
    ("Bills outstanding", "bills_outstanding_total_bn", 3770, "D1:41"),
    ("ON RRP", "fed_on_rrp_bn", 1905, "D1:42"),
    ("Reserve balances", "reserve_balances_bn", 4116, "D1:43"),
    ("MMF total (OFR)", "mmf_total_investments_bn", 5229, "D1:44"),
    ("MMF Treasuries", "mmf_treasuries_bn", 1822, "D1:45"),
    ("MMF repo with the Fed", "mmf_repo_with_fed_bn", 1740, "D1:46"),
    ("MMF FICC-cleared repo", "mmf_repo_ficc_cleared_bn", 97, "D1:47"),
    ("MMF private-collateral repo", "mmf_repo_other_collateral_bn", 53, "D1:48"),
    ("MMF bank-related assets", "mmf_bank_related_assets_bn", 302, "D1:49"),
    ("Uninsured deposits", "uninsured_deposits_all_insts_bn", 8804, "D1:50"),
    ("Large time deposits", "large_time_deposits_bn", 1394, "D1:51"),
    ("Financial CP", "financial_cp_bn", 580, "D1:52"),
    ("ABCP", "abcp_outstanding_bn", 269, "D1:53"),
    ("HF QHF net assets", "hf_qhf_net_assets_bn", 4182, "D3:158"),
    ("HF unencumbered cash", "hf_unencumbered_cash_bn", 522, "D3:159"),
    ("HF collateral posted, total", "hf_collateral_posted_cashlike_bn+hf_collateral_posted_securities_bn+hf_collateral_posted_other_bn", 4384, "D3:173"),
    ("HF collateral cash-like", "hf_collateral_posted_cashlike_bn", 1442, "D3:174"),
    ("HF collateral securities", "hf_collateral_posted_securities_bn", 2688, "D3:175"),
    ("HF secured borrowing, total", "hf_repo_borrowing_bn+hf_prime_brokerage_borrowing_bn+hf_other_secured_borrowing_bn", 3760, "D3:176"),
    ("HF repo borrowing", "hf_repo_borrowing_bn", 1151, "D3:177"),
    ("HF prime-brokerage borrowing", "hf_prime_brokerage_borrowing_bn", 1975, "D3:178"),
    ("HF other secured", "hf_other_secured_borrowing_bn", 634, "D3:179"),
    ("HF collateral posted minus secured borrowing", "hf_collateral_posted_cashlike_bn+hf_collateral_posted_securities_bn+hf_collateral_posted_other_bn-hf_repo_borrowing_bn-hf_prime_brokerage_borrowing_bn-hf_other_secured_borrowing_bn", 624, "D3:180"),
    ("HF long UST exposure", "hf_long_treasury_exposure_bn", 1001, "D3:181"),
    ("HF short UST exposure", "hf_short_treasury_exposure_bn", 759, "D3:182"),
    ("HF gross assets", "hf_qhf_gross_assets_bn", 8323, "D3:183"),
    ("CCP initial margin, 15 CCPs", "ccp_im_required_15ccp_fia_bn", 757, "D3:220"),
]
# printed YE2021->latest changes: key -> (printed Aug latest, printed delta, where)
YE21_PRINTED_LATEST = {
    "HF QHF net assets": (4918, None, "D3:158"),
    "HF unencumbered cash": (702, 180, "D3:162 (+$180bn, +34%)"),
    "HF collateral posted, total": (8211, 3827, "D3:173,185 (+87%; '$3.8trn more')"),
    "HF collateral cash-like": (2921, None, "D3:174 (+103%)"),
    "HF collateral securities": (4924, None, "D3:175 (+83%)"),
    "HF secured borrowing, total": (7245, None, "D3:176 (+93%)"),
    "HF repo borrowing": (3243, None, "D3:177 (+182%; x2.8 at :186)"),
    "HF prime-brokerage borrowing": (3221, None, "D3:178 (+63%; x1.6 at :187)"),
    "HF other secured": (781, None, "D3:179 (+23%)"),
    "HF collateral posted minus secured borrowing": (966, None, "D3:180 (+55%)"),
    "HF long UST exposure": (2348, None, "D3:181 (+135%)"),
    "HF short UST exposure": (1567, None, "D3:182 (+106%)"),
    "HF gross assets": (12626, None, "D3:183 (+52%)"),
    "CCP initial margin, 15 CCPs": (1071, 314, "D3:221,225 (+41%; '$314bn')"),
    "Uninsured deposits": (8373, -431, "D1:121-122 ('-$0.4trn'); CORRECTIONS.md:487"),
    "MMF total (OFR)": (8412, None, "(not printed; D3:18 '$3.0trn -> $8.4trn' is 2013)"),
}
PRINTED_PCT = {  # YE2021->2026Q1 printed percentages
    "HF collateral posted, total": 87, "HF collateral cash-like": 103, "HF collateral securities": 83,
    "HF secured borrowing, total": 93, "HF repo borrowing": 182, "HF prime-brokerage borrowing": 63,
    "HF other secured": 23, "HF collateral posted minus secured borrowing": 55, "HF long UST exposure": 135,
    "HF short UST exposure": 106, "HF gross assets": 52, "CCP initial margin, 15 CCPs": 41, "HF unencumbered cash": 34,
}


def evalf(expr, getter):
    """expr like 'a+b-c' of keys; getter(key)->float or None."""
    toks = re.findall(r"[+-]?[a-z0-9_]+", expr)
    tot = 0.0
    for t in toks:
        sign = -1 if t.startswith("-") else 1
        k = t.lstrip("+-")
        v = getter(k)
        if v is None:
            return None
        tot += sign * v
    return tot


def base_getter(ym):
    def g(k):
        return last_in_month(k, ym)[1]
    return g


def latest_getter(vint):
    def g(k):
        return vint[k]["value"] if k in vint else None
    return g


def match(c, printed, tol=1):
    if c is None:
        return "n/a"
    d = abs(rnd(c) - rnd(printed)) if isinstance(printed, int) else abs(c - printed)
    if isinstance(printed, int):
        return "EXACT" if d == 0 else ("+-1 (rounding)" if d <= tol else f"DIFF {rnd(c)} vs {printed}")
    return "EXACT" if d < 0.05 else f"DIFF {c:.1f} vs {printed}"


def block_jun23(rows):
    aug, _, _ = latest(rows, AUG)
    dec, _, _ = latest(rows, DEC)
    ga, gd, gb = latest_getter(aug), latest_getter(dec), base_getter("2023-06")
    L = ["Rule used (reproduces every printed base): base value = the last observation dated inside the base month "
         "(June 2023) in `data/history/<key>.csv`; latest = the key's value in the named vintage in `data/series.tsv`; "
         "delta = latest minus base, in $bn. Check column compares my recomputation from the AUGUST vintage with the number "
         f"printed in {D1S3}.", "",
         "| series | Jun-23 base (history) | printed base | Aug latest (period) | printed latest | Aug delta | printed delta | check | Dec latest (period) | **Dec delta** | Dec delta % of base |",
         "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    for lab, expr, pb, pl, pd in JUN23:
        b = evalf(expr, gb); la = evalf(expr, ga); ld = evalf(expr, gd)
        keys = [t.lstrip("+-") for t in re.findall(r"[+-]?[a-z0-9_]+", expr)]
        pa = ",".join(sorted({aug[k]["asof"] for k in keys if k in aug}))
        pdc = ",".join(sorted({dec[k]["asof"] for k in keys if k in dec})) if all(k in dec for k in keys) else "ABSENT in Dec"
        da = None if (b is None or la is None) else la - b
        dd = None if (b is None or ld is None) else ld - b
        chk = f"base {match(b, pb)}; latest {match(la, pl)}; delta {match(da, pd)}"
        pct = "" if dd is None or not b else f"{100*dd/b:+.1f}%"
        L.append(f"| {lab} | {fmt(b)} | {pb:,} | {fmt(la)} ({pa}) | {pl:,} | {'' if da is None else f'{da:+,.1f}'} | {pd:+,} | {chk} | "
                 f"{fmt(ld) if ld is not None else 'n/a'} ({pdc}) | {'' if dd is None else f'**{dd:+,.1f}**'} | {pct} |")
    L += ["", "Not reproducible from these files: Treasury General Account (`WTREGEN`, 391 -> 954 printed at D1:78) - no `tga` key in series.tsv or data/history; "
          "the long-run 2013->2025 claim is tested in the next block."]
    return "\n".join(L)


def block_ye21(rows):
    aug, _, _ = latest(rows, AUG)
    dec, _, _ = latest(rows, DEC)
    ga, gd, gb = latest_getter(aug), latest_getter(dec), base_getter("2021-12")
    L = ["Rule used: base = last observation dated inside December 2021 in `data/history/<key>.csv`; latest as above. "
         "Composite rows are sums/differences of the keys named in the script (`YE21` list). Printed latest/delta/percent are from the cited lines.", "",
         "| series | YE2021 base | printed base | base check | Aug latest (period) | printed latest | Aug delta | printed delta | Aug % | printed % | Dec latest (period) | **Dec delta** | **Dec %** | where printed |",
         "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for lab, expr, pb, where in YE21:
        b = evalf(expr, gb); la = evalf(expr, ga); ld = evalf(expr, gd)
        keys = [t.lstrip("+-") for t in re.findall(r"[+-]?[a-z0-9_]+", expr)]
        pa = ",".join(sorted({aug[k]["asof"] for k in keys if k in aug}))
        pdc = ",".join(sorted({dec[k]["asof"] for k in keys if k in dec})) if all(k in dec for k in keys) else "ABSENT in Dec"
        pl, pdl, wh = YE21_PRINTED_LATEST.get(lab, (None, None, where))
        da = None if (b is None or la is None) else la - b
        dd = None if (b is None or ld is None) else ld - b
        pa_pct = "" if da is None else f"{100*da/b:+.0f}%"
        pd_pct = "" if dd is None else f"{100*dd/b:+.0f}%"
        pp = PRINTED_PCT.get(lab)
        L.append(f"| {lab} | {fmt(b)} | {pb:,} | {match(b, pb)} | {fmt(la)} ({pa}) | {'' if pl is None else format(pl,',')} | "
                 f"{'' if da is None else f'{da:+,.1f}'} | {'' if pdl is None else f'{pdl:+,}'} | {pa_pct} | {'' if pp is None else f'{pp:+d}%'} | "
                 f"{fmt(ld) if ld is not None else 'n/a'} ({pdc}) | {'' if dd is None else f'**{dd:+,.1f}**'} | {pd_pct} | {wh} |")
    return "\n".join(L)


def block_ratios(rows):
    aug, _, _ = latest(rows, AUG)
    dec, _, _ = latest(rows, DEC)
    def v(vint, *ks):
        return evalf("+".join(ks), latest_getter(vint))
    b21 = base_getter("2021-12")
    L = ["| ratio | printed | Aug vintage (2026Q1) | Dec vintage (2026Q2) |", "|---|---|---:|---:|"]
    nav_a, nav_d = v(aug, "hf_qhf_net_assets_bn"), v(dec, "hf_qhf_net_assets_bn")
    L.append(f"| HF unencumbered cash / QHF NAV (D3:160 '21% -> 14%'; 2013 value 20.9 from history) | 14.3% at 2026Q1 | {100*v(aug,'hf_unencumbered_cash_bn')/nav_a:.1f}% | {100*v(dec,'hf_unencumbered_cash_bn')/nav_d:.1f}% |")
    L.append(f"| HF unencumbered cash / MMF total (D3:162 '8% of MMF assets'; MMF Jul-26 vs Oct-26, dates differ) | 8% | {100*v(aug,'hf_unencumbered_cash_bn')/v(aug,'mmf_total_investments_bn'):.1f}% | {100*v(dec,'hf_unencumbered_cash_bn')/v(dec,'mmf_total_investments_bn'):.1f}% |")
    for lab, k, pr in (("HF repo borrowing multiple vs YE2021 (D3:186 'x2.8')", "hf_repo_borrowing_bn", "2.8"), ("HF prime-brokerage multiple vs YE2021 (D3:187 'x1.6')", "hf_prime_brokerage_borrowing_bn", "1.6")):
        L.append(f"| {lab} | {pr} | {v(aug,k)/b21(k):.2f} | {v(dec,k)/b21(k):.2f} |")
    cp = lambda vint: v(vint, "hf_collateral_posted_cashlike_bn", "hf_collateral_posted_securities_bn", "hf_collateral_posted_other_bn")
    L.append(f"| Collateral posted total, $bn (D3:185 '$8.2trn') | 8,211 | {cp(aug):,.0f} | {cp(dec):,.0f} |")
    L.append(f"| Collateral posted minus YE2021 4,384, $bn (D3:189,RS:446 '$3.8trn more') | 3.8trn | {cp(aug)-4384:,.0f} | {cp(dec)-4384:,.0f} |")
    L.append(f"| CCP IM increment vs YE2021 757.2, $bn (D3:225 '$314bn') | 314 | {v(aug,'ccp_im_required_15ccp_fia_bn')-757.2:,.1f} | {v(dec,'ccp_im_required_15ccp_fia_bn')-757.2:,.1f} |")
    L.append(f"| OFR MMF total increment vs YE2021 5,228.7, $bn (OFR analogue of D3's Z.1 '$3.1trn MMF increment', D3:225) | (Z.1: 3.1trn) | {v(aug,'mmf_total_investments_bn')-5228.7:,.1f} | {v(dec,'mmf_total_investments_bn')-5228.7:,.1f} |")
    L.append(f"| OFR MMF total growth vs YE2021, % (OFR analogue of Z.1 '+59%', D3:26,64,221) | (Z.1: +59%) | {100*(v(aug,'mmf_total_investments_bn')/5228.7-1):.1f}% | {100*(v(dec,'mmf_total_investments_bn')/5228.7-1):.1f}% |")
    return "\n".join(L)


HFK = [("QHF net assets", "hf_qhf_net_assets_bn"), ("Unencumbered cash", "hf_unencumbered_cash_bn"),
       ("Collateral posted, total", "hf_collateral_posted_cashlike_bn+hf_collateral_posted_securities_bn+hf_collateral_posted_other_bn"),
       ("Secured borrowing, total", "hf_repo_borrowing_bn+hf_prime_brokerage_borrowing_bn+hf_other_secured_borrowing_bn"),
       ("Repo borrowing", "hf_repo_borrowing_bn"), ("Prime-brokerage borrowing", "hf_prime_brokerage_borrowing_bn"),
       ("Gross assets", "hf_qhf_gross_assets_bn")]


def block_hfq1(rows):
    """2026Q1 as printed in the Aug vintage vs 2026Q1 as it stands in data/history now (OFR/Form PF restatement) vs 2026Q2."""
    aug, _, _ = latest(rows, AUG)
    dec, _, _ = latest(rows, DEC)
    ga, gd = latest_getter(aug), latest_getter(dec)
    g21 = base_getter("2021-12")
    gq1 = lambda k: history(k).get("2026-03-31")
    L = ["| QHF series, $bn | YE2021 | 2026Q1 as printed (Aug pull) | 2026Q1 now in history (restated) | 2026Q2 (Dec pull) | YE21->Q1 printed | YE21->Q1 restated | YE21->Q2 | Q1(restated)->Q2 |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for lab, e in HFK:
        b, a, q, d = evalf(e, g21), evalf(e, ga), evalf(e, gq1), evalf(e, gd)
        L.append(f"| {lab} | {b:,.0f} | {a:,.0f} | {q:,.0f} | {d:,.0f} | {100*(a/b-1):+.0f}% | {100*(q/b-1):+.0f}% | {100*(d/b-1):+.0f}% | {100*(d/q-1):+.1f}% |")
    return "\n".join(L)


def block_fixed(rows):
    L = ["Fixed-endpoint check of the long-run claim (D1:33-35 '2013->2025 bills rose $5.0trn and the same private stack rose $5.0trn'). "
         "Last observation in Dec-2013 / Dec-2025 from `data/history`; these endpoints do not move with the 2026 refresh unless the sources restated them.", "",
         "| series | Dec-2013 | printed | Dec-2025 | printed |", "|---|---:|---:|---:|---:|"]
    spec = [("bills", "bills_outstanding_total_bn", 1592, 6547), ("uninsured", "uninsured_deposits_all_insts_bn", 4071, 8138),
            ("large TD", "large_time_deposits_bn", 1591, 2429), ("financial CP", "financial_cp_bn", 609, 584), ("ABCP", "abcp_outstanding_bn", 255, 421)]
    tot13 = tot25 = 0
    for lab, k, p13, p25 in spec:
        a = last_in_month(k, "2013-12")[1]; b = last_in_month(k, "2025-12")[1]
        L.append(f"| {lab} | {fmt(a)} | {p13:,} | {fmt(b)} | {p25:,} |")
        if lab != "bills":
            tot13 += a; tot25 += b
    b13, b25 = last_in_month("bills_outstanding_total_bn", "2013-12")[1], last_in_month("bills_outstanding_total_bn", "2025-12")[1]
    L += ["", f"Bills change {b25-b13:+,.0f} (printed +5.0trn); private stack {tot13:,.0f} -> {tot25:,.0f} = {tot25-tot13:+,.0f} (printed +5.0trn)."]
    return "\n".join(L)


# ------------------------------------------------------------------ D2 issuer cash pools
def block_d2cash(rows):
    aug, _, _ = latest(rows, AUG)
    dec, _, _ = latest(rows, DEC)
    # carried (not in series.tsv): Microsoft marketable securities 55.9 and Oracle marketable 0.6, both from D2:149,151
    CARRY = {"microsoft_marketable_securities_current_bn": 55.9, "oracle_marketable_securities_current_bn": 0.6}
    firms = [("Alphabet", "alphabet_cash_equivalents_bn", "alphabet_marketable_securities_current_bn"),
             ("Amazon", "amazon_cash_equivalents_bn", "amazon_marketable_securities_current_bn"),
             ("Meta", "meta_cash_equivalents_bn", "meta_marketable_securities_current_bn"),
             ("Microsoft", "microsoft_cash_equivalents_bn", "microsoft_marketable_securities_current_bn"),
             ("Oracle", "oracle_cash_equivalents_bn", "oracle_marketable_securities_current_bn"),
             ("NVIDIA", "nvidia_cash_equivalents_bn", "nvidia_marketable_securities_current_bn")]
    def val(vint, k):
        if k in vint:
            return vint[k]["value"], vint[k]["asof"]
        return CARRY.get(k), "carried from D2 (no series key)"
    L = ["Six-firm cash and short-term investments, $bn. Microsoft and Oracle marketable securities have no key in series.tsv, "
         "so the figures printed in D2:149,151 (55.9 and 0.6) are carried unchanged in both columns and flagged. "
         "NVIDIA's marketable-securities key changed meaning between the two 11-Dec pulls (see note); three readings shown.", "",
         "| firm | Aug cash | Aug marketable | Aug total | Dec cash (period) | Dec marketable (period) | Dec total |", "|---|---:|---:|---:|---:|---:|---:|"]
    ta = td = 0
    nv_variants = {}
    for f, kc, km in firms:
        ac, _ = val(aug, kc); am, _ = val(aug, km); dc, dpc = val(dec, kc); dm, dpm = val(dec, km)
        if f == "NVIDIA":
            # latest-per-key reading: dm is the 19:41 pull = DebtSecuritiesCurrent 24.4 (2026-10-25)
            eq = dec["nvidia_marketable_equity_securities_current_bn"]["value"]
            nv_variants = {"debt securities only (latest key value)": dc + dm, "debt + equity securities (new key 44.2)": dc + dm + eq,
                           "stale 07:15 pull (49.1, as of 2025-10-26)": dc + 49.1}
        ta += ac + am; td += dc + dm
        L.append(f"| {f} | {ac:.1f} | {am:.1f} | {ac+am:.1f} | {dc:.1f} ({dpc}) | {dm:.1f} ({dpm}) | {dc+dm:.1f} |")
    L.append(f"| **Six-firm total** | | | **{ta:.1f}** (D2:152 prints ~627) | | | **{td:.1f}** (NVIDIA = debt securities only) |")
    nvd = [v for v in nv_variants.values()]
    base_nv = dec["nvidia_cash_equivalents_bn"]["value"] + dec["nvidia_marketable_securities_current_bn"]["value"]
    L += ["", "Dec six-firm total under each NVIDIA reading: " + "; ".join(f"{k}: {td - base_nv + v:.1f}" for k, v in nv_variants.items()) + "."]
    return "\n".join(L)


def fill_note(blocks):
    if not os.path.exists(NOTE):
        print("note not present; blocks printed below\n")
        for k, v in blocks.items():
            print(f"<!-- GEN:{k} -->\n{v}\n<!-- /GEN:{k} -->\n")
        return
    txt = open(NOTE, encoding="utf-8").read()
    for k, v in blocks.items():
        pat = re.compile(rf"(<!-- GEN:{k} -->\n).*?(\n<!-- /GEN:{k} -->)", re.S)
        if not pat.search(txt):
            print(f"WARNING: marker GEN:{k} not found in note")
            continue
        txt = pat.sub(lambda m: m.group(1) + v + m.group(2), txt)
    open(NOTE, "w", encoding="utf-8").write(txt)


def main():
    rows = load()
    vd = vintage_diff(rows)
    write_csv(vd)
    c = counts(vd)
    print("vintage diff:", c)
    blocks = {"vintage": block_vintage(vd), "jun23": block_jun23(rows), "ye21": block_ye21(rows), "ratios": block_ratios(rows),
              "hfq1": block_hfq1(rows), "fixed": block_fixed(rows), "d2cash": block_d2cash(rows)}
    fill_note(blocks)
    if "--print" in sys.argv:
        for k, v in blocks.items():
            print(f"\n## {k}\n{v}")


if __name__ == "__main__":
    main()
