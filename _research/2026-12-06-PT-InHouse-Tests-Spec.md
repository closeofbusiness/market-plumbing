# PT in-house tests: landing spec, version 2, 6 December 2026

Status: version 2 (supervisor re-spec after two reviews), worktree mp-wt-pt, nothing committed. Every figure was recomputed by the author from stored copies of the sources; scratch prototypes in `<session-scratchpad>/pt_spec/` are not deliverables.

## 0. Findings that differ from the brief or the frame

1. The lens agent's yen parser dropped H.10 rows dated the 1st to 9th. Corrected: LF+AM on 1 Sep 2026 is -9.90bn (not -9.92), minimum week -16.24bn on 25 Jun 2024 (not -16.26 on 2 Jul). Guard G1.
2. Endpoints decide PT6a (reserves -62.5 on Wednesday levels, +36.1 on 4-week means) and PT6b (C$, not USD).
3. PT7a noise: sd 12.7bn, maximum 38.1bn (the brief said "up to ~27bn").
4. PT9: the base 16 of 73 holds a series break (15 of 73 with 2006Q2 on the old series); the five other June quarters do not flip.
5. PT1a's earlier failure rule was already met by 163.86. PT3's FY2026 "about 105%" mixes three sources. Fed DDP packages retire 31 Mar 2027: only release pages are fetched.
6. The stored MoF file ends with the quarterly release to 30 Sep 2026. The author read the monthly release of 30 Nov (29 Oct to 26 Nov: JPY 0); it is not in the file. Monthly releases give totals only, so R1 waits for the quarterly day split.
7. Where the data differ from a version 2 ruling: section 12.

## 1. What lands and where

| piece | path | action |
|---|---|---|
| Script | `bin/practitioner_theses.py` | NEW, standard library only; modes `fetch`, `build`, `selftest` |
| Data | `data/practitioner_theses/` | NEW: `README.md`, `results.csv`, `registration_score.csv`, `fetch_log.csv`, `frozen_rules.txt`, `raw/` |
| Register | `dossiers/practitioner-theses.md` | EDIT status and test cells of the eight rows, and the intro sentence |
| Calendar | `CALENDAR.tsv` | APPEND 5 rows (3.10) |
| State | `RESEARCH_STATE.md` lines 635-640 | EDIT the PRACTITIONER THEORIES (DR1) entry (L7) |
| Ignore | `.gitignore` | ONE line `data/vintages/practitioner_theses/` |

Nothing else is touched: not `CLAUDE.md`, `bin/check.sh` (no new guard), the D1 note.

Licence. Public domain: CFTC, Federal Reserve, New York Fed, Treasury, OMB. ECB: the project already stores ECB data; only the filtered EXLIQ series is stored, source cited. Bank of Canada: only the filtered weekly rows of five series from 2025-01-01, attributed to "Bank of Canada, Valet API, group B2_WEEKLY"; reuse terms stay one open question (Q1); its terms page is not fetched again. No MoF file is stored.

## 2. The script

`bin/practitioner_theses.py`, house pattern of `bin/df1_dealer_flows.py`: docstring listing modes and every ambiguity chosen, constants on top.

- `selftest`: offline, synthetic fixtures, reads nothing in `data/`. Runs each guard of section 6, then against its mutant; a guard that passes on its mutant fails. Last line, exactly: `selftest: 10 guards pass, 10 of 10 mutants caught`.
- `fetch [--only NAME]`: the only network mode; writes `raw/`, appends `fetch_log.csv` (`utc_time,url,status,bytes,sha256`).
- `build`: offline; reads `raw/`, `frozen_rules.txt`, `data/fx_rate_gap/intervention_days.csv`, `data/swap_tape/ledger_20{24,25,26}.csv`; writes `results.csv` and `registration_score.csv`; deterministic (sorted rows, `\n`, no timestamp or path); stops in section 7.

Constants: `UA = "Mozilla/5.0 (compatible; ThirdDerivativeResearch/1.0; non-commercial research)"` (once; check.sh M10), `REQUEST_SPACING_S = 2.05`, `CONTRACT_YEN = 12_500_000`, `FROZEN_SHA256 = "9fd90f190a9e92fbc89ca45d5f9aece3471e31b01e39d4ea3a756f518dbc3b2c"`. Descriptive windows (a later fetch cannot move a register figure): `END_JPY = END_BROAD = 2026-11-27`, `END_CFTC = 2026-12-01`, `END_H41 = 2026-12-02`, `END_BOC = 2026-11-25`, `END_ECB = 2026-12-03`; later rows stay in `raw/` and feed only the scoring rules.

Fetch rules: one request at a time, 2.05 s apart, canonical UA, no key or cookie. A status other than 200, or a body containing `blocked due to security` or `Access Denied`, writes `data/vintages/practitioner_theses/STOP` and ends the run; while STOP exists every fetch refuses; a person deletes it. 5xx: retry twice, then STOP; 403 and 429 are never retried and no other route is tried. The H.4.1 zip (9.1MB) is streamed with `iterparse`, never written.

Raw files (each fetched by the author on 6 Dec 2026, status 200). Every CSV starts `# source: <host and path>; retrieved <date>; <filter>`; readers skip `#` lines.

