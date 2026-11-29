# What did the primary dealers do in the November 2026 sell-off? Pre-registration (DF1)

Version 2, written 29 November 2026. No New York Fed primary dealer statistic for an as-of date after 19 August 2026
had been read by the author when this was written; the project's files hold primary-dealer values to 19 August 2026
only. A draft (version 1) was attacked by Grok under a blind rule and checked by Gemini Neon against the Bank's series
catalogue; their findings, checked by the supervisor at source, are summarised at the end. The commit time of this file
is the evidence that it came before the data. The week that matters (to 25 November) is published on Thursday
3 December 2026 at about 4:15 p.m. ET.

## The question

Who took the other side in cash bonds when stocks fell on 19 and 20 November? Futures data name sellers only among
futures traders. The primary dealers' weekly reports to the New York Fed are the free public view of the dealers in the
cash market. They cannot name a customer, but they show whether dealers' inventories, their trading with others and
their settlement fails moved unusually.

## What the author already knew

- Stocks fell for seven sessions, 12 to 20 November; on 20 November the S&P 500 fell 3.7% and the VIX closed at 35.89.
- Treasury yields rose in the week to 17 November (10-year 4.98% to 5.10%) and fell on 20 November (5.04% to 4.92%).
- Futures positions to 17 November (CFTC): Leveraged Funds cut 2-year Treasury futures shorts and added 10-year and
  ultra-bond shorts.
- Treasury's auction schedule (below). Nothing about dealer positions, trading or fails after 19 August 2026.

## Data

New York Fed Primary Dealer Statistics, `markets.newyorkfed.org/api/pd`, series break SBN2024 (from 3 July 2024),
$ millions, free, no key, not audited by the Bank. About 25 firms. Definitions are from the FR 2004 instructions
(July 2024 book):

- **Positions (FR 2004A)** are a stock at the close of the as-of Wednesday, at fair value, trade-date. The published
  series is long minus short. Because they are at fair value, a price rise raises the value of a net long position
  with no trading at all.
- **Transactions (FR 2004B)** are purchases plus sales, summed over the report week (Thursday to Wednesday). Not a
  net flow; there is no buy/sell split. "Others" means everyone except inter-dealer brokers, including other primary
  dealers and the New York Fed, so it is not "customers".
- **Fails (FR 2004C)** are summed over the report week, including weekends and holidays; a fail open two days or more
  is counted again on each day. A day-sum, not a stock.

Series used (levels; the author computes every change and ratio; the API's own "change from previous week" keys are
not used, because their catalogue descriptions are wrong):

| use | key | catalogue meaning |
|---|---|---|
| Treasury trading with others | PDGSWOEXT | ex-TIPS bills and coupons, dealer transactions with others |
| Treasury trading, total | PDGSWOEXTTOT | ex-TIPS, with inter-dealer brokers plus others |
| Treasury fails to deliver | PDFTD-USTET | ex-TIPS, fails to deliver |
| Treasury fails to receive | PDFTR-USTET | ex-TIPS, fails to receive |
| corporate bond trading with others | PDWOCS | corporate securities (including commercial paper), transactions with others |
| investment-grade corporate positions | PDPOSCSBND-L13, -G13, -G5L10, -G10 | net, four maturity buckets |
| below-investment-grade positions | PDPOSCSBND-BELL13, -BELG13, -BELG5L10, -BELG10 | net, four buckets |
| Treasury positions | PDPOSGST-TOT; PDPOSGS-B; PDPOSGS-BFRN; PDPOSGSC-L2, -G2L3, -G3L6, -G6L7, -G7L11, -G11L21, -G21 | net |

`PDTRGST-TOT` is not used: the catalogue describes it as TIPS trading, the same text as `PDTIPSTOT`.
The build must assert, on every week before the scored weeks, that PDGSWOEXTTOT equals PDGSIDBEXT plus PDGSWOEXT
(within $1 million) and that the Treasury position buckets plus bills and FRNs equal PDPOSGST-TOT; if either fails, the
build stops and reports it. It never stops silently.

## Weeks and auctions

- The report week runs Thursday to Wednesday. The week ending **Wednesday 25 November** holds 19, 20, 23, 24 and
  25 November, five full bond-market sessions (Thanksgiving, 26 November, is in the next week). The week ending
  **18 November** holds 12 to 18 November (11 November, Veterans Day, was a bond-market holiday and falls in the week
  ending 11 November).
- Treasury auctioned the 2-year note on 23 November, the 5-year note and 2-year FRN on 24 November and the 7-year note
  on 25 November (Treasury's tentative schedule for Q4 2026). The 20-year bond was auctioned on 18 November and the
  10-year TIPS on 19 November. Dealers' auction awards enter their positions on the auction day, so **no net Treasury
  position line carries a verdict.** They are reported, by bucket, with percentiles.

**Primary window:** the report week ending 25 November. **Secondary window:** the week ending 18 November.

## Measures and yardstick

- **Trading:** the week's sum divided by its number of bond-market sessions (SIFMA full closes removed; early closes
  count as a session). Then the ratio of that per-session figure to the mean per-session figure of the 13 report weeks
  before it.
