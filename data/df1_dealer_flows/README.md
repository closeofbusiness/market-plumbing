# DF1 Primary Dealer Flows (`data/df1_dealer_flows`)

Data and outputs for the pre-registered primary-dealer test specified in `_research/2026-11-29-DF1-Dealer-Flows-Preregistration.md` (version 3), built by `bin/df1_dealer_flows.py`.

## Sources and licence note

1. **Federal Reserve Bank of New York — Primary Dealer Statistics (FR 2004, series break SBN2024)**
   - Endpoint: `https://markets.newyorkfed.org/api/pd/get/SBN2024/timeseries/<KEY>.json`
   - Public, unaudited weekly dealer aggregates in $ millions, published without an API key under the Federal Reserve Bank of New York's public terms of use. Cite the Federal Reserve Bank of New York Primary Dealer Statistics.
2. **U.S. Department of the Treasury — Daily Treasury Par Yield Curve Rates (2024–2026)**
   - Endpoint: `https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/<YEAR>/all?type=daily_treasury_yield_curve&field_tdr_date_value=<YEAR>&page&_format=csv`
   - Used solely to determine bond-market sessions per report week (weekdays with a published row). U.S. federal government work (public domain); cite the U.S. Department of the Treasury.
3. **U.S. Department of the Treasury FiscalData — Treasury Securities Auctions (`auctions_query`)**
   - Endpoint: `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?filter=auction_date:gte:2024-07-01,security_type:eq:Note&fields=auction_date,security_term,floating_rate&page[size]=1000&sort=auction_date`
   - Used to identify 2-Year and 5-Year fixed-rate Treasury Note auction dates for the T1 auction-week yardstick. For November 2026 if not yet in FiscalData, a frozen fallback table from the U.S. Treasury Tentative Auction Schedule (Q4 2026) is used (`2-Year`: 2026-11-23, `5-Year`: 2026-11-24). U.S. federal government work (public domain); cite U.S. Treasury FiscalData.

## How to run

All modes use Python 3 standard library only:

```bash
# 1. Offline synthetic verification and mutant suite (no network)
python3 bin/df1_dealer_flows.py selftest

# 2. Fetch raw files (network mode; defaults to --cap-asof 2026-11-11)
python3 bin/df1_dealer_flows.py fetch
# Optional explicit cap:
python3 bin/df1_dealer_flows.py fetch --cap-asof 2026-11-11
# Supervisor release run (3 December 2026 and later):
python3 bin/df1_dealer_flows.py fetch --no-cap

# 3. Offline build from data/df1_dealer_flows/raw/
python3 bin/df1_dealer_flows.py build
```

Raw files are stored in `data/df1_dealer_flows/raw/` alongside `raw/fetch_log.csv` (which records the exact `--cap-asof` used).

## Output files and columns

### `results.csv`
Every line in the specification's "Scored lines" and "Reported, no verdict" sections, across both windows (`primary`: week ending 2026-11-25; `secondary`: week ending 2026-11-18).

| Column | Meaning |
|---|---|
| `id` | Line identifier (`T1`, `T2`, `C2`, `C3`, their components, and reported-only lines) |
| `window` | `primary` (week ending 25 Nov 2026) or `secondary` (week ending 18 Nov 2026) |
| `measure` | Human-readable description of the series and transformation |
| `value` | Computed value for the window (blank when `PENDING` or `NO READING`) |
| `yardstick` | Yardstick used (`auction_weeks`, `all_weeks`, or `none` for identities) |
| `n` | Number of computable yardstick observations (scored week excluded) |
| `percentile` | `count(yardstick <= value) / n`, no interpolation (blank when `PENDING`, `NO READING`, or identity) |
| `rule` | Decision rule or `reported_no_verdict` / `identity_reported_only` |
| `status` | `PENDING`, `FIRED`, `NOT_FIRED`, `NO READING`, `HIGH`, `NOT_HIGH`, or `REPORTED` |

### `registration_score.csv`
The four pre-registered verdicts (`T1`, `T2`, `C2`, `C3`) plus one summary row (`BRIER_SCORE`).

| Column | Meaning |
|---|---|
| `id` | `T1`, `T2`, `C2`, `C3`, or `BRIER_SCORE` |
| `status` | `PENDING`, `FIRED`, `NOT_FIRED`, `NO READING` (or `SCORED` on `BRIER_SCORE` once all four resolve) |
| `prediction` | Pre-registered prediction (`fires` for all four lines; `n/a` on `BRIER_SCORE`) |
| `outcome` | `RIGHT` (when `FIRED`), `WRONG` (when `NOT_FIRED`), or `n/a` |
| `credence` | Pre-registered probability (`T1` 0.45, `T2` 0.25, `C2` 0.35, `C3` 0.35) |
| `brier_score` | Mean squared error `mean((credence - fire_bit)^2)` on `BRIER_SCORE`; blank while any line is `PENDING` or `NO READING` |

### `checks.csv`
Reported-only accounting identities (never stop the build or drop a week) and data coverage checks.

| Column | Meaning |
|---|---|
| `check_id` | Check or identity identifier |
| `category` | `identity_reported_only` or `data_check` |
| `status` | `REPORTED_OK`, `REPORTED_EXCEEDS_TOLERANCE`, `OK`, or informational flag |
| `detail` | Description and breakdown of the check |
| `value` | Primary metric for the check (e.g. max absolute discrepancy in $ millions, or count) |
| `tolerance` | Allowed tolerance (`$1M x number of parts` for identities; 8 days for gaps; 3 sessions minimum) |
| `n_checked` | Number of weeks/items evaluated |
| `n_within_tolerance` | Number of weeks/items within tolerance |
| `max_abs_diff` | Maximum absolute discrepancy or gap observed |
| `worst_asof` | As-of date of the largest discrepancy or first flagged event |

### The Treasury position total includes TIPS

`PDPOSGST-TOT` is labelled "excluding TIPS" in the New York Fed catalogue, but it is not. It exceeds the sum of
bills, FRNs and the seven coupon buckets by $17.8bn to $41.1bn a week, and that gap equals the sum of the four
TIPS position buckets (`PDPOSTIPS-L2`, `-G2`, `-G6L11`, `-G11`) to the dollar in all 124 weeks from 3 July 2024 to
11 November 2026. Identity 2 is kept as registered and will always show the gap; Identity 3 (added 29 November,
after registration) adds the TIPS buckets and closes. No scored line uses either.

### Status at landing (29 November 2026)

The data in `raw/` were fetched with the default cap (as-of dates up to 11 November 2026), so every scored line is
PENDING. The scoring run on 3 December 2026 uses `fetch --no-cap` and then `build`.

### Scored (6 December 2026)

`fetch --no-cap` ran on 6 December (as-of dates to 25 November) and `build` scored the four lines once: T1, T2, C2 and C3
all NOT_FIRED, Brier score 0.1275. The supervisor and a blind agent recomputed them from `raw/`; see
`_research/2026-12-06-DF1-Dealer-Flows-Score.md`. A later fetch would add weeks after 25 November but cannot change the
score: the yardsticks end at 11 November and the baselines at 11 November.