| file in `raw/` | source and filter |
|---|---|
| `h10_jpy_daily.csv` | `https://www.federalreserve.gov/releases/h10/hist/dat00_ja.htm`; `<th>D-MON-YY</th><td>value</td>` pairs, day of 1 or 2 digits, from 2022-09-01; ND kept |
| `h10_broad_daily.csv` | `https://www.federalreserve.gov/releases/h10/summary/jrxwtfb_nb.htm`; same parser, all rows (5,240 observations to 2026-11-27) |
| `cftc_tff_097741.csv` | `https://publicreporting.cftc.gov/resource/gpe5-46if.json`; date, code and long/short columns of `dealer_positions_*_all`, `asset_mgr_positions_*`, `lev_money_positions_*`; `$where=cftc_contract_market_code='097741' AND report_date_as_yyyy_mm_dd >= '2024-01-01'`; 153 rows to 2026-12-01 |
| `h41_weekly.csv` | `https://www.federalreserve.gov/releases/h41/data/FRB_H41_xml.zip`; series `RESH4R_N.WW`, `RESH4R_XAW_N.WW` (reserves, week average), `RESPPALG_N.WW`, `RESPPALGUOB_N.WW`, `RESPPALGUO_N.WW`, `RESPPALGASMO_N.WW` (securities, bills, Treasuries, MBS), `RESPPLLDT_N.WW` (TGA), `RESPPLLR_N.WW`, `RESTBC_N.WW`, `RESH4S_N.WW`, `RESH4A_N.WW` (reverse repos, currency, total supplying, absorbing); from 2025-09-03; tags `Series`, `Obs` |
| `nyfed_tsy_ops.csv` | `https://markets.newyorkfed.org/api/tsy/all/results/summary/search.json?startDate=YYYY-MM-01&endDate=YYYY-MM-LAST&securityType=treasury`, one request per month from 2025-11; columns `operationId,operationType,operationDate,settlementDate,operationDirection,totalParAmtAccepted`; 74 rows; backs S4 |
| `nyfed_rmp_schedule.csv` | typed rows (3.4) from the New York Fed page "Treasury Securities Operational Details"; the PT6a agent did not record its URL (Q3); the builder writes the URL it read in `# source:` |
| `boc_b2_weekly.csv` | `https://www.bankofcanada.ca/valet/observations/V36610,V36612,V36613,V44201362,V36636/json?start_date=2025-01-01`; C$ million |
| `ecb_ilm_daily.csv` | `https://data-api.ecb.europa.eu/service/data/ILM/D.U2.C.EXLIQ.U2.EUR?startPeriod=2026-01-01&format=csvdata`; `date,value_eur_million,status`; 337 rows (start date fixed by ruling B) |
| `omb_hist01z1_fy2027.xlsx`, `omb_hist08z1_fy2027.xlsx` | `https://www.whitehouse.gov/wp-content/uploads/2026/04/hist01z1_fy2027.xlsx`, `.../hist08z1_fy2027.xlsx`; as published |
| `mts_table9_2026-09-30.csv` | `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/mts/mts_table_9?filter=record_date:eq:2026-09-30&page[size]=200`; lines 12, 31, 33 |
| `tic_mfhhis01_YYYYMMDD.txt`, `tic_slt_table5_YYYYMMDD.txt` | `https://ticdata.treasury.gov/Publish/mfhhis01.txt`, `https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.txt`; as published; suffix = fetch date |

## 3. Per-thesis computation, expected figures, register text

Figures are rounded half away from zero only when written; `n_of` in `results.csv` is the denominator; "observed" means not ND. Every cell ends with the provenance clause "derived at source by N independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`" (counts in 3.9).

### 3.1 PT1a (MoF operations and the 160 to 162 band)

Inputs: `raw/h10_jpy_daily.csv`; the `kind=day` rows of `data/fx_rate_gap/intervention_days.csv` (13 rows, 22 Sep 2022 to 3 Aug 2026). Assumption, stated as one: an operation dated D is made in Tokyo hours, before the New York noon rate dated D, so the reference for an operation is the last observed H.10 rate dated before D.

Computation (to `END_JPY`): rounds = runs of operation days at most 10 weekdays apart; L = last observed rate before a round's first day; the longest 2026 run of observed days at or above 160.00 (ND bridged) and the operation days in it; observed days since 2024-01-01 inside 160.00 to 162.00 inclusive (728 observed).

Expected: the figures of the cell below, plus L 144.14 before 2022-09-22 and 149.82 before 2022-10-21 (6 rounds in all, 4 since 2024).

R1 (section 5) is PENDING at landing: no day row on or after 27 Nov and coverage ends 2026-09-30.

Status cell, PT1a (replace the whole cell):

> does not fit on the rounds so far; a further test is registered (R1). Round level: 2 of the 4 operation rounds since 1 Jan 2024 came after a last H.10 noon rate before the operation date inside 160.00 to 162.00 yen (161.73 before 11 Jul 2024; 160.23 before 30 Apr 2026); the other two came after 157.62 (29 Apr 2024) and 163.86 (30 Jul 2026, above the band, the case this row said would fail it). The yen stayed at or above 160.00 for 37 consecutive observed H.10 days (5 Jun to 29 Jul 2026) with no operation; 32 of 728 observed days since 2024 lay inside the band. That operations fall in Tokyo hours, before the New York noon rate of the same date, is an assumption. Rule R1 (`data/practitioner_theses/frozen_rules.txt`, 6 Dec 2026): the first round starting on or after 27 Nov 2026 fits only if the last H.10 rate before its first day is inside 160.00 to 162.00 inclusive; 21 consecutive observed H.10 days from 27 Nov inside the band with no operation end it as DOES NOT FIT (this clause can only produce DOES NOT FIT; the first event decides); R1 stays pending while a monthly release shows an amount without a day split; lapses 31 Dec 2027. Derived at source by 3 independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Operation days come from `data/fx_rate_gap/intervention_days.csv`. Source: Ministry of Finance intervention release; Fed H.10

### 3.2 PT1b and PT1d (CFTC yen positioning)

Inputs: `raw/cftc_tff_097741.csv`, `raw/h10_jpy_daily.csv` (dataset `gpe5-46if`, Traders in Financial Futures; contract 097741 is the CME yen future). Per Tuesday report date: net = long minus short for Dealer, Asset Managers (AM) and Leveraged Funds (LF); rate = H.10 on the report date if observed, else the last earlier observed; USD bn = contracts x 12,500,000 / rate / 1e9; LF+AM converted once from summed contracts. "About USD 15 billion" is read as LF+AM between -12.5 and -17.5 (accepted). All figures come from the corrected parse, computed by `build`.

Expected: the contracts and USD figures of the cells below; rates 155.92 (2025-12-02), 160.39, 160.03, 159.52 (the 27 Nov rate); Dealer +6.20 and -5.81 bn on 1 Sep and 1 Dec; USD changes (each end at its own rate): 1 Sep to 1 Dec LF +5.98, AM +6.07, dealer -12.01; 2 Dec 2025 to 1 Dec 2026 LF +2.93, AM -1.61; LF+AM inside -12.5 to -17.5 in 17 of 153 weeks.

Status cell, PT1b:

> fits June 2026, does not fit now. Leveraged Funds plus Asset Managers in CFTC contract 097741 (12,500,000 yen per contract), valued at the last H.10 noon rate on or before the report date: USD 13.91 billion net short on 16 Jun 2026 (178,423 contracts at 160.39), 9.90 billion on 1 Sep (126,709 at 160.03) and 2.16 billion net long on 1 Dec 2026 (27,535 at 159.52, the 27 Nov rate). Reading "about USD 15 billion" as 12.5 to 17.5 billion net short, 17 of the 153 weekly reports from 2 Jan 2024 to 1 Dec 2026 qualify. Derived at source by 4 independent computations for 1 Dec and 3 for 16 Jun (5 to 6 Dec 2026), 2 for 1 Sep; inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Source: CFTC public reporting, dataset gpe5-46if