- **Fails:** the week's sum (to deliver plus to receive, reported separately as well) as a ratio to the mean of the 13
  weeks before it. No session adjustment: fails are summed over calendar days.
- **Corporate positions:** the change, Wednesday to Wednesday, in the sum of the four investment-grade buckets
  (commercial paper excluded); the same for below investment grade.
- **Yardstick:** every report week in SBN2024 that has 13 earlier weeks, up to and including the week ending
  11 November 2026. For Treasury trading the yardstick is narrowed to weeks that contain the 2-, 5- and 7-year
  auctions of their month (about 24 weeks), so that the primary week is compared with like weeks; the full yardstick
  is reported beside it with no verdict.
- **Score:** percentile of the window's value among the yardstick values (share less than or equal). High at or above
  the 90th, Low at or below the 10th. A rank, not a p-value; with about 24 auction weeks the 90th percentile means
  roughly the top three.
- **Scoring needs the rows.** Before the 25 November week is in the file, every primary line records PENDING.

## Predictions

Credence is the author's, written before the data.

| id | measure (window) | rule | prediction | credence |
|---|---|---|---|---|
| T1 | Treasury trading with others, per-session ratio (primary; auction-week yardstick) | High | fires | 55% |
| T2 | Treasury fails, to deliver plus to receive, ratio (primary) | High | fires | 30% |
| C1 | corporate trading with others, per-session ratio (primary) | High | fires | 45% |
| C2 | investment-grade corporate positions, change (primary) | High (dealers took bonds onto inventory) | fires | 35% |
| C3 | below-investment-grade corporate positions, change (primary) | High | fires | 35% |
| T1s | Treasury trading with others, per-session ratio (secondary) | High | does not fire | 60% |

- **C2 and C3 work against the fair-value effect:** if corporate prices fell in the sell-off, a net long inventory is
  marked down, which pushes the change toward Low. A High therefore means dealers added bonds by more than the
  mark-down.
- **"Fires" on T1 or C1 says trading was unusually heavy, not who bought.** With no buy/sell split, the report cannot
  say whether dealers bought from or sold to others.
- **Reported, no verdict:** every Treasury position bucket (change and percentile); Treasury trading total and with
  inter-dealer brokers; fails to deliver and to receive separately; corporate fails (PDFTD-CS, PDFTR-CS); the full
  (all-weeks) yardstick for T1; and both windows for every line.

## What each outcome would mean

- **T1 and C1 fire, C2 or C3 fires:** dealers' cash-bond trading was heavy and they added corporate bonds, a measured
  sign that dealer balance sheets took some of the selling. It does not name the sellers.
- **T2 fires:** settlement strain in Treasuries in the crash week, the first free reading of that in this project.
- **Nothing fires:** the primary dealers' weekly reports show no unusual cash-bond activity in the crash week. That
  bounds the dealer side, it does not say no one sold.

## Known weaknesses, stated before the data

- **Weekly, Wednesday to Wednesday.** The primary week holds three sessions after the crash (23 to 25 November), so a
  reversal can hide 19 to 20 November.
- **Primary dealers only.** Non-primary dealers and principal trading firms are not covered; neither are stocks.
- **About 120 weeks of history in one form structure,** and about 24 auction weeks for T1. Ranks are coarse.
- **Trading is gross and unsigned; "others" is not "customers".**
- **One episode.**
- **The as-of date of the week ending 11 November** (a bond-market holiday) is read from the API, not assumed.

## Not to be changed after the data

The measures, windows, yardsticks, rules and predictions are fixed from this version. Any later change is a new test,
under a new name, reported beside this one.

## Changes from version 1 (after the attack and the catalogue check)

- The Treasury-trading key was wrong: `PDTRGST-TOT` is described as TIPS; replaced by PDGSWOEXT (with others) and
  PDGSWOEXTTOT (total). Neon found it in the catalogue; Grok found the same; the supervisor read both descriptions.
- Net Treasury position verdicts (D1, D1s) dropped: the 2-, 5- and 7-year auctions fall in the primary week and the
  20-year in the secondary, and positions are at fair value. The supervisor read the auction dates in Treasury's
  schedule.
- Fails and trading are scored as ratios to their own 13-week mean, trading per session, because FR 2004 reports both
  as sums over the week (the supervisor read the "cumulative basis" wording in the July 2024 instructions).
- Treasury trading is compared with like auction weeks.
- The corporate position test moved from the total (which includes commercial paper) to bond buckets split by rating.
- "Dealers sold to customers" removed: there is no buy/sell split, and "others" includes other dealers and the
  New York Fed.
- Release: Thursdays about 4:15 p.m. ET, at least an eight-day lag (New York Fed and Board pages).
