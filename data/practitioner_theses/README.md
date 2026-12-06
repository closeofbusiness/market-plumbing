# Practitioner theses: in-house tests

Eight rows of the [practitioner-theses register](../../dossiers/practitioner-theses.md) (PT1a, PT1b, PT1d, PT3, PT6a, PT6b, PT7a, PT9) are tested here from stored copies of public inputs, so that every figure in the register can be recomputed. Four of them also carry a forward rule (R1 to R4) that was written on 6 December 2026, before any outcome, and is scored by the same script. Landed 6 Dec 2026.

## Run it

```
python3 bin/practitioner_theses.py selftest   # offline; ten guards, each run again against a mutant of the script
python3 bin/practitioner_theses.py fetch      # the only network mode; free public sources; one request at a time
python3 bin/practitioner_theses.py build      # offline; writes results.csv and registration_score.csv
```

`fetch` writes `raw/` and appends `fetch_log.csv` (`utc_time,url,status,bytes,sha256`). A refusal (any status other than 200, or a block page) writes `data/vintages/practitioner_theses/STOP` and ends the run; while that file exists every fetch refuses and a person deletes it. 403 and 429 are never retried and no other route is tried. `build` is deterministic: sorted rows, LF line ends, no timestamp, no path.

## Sources and licence

| source | what is stored | terms |
|---|---|---|
| Federal Reserve H.10 (yen and nominal broad dollar index), H.4.1 | filtered daily and weekly rows | US government work, public domain |
| CFTC Traders in Financial Futures, contract 097741 | long and short columns of three trader classes | public domain |
| New York Fed Treasury operations | accepted par by operation; the typed purchase schedule | public domain |
| Treasury Monthly Treasury Statement table 9; TIC Major Foreign Holders | three lines; the two tables as published | public domain |
| OMB Historical Tables 8.1 and 1.1 (FY2027 budget) | the two workbooks as published | public domain |
| ECB Internal Liquidity Management, key ILM.D.U2.C.EXLIQ.U2.EUR | the one series, daily from 2026-01-01 | source cited: European Central Bank data portal |
| Bank of Canada, Valet API, group B2_WEEKLY | five weekly series from 2025-01-01, C$ million | source cited; reuse terms not confirmed (the Bank's terms page returned 403 on 6 Dec 2026 and was not fetched again) |
| Japan Ministry of Finance intervention release | nothing is stored here | operation days come from `data/fx_rate_gap/intervention_days.csv`, which the build reads |

DTCC public price dissemination enters only through the existing swap tape (`data/swap_tape/`), statistics only.

## Files

- `results.csv`: `id,thesis,measure,grade,unit,date_a,value_a,date_b,value_b,value,n,n_of,note`. One row per figure the register cells quote, plus context. `value` is the tenth field, `note` the last; no comma stands before the value. `n_of` is the denominator. Grade is MEASURED, or IDENTITY for the H.4.1 closing gap. Sorted by `id`.
- `registration_score.csv`: `id,thesis,status,observed,rule_sha256_prefix,detail`. Rows R1 (PT1a), R2 (PT7a), R3 (PT9), R4 (PT3). Status is PENDING, FITS, DOES NOT FIT, NO READING, LAPSED, or STOPPED (a canary of the input failed). The prefix is the first 12 characters of the pinned hash of the rules.
- `frozen_rules.txt`: the four rules, ASCII, four lines. Written 6 December 2026 before any outcome; the build stops if the text no longer matches the pinned hash (`9fd90f190a9e92fbc89ca45d5f9aece3471e31b01e39d4ea3a756f518dbc3b2c`, set in the script as `FROZEN_SHA256`).
- `fetch_log.csv`: every request.
- `raw/`: the filtered inputs. Every CSV starts with `# source: <host and path>; retrieved <date>; <filter>`; readers skip `#` lines.

## Build stops

S1 hash (rules text changed: both outputs deleted, exit 1). S2 canaries (a known input value is missing or the dates are not ascending: that rule's row becomes STOPPED). S3 CFTC continuity and S4 H.4.1 and New York Fed checks (descriptive part: `results.csv` is deleted, the scoring file is still written). S5 forbidden content (a zip, an xml, a file over 300KB, a Ministry of Finance file, a name inside a workbook, an at-sign or a local path in any file: both outputs deleted). A fault in a descriptive window never deletes `registration_score.csv`.

## Reading notes

- ND days in the H.10 tables are not observations; they neither count toward nor break a run. A rate "on a date" is the last observed rate on or before it; the reference rate for an operation is the last observed rate strictly before its date.
- Time zone: an operation dated D is assumed to be made in Tokyo hours, before the New York noon rate dated D. That is an assumption, not a finding.
- Parser trap: the H.10 date cells use one or two digits for the day (`2-JAN-24`, `10-JAN-24`); a pattern that wants two digits silently drops the first nine days of every month. Guard G01 tests it.
- Descriptive windows are fixed in the script (`END_JPY`, `END_BROAD` 2026-11-27, `END_CFTC` 2026-12-01, `END_H41` 2026-12-02, `END_BOC` 2026-11-25, `END_ECB` 2026-12-03). Later rows stay in `raw/` and feed only the scoring rules.
- CFTC report dates are Tuesdays except 2025-11-10 (a Monday, between 2025-11-04 and 2025-11-18; the cause was not investigated); the continuity stop allows gaps of 6 to 8 days.
- Residuals: "other supplying" is total supplying minus securities held outright; "other absorbing" is total absorbing minus the Treasury General Account, reverse repos and currency. They are residuals and always labelled so. The closing identity (reserves equal supplying minus absorbing) is IDENTITY grade and carries no evidence.
- PT6a window: 52 Wednesdays from 2025-12-10 to 2026-12-02, which is 51 weekly steps; the standard deviation is taken over the last 52 weekly changes.
- Major Foreign Holders: whether the levels are at market or face value was not read at the issuing page, so changes may include valuation. In the 2006 to 2011 blocks of the history file June appears twice; the first is the new series. With 2006Q2 on the old series the count of other quarters with falling holdings is 15 of 73 instead of 16, but 2006Q3 then flips the other way; June 2007 to 2011 do not flip anything. Months of the current table override the history file.
- The Federal Reserve data download packages retire on 31 March 2027; only the release pages and the weekly zip are fetched.
- The Ministry of Finance file ends with the quarterly release to 30 September 2026. Rule R1 stays PENDING until the quarterly release with the day split for Oct to Dec 2026 is added to `data/fx_rate_gap/`.

## Status at landing (6 Dec 2026)

| row | figure | value |
|---|---|---|
| PT1a | operation rounds since 1 Jan 2024; preceded by a rate inside 160 to 162 | 4; 2 |
| PT1a | longest 2026 run at or above 160.00 (observed days; operations inside) | 37; 0 |
| PT1b | LF+AM net, USD bn: 16 Jun, 1 Sep, 1 Dec 2026 | -13.91; -9.90; +2.16 |
| PT1b | weeks with LF+AM net short between 12.5 and 17.5 USD bn | 17 of 153 |
| PT1d | LF change 2 Dec 2025 to 1 Dec 2026; AM change, USD bn | +2.93; -1.61 |
| PT3 | mandatory plus net interest over receipts, FY2024; FY2025 | 100.11%; 98.08% |
| PT3 | fiscal years 1962 to 2025 at or above 106%; between 106% and 108% | 3 of 64; 0 |
| PT6a | reserves change 10 Dec 2025 to 2 Dec 2026: Wednesday levels; 4-week means; USD bn | -62.5; +36.1 |
| PT6b | Bank of Canada Treasury bills 10 Dec 2025; 25 Nov 2026, C$ bn | 0.0; 4.7 |
| PT7a | excess liquidity 1 Dec 2026, EUR million; pairs 120 days apart that fell | 2,032,537; 217 of 217 |
| PT9 | trigger quarters; holdings fell in trigger; in other quarters | 9; 3 of 9; 16 of 73 |

Registration (`registration_score.csv`): R1, R2, R3 and R4 are all PENDING. R2 stays PENDING before 7 April 2027.

## What it cannot say

No effect of any purchase is estimated: PT6a and PT6b report levels and changes, with no counterfactual. A rule that fits is not proof of the thesis. PT7a has little power: every pair of days 120 days apart fell in 2026. The yen tests rest on the assumption above about time zones. Numbers in the register cells were derived at source by two to four independent computations (5 to 6 Dec 2026); this folder is the stored, rerunnable version.