Status cell, PT1d:

> does not fit since 1 Sep 2026 (both classes cut their shorts); over the 52 weeks to 1 Dec Leveraged Funds cut and Asset Managers added net short, so the reading depends on the start date. 1 Sep to 1 Dec 2026: Leveraged Funds -102,188 to -25,512 contracts (USD 7.98 to 2.00 billion net short), Asset Managers -24,521 to +53,047 (1.92 billion net short to 4.16 net long); the CFTC dealer class (not primary dealers) +79,321 to -74,205. 2 Dec 2025 to 1 Dec 2026: Leveraged Funds -61,475 to -25,512 (4.93 to 2.00 billion net short); Asset Managers +71,976 to +53,047, still net long but 18,929 contracts lower (5.77 to 4.16 billion). Valued at the H.10 noon rate on or before each report date. Derived at source by 3 independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Source: CFTC public reporting, dataset gpe5-46if

### 3.3 PT3 (mandatory spending plus net interest over receipts)

Inputs: `raw/omb_hist08z1_fy2027.xlsx` (Table 8.1, USD bn, column F "Mandatory and Net Interest, Total"; future years are labelled "2026 estimate"), `raw/omb_hist01z1_fy2027.xlsx` (Table 1.1, USD million, column B receipts), `raw/mts_table9_2026-09-30.csv`. Read the xlsx with `zipfile` and `xml.etree` (shared strings, sheet 1, year in column A). Ratio = F / (B / 1000) x 100 for the 64 years 1962 to 2025. FY2026 mixed row: (4,628.7 OMB estimate + 1,051.754 MTS net interest) / 5,403.327 MTS receipts = 105.13, labelled `mixed bases, never scored`.

Expected: the cell's figures (FY2024 is 4,925.1 over 4,919.884; FY2025 5,136.0 over 5,236.421); at or above 106.00: 3 of 64.

Status cell, PT3:

> fails on actuals so far: mandatory spending plus net interest over receipts was 100.11% in FY2024 (4,925.1 over 4,919.9, USD billion) and 98.08% in FY2025 (5,136.0 over 5,236.4), OMB Historical Tables 8.1 and 1.1. Of the 64 fiscal years 1962 to 2025 none lies between 106% and 108%; only FY2009 (108.32%), FY2020 (142.90%) and FY2021 (128.10%) reach 106%. FY2026 is not an actual: 105.13% mixes OMB's April 2026 estimate (4,628.7) with Treasury net interest (1,051.8) over Treasury receipts (5,403.3), so it stays open until both OMB tables show FY2026 as an actual (R4: fits only inside 106.00 to 108.00 after rounding to 2 decimals; lapses 31 Dec 2027). Derived at source by 3 independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Source: OMB Historical Tables 8.1 and 1.1; Treasury Monthly Treasury Statement

### 3.4 PT6a (reserve management purchases and reserves)

Inputs: `raw/h41_weekly.csv`, `raw/nyfed_tsy_ops.csv`, `raw/nyfed_rmp_schedule.csv`; Wednesday levels, USD million, shown in billions. Window A = 2025-12-10 (last Wednesday before the first purchase settled, 12 Dec) to 2026-12-02: 52 Wednesdays, 51 weekly steps; B = A to 2026-08-12 (35 steps); C = 2026-08-12 to 2026-12-02 (16); P = 2025-09-10 to 2025-12-10 (13).

Computation (to `END_H41`): reserves change on Wednesday levels, on week averages, and on the mean of the four and of the thirteen Wednesdays ending at each endpoint (endpoint included); sample sd and maximum of the last 52 weekly changes. Over A: securities held outright, TGA, reverse repos, currency; "other supplying" (total supplying minus securities) and "other absorbing" (total absorbing minus TGA, reverse repos, currency) are residuals (CLAUDE.md), always labelled so; the closing identity is IDENTITY grade and carries no evidence. RMP plan from the typed rows: total 215.0; through the period ending 13 Jul 2026, 205.0; reinvestment 184.1.

Expected (USD bn): reserves 2,973.8 to 2,911.2: -62.5 (Wednesday levels), -26.7 (week averages), +36.1 (4-week means), +24.6 (13-week means); sd of the last 52 weekly changes 80.4; reserves over B -26.1, C -36.4, P -177.1; securities +223.8 (bills +393.9, MBS -184.1), TGA +138.8, currency +93.2, reverse repos +2.6; other supplying -24.3, other absorbing +27.4.

Typed schedule (period; reinvestment; RMP): 2025-12-12 to 2026-01-14: 14.4, 40; 01-15 to 02-12: 15.4, 40; 02-13 to 03-12: 13.4, 40; 03-13 to 04-13: 13.8, 40; 04-14 to 05-13: 15.5, 25; 05-14 to 06-11: 16.3, 10; 06-12 to 07-13: 16.5, 10; 07-14 to 08-13: 17.6, 10; 08-14 to 09-14: 17.0, 0; 09-15 to 10-14: 15.6, 0; 10-15 to 11-13: 14.6, 0; 11-16 to 12-11: 14.0, 0.

Cross-check S4 (author's result): accepted par of purchases (direction P, by operation date) minus reinvestment plus RMP is within 0.08 in each of the 11 periods ended by 2026-11-13; the 12th was incomplete (10.54 of 14.0) and is not checked. Sales are never added to purchases.

Status cell, PT6a:

> open: levels do not settle it. H.4.1 reserve balances from 10 Dec 2025, the last Wednesday before the first purchase settled, to 2 Dec 2026 (52 Wednesdays, 51 weekly steps, USD billion): -62.5 on Wednesday levels (2,973.8 to 2,911.2), -26.7 on week averages, but +36.1 on means of four Wednesdays and +24.6 on means of thirteen; the last 52 weekly changes have a standard deviation of 80.4. No counterfactual is built, so the effect of the purchases is not estimated. The New York Fed planned USD 215 billion of reserve management purchases from 12 Dec 2025 to the 14 Jul to 13 Aug 2026 period (205 billion through 13 Jul), none since 14 Aug 2026; Fed securities held outright rose 223.8 over the window, offset by the Treasury General Account (+138.8) and currency (+93.2); residual other supplying -24.3, other absorbing +27.4. The D1 note's "about 160 of 250 billion" is not reconciled with 205 (open). Derived at source by 3 independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Source: Federal Reserve H.4.1; New York Fed operations

### 3.5 PT6b (Bank of Canada), stub

Input `raw/boc_b2_weekly.csv` (C$ million, shown in C$ bn). Expected (to `END_BOC`): total assets 245.9 (2025-03-05), 235.0 (2025-12-17), 235.9 (2026-11-25), low 213.0 (2026-04-22); bills as in the cell. The Bank's announcements were not read at source.

Status cell, PT6b:

> open. Bank of Canada Treasury bill holdings rose from 0.0 on 10 Dec 2025 (1.1 on 17 Dec, the first non-zero week) to 4.7 on 25 Nov 2026 (C$ billion, Wednesday levels, Valet group B2_WEEKLY); total assets changed -10.0 from 5 Mar 2025, +0.8 from 17 Dec 2025 or +22.9 from the 22 Apr 2026 low, depending on the start date. The Bank's stated purpose has not been read at source. Derived at source by 2 independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Source: Bank of Canada Valet, B2_WEEKLY

### 3.6 PT7a (euro-area excess liquidity)

Input `raw/ecb_ilm_daily.csv` (EXLIQ, EUR million, calendar days). Expected (to `END_ECB`): 2026-09-30 2,109,152 (-76.6bn to 1 Dec); non-zero daily changes n = 237; pairs of dates 120 calendar days apart inside 2026-01-01 to 2026-12-03: 217, later value lower in all 217; the 3 Dec value 2,030,588 is already below the baseline; status R on 44 of 337 (Q6).

Status cell, PT7a:

> open, measurement fixed. ECB Internal Liquidity Management, daily excess liquidity, key ILM.D.U2.C.EXLIQ.U2.EUR: EUR 2,032,537 million on 1 Dec 2026 (status A, read 6 Dec 2026). Rule R2 (`data/practitioner_theses/frozen_rules.txt`, 6 Dec 2026): the thesis fits if the value labelled 2027-03-31, as first read on or after 7 Apr 2027, is strictly below 2,032,537; equal or higher does not fit; if no value is labelled 2027-03-31 on 14 Apr 2027 the result is no reading. The test has little power: in 2026 every pair of days 120 days apart fell (217 of 217), so a "holds" result says little. Context: the series fell 76.6 billion from 30 Sep to 1 Dec; its 237 non-zero daily changes in 2026 have a standard deviation of 12.7 billion and a maximum of 38.1 billion. Derived at source by 3 independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Source: ECB data portal, Internal Liquidity Management

### 3.7 PT9 (dollar rise, foreign holdings, basis)

Inputs: `raw/h10_broad_daily.csv`; newest `raw/tic_mfhhis01_*.txt` and every `raw/tic_slt_table5_*.txt`; `data/swap_tape/ledger_20{24,25,26}.csv`.

Dollar leg (to `END_BROAD`): quarter end = last observed value dated within the quarter; trigger if the ratio to the previous quarter end is strictly above 1.05; 82 changes, 2006Q2 to 2026Q3. Holdings leg: Grand Total of Major Foreign Holders by month; in `mfhhis01` a block starts at a line whose first cell is empty followed by month names, the next line begins `Country` with the years, take its `Grand Total` line; in blocks 2006 to 2011 `Jun` appears twice, the first is the new series, the second the old (keep as `old_series_jun`); `slt_table5` months override. Change = last month of the quarter minus last month of the previous quarter; "fell" is strictly below zero. Basis leg (descriptive for 2024Q4; the rule is R3): per pair, rows `measure=xccy_basis`, `tenor_y=pool1to5` with `xccy_median_bp`; S and E = median of the first and of the last 5 values of the quarter; widened if E < S.

Expected: the cell's counts; falls in the 3 trigger quarters 2016Q4 -153.1, 2022Q3 -165.4, 2024Q4 -145.5 (USD bn); 19 of 82 quarters fell in all; 2026Q4 to 27 Nov 123.9881 against 120.9693; basis 2024Q4 widened in JPYUSD only.

Status cell, PT9:

> open; history does not support it: holdings fell in 3 of 9 trigger quarters (33%) against 16 of 73 other quarters (22%; 15 of 73 on the pre-2006Q2-break series); at nine quarters the difference cannot be told apart from chance; basis half untestable before Oct 2024. Fed H.10 nominal broad dollar index (JRXWTFB_N.B), last observed day of each quarter against the previous quarter's: of 82 quarters from 2006Q2 to 2026Q3, 9 rose by more than 5% (2008Q3, 2008Q4, 2011Q3, 2015Q1, 2016Q4, 2018Q2, 2020Q1, 2022Q3, 2024Q4). Treasury's Major Foreign Holders grand total fell in 3 of those 9 (33%) against 16 of the other 73 (22%); equal frequency would give 2.1 of 9. The other-quarter count is 15 of 73 with 2006Q2 on the old series; the five other June series-break quarters (2007 to 2011) do not flip it. Levels may include valuation. The swap-tape cross-currency basis exists only from 15 Oct 2024; in 2024Q4 holdings fell but the basis widened in 1 of 3 pairs. 2026Q4 stood at +2.50% on 27 Nov. Rule R3 (6 Dec 2026): the first trigger quarter after 2026Q3 is scored on the ratio of its two quarter ends read in one fetch on or after the fourth day after quarter end; it fits only if holdings fell (first TIC release holding the quarter's last month) and the basis widened in at least 2 of 3 pairs; lapses 31 Dec 2027. Derived at source by 3 independent computations (5 to 6 Dec 2026); inputs stored in `data/practitioner_theses/raw/`, recomputed by `bin/practitioner_theses.py build`. Source: Fed H.10; Treasury TIC; DTCC public price dissemination (statistics only)

### 3.8 Intro sentence and test cells

Replace "None has a registered test yet." with "Eight of them have in-house tests, landed on 6 Dec 2026 in [`data/practitioner_theses/`](../data/practitioner_theses/README.md); each status cell gives the figures and how often they were derived." Each test cell links `[practitioner_theses](../data/practitioner_theses/README.md)`, names its source, and (PT1a, PT3, PT7a, PT9) its rule R1, R4, R2, R3; PT1a adds `fx_rate_gap`, PT1b and PT1d `selloff_positioning`, PT6a the D1 note, PT9 the swap tape.

### 3.9 Derivation counts (as ruled)

PT1a 3; PT1b 4 for 1 Dec and 3 for 16 Jun (1 Sep: 2, version 1's count, not ruled); PT1d 3; PT3 3; PT6a 3; PT6b 2; PT7a 3; PT9 3.

### 3.10 Calendar rows (5 tab-separated fields: due_date, what_to_observe, resolves, source, status; the last line has no trailing newline: join with one newline, add none at the end)

```
2027-01-04<TAB>CHECK-BY (H.10 release day not verified): fetch the broad dollar index JRXWTFB_N.B on or after 4 Jan 2027; in that one fetch 2026Q4 is a trigger quarter only if the 31 Dec 2026 value is above 1.05 times the 30 Sep value of 120.9693 (rule R3; 127.017765 is indicative only); if not, the rule carries to 2027Q1<TAB>PT9: whether the first trigger quarter has occurred<TAB>dossiers/practitioner-theses.md; data/practitioner_theses/<TAB>OPEN
2027-02-09<TAB>CHECK-BY (MoF quarterly release for Oct to Dec 2026; the Jul to Sep release was dated 9 Nov 2026, 40 days after quarter end; date not verified; https://www.mof.go.jp/english/policy/international_policy/reference/feio/): once data/fx_rate_gap/intervention_days.csv has the day split, run bin/practitioner_theses.py build and read R1<TAB>PT1a: whether a round has started since 27 Nov 2026 and from which level<TAB>dossiers/practitioner-theses.md; data/practitioner_theses/; data/fx_rate_gap/<TAB>OPEN
2027-02-18<TAB>CHECK-BY (TIC release date not verified): Major Foreign Holders table with December 2026 holdings (https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.txt); only if 2026Q4 was a trigger quarter (rule R3)<TAB>PT9: holdings leg<TAB>dossiers/practitioner-theses.md; data/practitioner_theses/<TAB>OPEN
2027-04-14<TAB>LAST READ DATE for rule R2: if ILM.D.U2.C.EXLIQ.U2.EUR has no value labelled 2027-03-31 today, record NO READING in data/practitioner_theses/registration_score.csv; substitute no other date<TAB>PT7a: euro-area excess liquidity on 31 Mar 2027 against 2,032,537<TAB>dossiers/practitioner-theses.md; data/practitioner_theses/<TAB>OPEN
2027-12-31<TAB>LAPSE CHECK: no round since 27 Nov 2026 (PT1a, R1), no trigger quarter (PT9, R3), no OMB tables with FY2026 as an actual (PT3, R4); record LAPSED in data/practitioner_theses/registration_score.csv<TAB>PT1a; PT3; PT9: lapse<TAB>dossiers/practitioner-theses.md; data/practitioner_theses/<TAB>OPEN
```

`<TAB>` is one tab. The existing 2027-04-07 (R2) row is not touched; the 2027-01-31 (PT3) row is amended per ruling C.

## 4. Output files

**`results.csv`**: `id,thesis,measure,grade,unit,date_a,value_a,date_b,value_b,value,n,n_of,note`; `value` is the 10th field, `note` last, no comma earlier; one row per figure the cells quote plus the context figures; `grade` MEASURED (IDENTITY for the H.4.1 closing gap); sorted by `id`.

**`registration_score.csv`**: `id,thesis,status,observed,rule_sha256_prefix,detail`; rows R1 (PT1a), R2 (PT7a), R3 (PT9), R4 (PT3); status PENDING, FITS, DOES NOT FIT, NO READING, LAPSED, or STOPPED (an S2 canary failed); the prefix is the first 12 characters of `FROZEN_SHA256`. All four are PENDING at landing; R2 stays PENDING before 2027-04-07. R4 reads any later `raw/omb_hist01z1_fy*.xlsx` and `omb_hist08z1_fy*.xlsx` pair and scores the first pair meeting the rule.

**`README.md`**: what the folder is; sources and licence (ECB and Bank of Canada cited, "reuse terms not confirmed" for Bank of Canada, no MoF file); how to run; files and columns; the frozen rules ("written 6 December 2026 before any outcome; the build stops if the text no longer matches the pinned hash", the hash); reading notes (ND days, time-zone assumption, parser trap, DDP retirement, END windows, residual rule, MFH valuation, 2006Q2 break, 52 Wednesdays and 51 steps); status at landing copied from `results.csv`; what it cannot say (no effect of any purchase is estimated; a fit is not proof). No personal name, employer, e-mail or local path.

## 5. The frozen rules

Written 6 Dec 2026 before any outcome; the scorer is `build`; pinned by `FROZEN_SHA256`. `frozen_rules.txt` is plain ASCII, LF, four lines, one final newline (5381 bytes). Copy the block between the markers exactly (the fence lines are not part of the file); `sha256sum data/practitioner_theses/frozen_rules.txt` must print the pinned value before anything else.

<!-- FROZEN-RULES-BEGIN -->
```text
R1 PT1a, next operation round. Written 2026-12-06, before the outcome. Series: Federal Reserve H.10 noon buying rate, yen per US dollar (RXI_N.B.JA), read from the historical table https://www.federalreserve.gov/releases/h10/hist/dat00_ja.htm; ND is not an observation. Operation days: the kind day rows of data/fx_rate_gap/intervention_days.csv. Assumption, not a finding: an operation dated D is made in Tokyo hours, before the New York noon rate dated D, so the reference rate for an operation is the last observed H.10 rate dated before D. A round is a maximal run of operation days, each at most 10 weekdays after the one before. The scored round is the first round whose first operation day is dated 2026-11-27 or later. L is the last observed H.10 rate dated strictly before that first operation day. FITS if 160.00 <= L <= 162.00. DOES NOT FIT if L is above 162.00 or below 160.00. Later rounds are not scored. Independently, DOES NOT FIT from the first date on which 21 consecutive observed H.10 days, all dated 2026-11-27 or later, lie inside 160.00 to 162.00 inclusive with no operation day among them; this clause can only produce DOES NOT FIT, never FITS. The first event to occur decides. A block row is a monthly total without a day split. While any block row with an amount above 0 ends on or after 2026-11-27 and has no day row inside its dates, the result is PENDING and neither event is scored, until the quarterly file gives the day split. The file covers dates only up to the latest of the end date of any block row and the quarter end given in any release_note as latest quarter in the file ends; neither event is scored for a date beyond that coverage. If neither event has occurred by 2027-12-31 the result is LAPSED and carries no verdict.
R2 PT7a, euro-area excess liquidity. Written 2026-12-06, before the outcome. Series: ECB Internal Liquidity Management, key ILM.D.U2.C.EXLIQ.U2.EUR, euro million, read from https://data-api.ecb.europa.eu/service/data/ILM/D.U2.C.EXLIQ.U2.EUR. Baseline B = 2032537, the value labelled 2026-12-01 (observation status A) as read on 2026-12-06; it is never re-read. Observation X is the value labelled 2027-03-31 as first read on or after 2027-04-07; the observation status and the read time are recorded. FITS if X < B strictly. DOES NOT FIT if X >= B. If no value is labelled 2027-03-31 on 2027-04-14, the last read date, the result is NO READING, and no other date is substituted. A later revision of X is recorded and does not change the verdict.
R3 PT9, next dollar-rise quarter. Written 2026-12-06, before the outcome. Dollar: Federal Reserve H.10 nominal broad dollar index (JRXWTFB_N.B), daily, read from https://www.federalreserve.gov/releases/h10/summary/jrxwtfb_nb.htm; ND is not an observation. A quarter-end value is the last observed value dated within the quarter. Both quarter-end values of a ratio are read from one fetch, the first fetch made on or after the fourth calendar day after the later quarter end (2027-01-04 for 2026Q4). The ratio of the two values from that one fetch is authoritative; any level quoted elsewhere, such as 127.017765 (1.05 times 120.9693, the 2026-09-30 value as read on 2026-12-06), is indicative only. The trigger quarter is the first calendar quarter after 2026Q3 whose ratio is strictly above 1.05. Only the trigger quarter is scored. Holdings leg: the first fetch of the Treasury table of major foreign holders (https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.txt) that contains the last month of the trigger quarter is the score; Grand Total for that month minus Grand Total for the last month of the previous quarter, both from that fetch; FELL if the difference is below zero, NOT FELL if it is zero or above; later revisions are reported and do not change the verdict. Basis leg: in data/swap_tape/ledger_YYYY.csv, for each pair EURUSD, JPYUSD and GBPUSD, take the rows with measure xccy_basis and tenor_y pool1to5 whose xccy_median_bp is published, dated within the trigger quarter. S is the median of the first 5 such values and E the median of the last 5. The pair WIDENED if E < S strictly (more negative), NOT WIDENED if E >= S, and has NO READING if the quarter has fewer than 10 such dates. The basis leg is WIDENED if at least 2 of the 3 pairs WIDENED, NOT WIDENED if at least 2 pairs are NOT WIDENED, otherwise NO READING. Verdict: FITS if holdings FELL and the basis leg WIDENED. DOES NOT FIT if holdings NOT FELL or the basis leg NOT WIDENED. Otherwise NO READING. If no calendar quarter ending by 2027-12-31 is a trigger quarter the result is LAPSED and carries no verdict.
R4 PT3, fiscal 2026 actual. Written 2026-12-06, before the outcome. Source: the first publication of OMB Historical Tables 8.1 and 1.1 (xlsx, whitehouse.gov) in which Table 8.1 labels fiscal 2026 without the word estimate and Table 1.1 has a fiscal 2026 row. Ratio = column F of Table 8.1 (Mandatory and Net Interest, Total, USD billion) divided by total receipts of Table 1.1 (USD million) divided by 1000, times 100, both from that one publication, rounded to 2 decimals before the comparison. FITS if 106.00 <= ratio <= 108.00. DOES NOT FIT otherwise. A ratio that mixes sources, such as the 105.13 percent computed on 2026-12-06, is never scored. If no such publication exists by 2027-12-31 the result is LAPSED and carries no verdict.
```
<!-- FROZEN-RULES-END -->

Pinned hash: `9fd90f190a9e92fbc89ca45d5f9aece3471e31b01e39d4ea3a756f518dbc3b2c`.

Left to code (also in the script docstring): R1 treats an H.10 observation as dated on its own date; ND days neither count toward nor break the 21-day run; coverage is read from `block` end dates and from the text `latest quarter in the file ends YYYY-MM-DD` in `release_note`; a block has a day "inside its dates" when a `day` row's `start` lies within the block's `start` and `end`. R2 compares integers. R3 uses the earliest `tic_slt_table5_*.txt` whose columns include the quarter's last month (else PENDING), reads the ledgers by `date_utc`, and takes both quarter ends from one `h10_broad_daily.csv` fetched on or after the fourth day after quarter end. R4 rounds half away from zero.

## 6. Selftest guards (10), each with the mutant it catches

Synthetic input built inside the script; one line per guard (`G07 ok, mutant caught`), then the last line of section 2. Ids as in version 1.

| id | guard on the real code | mutant that must fail it |
|---|---|---|
| G1 | H.10 parser on a three-row fixture `2-JAN-24` 141.00, `10-JAN-24`, `26-NOV-26` ND: 3 rows, 2 observed | two-digit-day pattern |
| G2 | 27,535 contracts at 159.52 give 2.1576; -74,205 give -5.8147 | contract size 1,250,000 |
| G3 | rate for a report date = same-day observed rate, else the last earlier (08-31 159.74, 09-01 160.03: report 09-01 gives 160.03; report 12-01, last observed 11-27, gives that day) | strictly-earlier lookup |
| G7 | reference = last observed rate strictly before the operation day, skipping ND (Monday operation, Friday 157.62, Monday 156.71 gives 157.62; Friday ND gives Thursday's) | same-day rate; ND passed through |
| G8 | band inclusive: 160.00 and 162.00 inside, 159.99 and 162.01 outside | strict inequalities |
| G18 | R2: X = B gives DOES NOT FIT, X = B - 1 gives FITS | `<=` |
| G19 | R2 with no value labelled 2027-03-31 gives NO READING, never 2027-03-30 | fallback to an earlier date |
| G20 | R3: ratio exactly 1.05 is no trigger, 1.0500001 is; quarter end is the last observed day (ND skipped); the previous quarter end comes from the same file, not a stored 120.9693 | `>=`; ND day used; stored constant |
| G23 | R1 on a fixture file: (a) no day row on or after 2026-11-27 gives PENDING; (b) day 2026-12-14, coverage to 2026-12-31, prior rate 161.00 gives FITS, 162.01 and 159.99 DOES NOT FIT; (c) a day row dated 2026-10-05 (inside 2026-08-03 to 2026-11-26) does not score; (d) a block row 2026-12-15 to 2027-01-12, amount 1,000, no day row inside, gives PENDING, amount 0 does not; (e) 21 observed in-band days from 2026-11-27 give DOES NOT FIT with coverage to the 21st day, PENDING one day short; a block is never an operation day | blocks ignored or counted as days; boundary moved to 2026-08-03; coverage ignored |
| G24 | the rules text, embedded in the script as a fixture and written to a temp folder (never `data/`), hashes to `FROZEN_SHA256`; with one character changed `build` on that folder exits 1, prints a line naming the hash stop (`S1 hash`) and leaves no output file; the unchanged copy passes S1 | hash check removed, or failure reported under another stop's name |

## 7. Build stops (five)

Score rows depend only on S1, S2 and their own inputs; a fault in a descriptive window never deletes `registration_score.csv`.

- **S1 hash** (all): `frozen_rules.txt` does not hash to `FROZEN_SHA256`. Deletes both outputs, exit 1.
- **S2 canaries** (scoring, per rule): `h10_jpy_daily.csv` (R1) has unique ascending dates and 2024-04-26 157.62, 2024-07-02 161.53, 2024-07-10 161.73, 2026-04-29 160.23, 2026-07-29 163.86, 2026-09-01 160.03 (07-02 and 09-01 test single-digit days); `h10_broad_daily.csv` (R3) has unique ascending dates and 2026-09-30 = 120.9693; `ecb_ilm_daily.csv` (R2) has 2026-12-01 = 2032537, status A. A failure sets only that rule's row to STOPPED; exit 1 at the end.
- **S3 CFTC continuity** (descriptive): code 097741 on every row, no duplicate date, dates 7 days apart, no negative position, first date 2024-01-02, at least 153 rows. Deletes `results.csv`, still writes `registration_score.csv`, exit 1.
- **S4 H.4.1 and New York Fed** (descriptive): Wednesdays 7 days apart from 2025-09-03; reserves equal total supplying minus total absorbing within 0.001 each week; per schedule period ended by the fetch date in the `# source:` line, accepted par within 0.5bn of the typed plan. Same effect as S3.
- **S5 forbidden content** (all): any `.zip` or `.xml`; a file over 300KB; a file name containing `mof` or `foreign_exchange_intervention`; an xlsx whose `docProps/core.xml` or `app.xml` has a non-empty `creator`, `lastModifiedBy`, `Company` or `Manager` other than `Apache POI`; any text containing the at-sign, `/Users/` or `/private/`. The script builds those literals with `chr()` so that neither its own scan nor the section 9 `grep` hits it. If an xlsx holds a name: strip `docProps` from the stored copy and say so in the README, or store only the needed cells as CSV. Deletes both outputs, exit 1.

## 8. Landing order for the builder

1. **L1** `git pull --ff-only`; `bash bin/check.sh --handover`; `bash bin/check.sh --goal`. Author's baseline: `bash bin/check.sh --all 2>&1 | grep -c '✗'` printed 0; `python3 bin/check_page.py docs/index.html` printed `✓ page clean against all 301 ban patterns.`
2. **L2** Write `frozen_rules.txt` from section 5; `sha256sum` must equal the pinned value.
3. **L3** Read the MoF monthly releases after 28 Sep 2026 (`https://www.mof.go.jp/english/policy/international_policy/reference/feio/monthly/`), one request each; stop on a refusal; report the totals, and tell the supervisor before landing if any operation is dated 1 Oct 2026 or later. Store no MoF file; do not edit `data/fx_rate_gap/`.
4. **L4** Write the script; `selftest` prints the last line of section 2.
5. **L5** `fetch`; on STOP, report and end. Type `raw/nyfed_rmp_schedule.csv` from 3.4 and record the page URL read.
6. **L6** `build` twice, both CSVs byte-identical; write the README with the status table copied from `results.csv`.
7. **L7** Edit the register, append the calendar rows, add the `.gitignore` line, edit `RESEARCH_STATE.md` 635-640 ("none yet scored" becomes "eight in-house tests landed 6 Dec 2026 in data/practitioner_theses/; forward rules R1 to R4 frozen the same day"; "the inputs are not stored in the repo" becomes "figures derived 2 to 4 times; inputs stored"). Under a synced share edit in place with python.
8. **L8** Sections 9 and 10; `bin/check.sh --handover write claude PT-inhouse done '<next: R3 2027-01-04, R1 2027-02-09, R2 2027-04-07>'`; commit by explicit paths; re-check `git log` before pushing (shared checkout); never touch the D1 note.

## 9. Success criteria (worktree root; each comment is the expected output)

```bash
python3 bin/practitioner_theses.py selftest | tail -1
# selftest: 10 guards pass, 10 of 10 mutants caught
python3 bin/practitioner_theses.py build && sha256sum data/practitioner_theses/*.csv > /tmp/a.sum && python3 bin/practitioner_theses.py build && sha256sum data/practitioner_theses/*.csv | diff - /tmp/a.sum && echo identical
# identical
sha256sum data/practitioner_theses/frozen_rules.txt
# 9fd90f190a9e92fbc89ca45d5f9aece3471e31b01e39d4ea3a756f518dbc3b2c  data/practitioner_theses/frozen_rules.txt
v() { awk -F, -v k="$1" '$1==k{print $10}' data/practitioner_theses/results.csv; }
check() { got=$(v "$1"); [ "$got" = "$2" ] && echo "ok $1" || echo "FAIL $1 got [$got] want [$2]"; }
check PT1a.rounds_since_2024.n 4
check PT1a.rounds_since_2024.inside_band 2
check PT1a.round.2026-07-30.prev_h10 163.86
check PT1a.run_ge160.longest_2026.n_days 37
check PT1b.lf_am_usd_bn.2026-06-16 -13.91
check PT1b.lf_am_usd_bn.2026-09-01 -9.90
check PT1b.lf_am_usd_bn.2026-12-01 2.16
check PT1b.weeks_in_band_12.5_17.5.n 17
check PT1d.lf_usd_chg.2025-12-02_2026-12-01 2.93
check PT1d.am_usd_chg.2025-12-02_2026-12-01 -1.61
check PT1d.lf_usd_chg.2026-09-01_2026-12-01 5.98
check PT3.ratio_pct.FY2024 100.11
check PT3.ratio_pct.FY2025 98.08
check PT3.fy_in_106_108.n 0
check PT6a.reserves_chg.wed.2025-12-10_2026-12-02 -62.5
check PT6a.reserves_chg.mean4.2025-12-10_2026-12-02 36.1
check PT6a.tga_chg.2025-12-10_2026-12-02 138.8
check PT6a.rmp_planned_total 215.0
check PT6b.total_assets_cad_bn.2026-11-25 235.9
check PT7a.exliq_eur_m.2026-12-01 2032537
check PT7a.pairs_120d.n_fell 217
check PT9.trigger_end.n 9
check PT9.tic_fell_in_trigger.n 3
check PT9.tic_fell_in_nontrigger.n 16
echo "score $(awk -F, '$1 ~ /^R[1-4]$/{print $3}' data/practitioner_theses/registration_score.csv | tr '\n' ' ')"
# score PENDING PENDING PENDING PENDING
```

Piping the 24 `check` lines to `tee /tmp/pt_checks.txt`: `grep -c '^ok'` prints **24**, `grep -c '^FAIL'` prints **0**; the `score` line is the 25th check. Further:

- `ls data/practitioner_theses/raw | grep -ciE 'mof|foreign_exchange|\.zip$|\.xml$'` prints 0.
- `grep -rIlE '@|/Users/|/private/' data/practitioner_theses bin/practitioner_theses.py | wc -l` prints 0; the `docProps` loop `for f in data/practitioner_theses/raw/*.xlsx; do unzip -p "$f" docProps/core.xml docProps/app.xml | grep -oE '<(dc:creator|cp:lastModifiedBy|Company|Manager)>[^<]+'; done` prints nothing or only `<dc:creator>Apache POI`.
- `awk -F'|' '/^\| PT/{print NF}' dossiers/practitioner-theses.md | sort | uniq -c` prints `18 7`; `grep -c 'None has a registered test yet' dossiers/practitioner-theses.md` prints 0.
- `awk -F'\t' 'NF>0 && NF!=5' CALENDAR.tsv | wc -l` prints 0; `awk -F'\t' 'NF>0' CALENDAR.tsv | wc -l` is 5 more than before editing (130 on 6 Dec); `tail -c1 CALENDAR.tsv | xxd -p` is not `0a`.
- The fenced block of this spec, extracted between the markers and hashed, prints the pinned value.
- Mutation proof: delete the 2026-09-01 line of `raw/h10_jpy_daily.csv`, run `build`: exit 1, S2 printed, R1 STOPPED, R2 to R4 and `registration_score.csv` present; restore. Delete one Tuesday from `raw/cftc_tff_097741.csv`: exit 1 on S3, `results.csv` gone, `registration_score.csv` present; restore.

## 10. Gates

`bash bin/check.sh --all 2>&1 | grep -c '✗'` prints **0**. `python3 bin/check_page.py docs/index.html` prints a line containing `page clean`. Read the ✓ lines, not the exit code (CLAUDE.md): at least 35, M10 (user-agent) stays ✓. `python3 bin/check_scratchpad_refs.py` must not list the new files; the register edits must not reintroduce a banned phrase.

## 11. Open questions (nothing here is guessed)

- **Q1 (Bank of Canada reuse terms).** OPEN. The terms page returned 403 on 6 Dec 2026 and is not fetched again. Five filtered weekly series from 2025-01-01 are stored, attributed; the README says reuse terms are not confirmed.
- **Q3 (New York Fed schedule URL).** OPEN: the PT6a agent's URL is not recorded; the builder records the live URL.
- **Q4 (MFH valuation).** OPEN: whether Major Foreign Holders levels are at market or face value was not read at the issuing page.
- **Q5 (D1 note, out of scope).** OPEN, not edited: `findings/2026-08-22-D1-Bill-Supply-vs-Shadow-Money.md` line 155 says "~$160bn of ~$250bn of bill buying through early July was RMP"; the schedule gives 205bn through 13 Jul.
- **Q6 (ECB status R).** OPEN: 44 of 337 observations carry status R, meaning not read at source. The baseline is status A; R2 records X's status and does not use it.

Settled by the supervisor: PT6a status, lapse 31 Dec 2027, R1 boundary 27 Nov, the readings 12.5 to 17.5bn and 21 days, no check.sh guard, R3 scoring on the first fetch with later revisions reported, the one-fetch ratio.

## 12. Changes from version 1

Ruling to section: correctness 1 (R1, block rows, G23, new pin) 5, 6, 3.1, 3.10, 0.6; 2 (time-zone wording, assumption) 3.1, 5; 3 (21-day clause) 3.1, 5; 4 (separate stops) 7, 9; 5 (PT1d window, corrected parse) 3.2; 6 (PT6a open, 52 Wednesdays, 51 steps) 3.4; 7 (PT6b stub, one check) 3.5, 9; 8 (PT9 status, break line) 3.7, 0.4; 9 (R3 one-fetch ratio) 5, 3.7, 3.10; 10 (R4 OMB, 2 decimals) 5, 3.3, 4; 11 (R2 row 04-14, power sentence) 3.10, 3.6; 12 (G24, G23) 6; 13 (`chr()`, docProps scan) 7 S5, 9; licence (ECB, Bank of Canada filtered) 1, 2, 11; cost (10 guards, 5 stops, 25 checks, no `show`, two outputs, short provenance, calendar, 6 questions) 3.9, 3.10, 4, 6, 7, 9, 11.

Where the data differ from a ruling:

- **ECB window (Q2).** Supervisor ruling B (final): EXLIQ is stored daily from 2026-01-01; Q2 is closed.
- **PT6b.** The ruling has bills "from 0 (17 Dec 2025)"; the data show 0.0 on 10 Dec and 1.1 on 17 Dec; the cell says so.
- **PT9.** Supervisor ruling A (final): the cell no longer says "no more often"; it states 3 of 9 (33%) against 16 of 73 (22%; 15 of 73 on the pre-2006Q2-break series) and that nine quarters cannot be told apart from chance.
- **PT1d.** Asset Managers were net long at both ends of the 52 weeks (71,976 to 53,047); "added net short" holds only for the change (-18,929 contracts); the cell says so.
- **R1 coverage.** The stored MoF file states coverage only to 2026-09-30, so R1 needs a coverage clause (added) or 21 in-band days on a stale file would score as "no operation".
- **PT6a window.** Version 1 wrote 52 weekly steps; it is 51 (52 Wednesdays); the sd stays over the last 52 weekly changes.
- **PT7a identity.** With only EXLIQ stored, the cell no longer claims the identity with its components.
- **Calendar.** The 2027-02-18 TIC row is kept (rulings silent); ruling C (final): the existing 2027-01-31 row is amended so that its scoring source is OMB Historical Tables 8.1 and 1.1 (R4), CBO kept as context; date unchanged, status OPEN. Ruling D: the 2027-02-18 TIC row stays.
- **Builder note (S3).** The CFTC file holds report dates 2025-11-04, 2025-11-10 (a Monday) and 2025-11-18, so "dates 7 days apart" fails on real data; the code allows 6 to 8 days. Row count (153) and the first date are unchanged.
- **Builder note (PT3 mixed row).** "4,628.7 OMB estimate" is Table 8.1 column G (Mandatory total), not column F (Mandatory and Net Interest, 5,645.3); adding MTS net interest to F would double-count. The code uses G; the 105.13 figure is unchanged.
- **Builder note (PT9 break).** 15 of 73 holds only with 2006Q2 on the old June and 2006Q3 left on the new; with 2006Q3 on the old June as well it returns to 16. The June quarters 2007 to 2011 (with their September quarters) do not flip.
- **Builder note (RESEARCH_STATE).** Only the two replacements of 8.L7 were made; the sentences "In-house tests queued for ..." and "PT1a and part of PT1d rest on one checking agent's reading" in the same entry are now stale and were left for the supervisor.
