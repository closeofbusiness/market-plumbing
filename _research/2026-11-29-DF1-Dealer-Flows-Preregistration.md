# What did the primary dealers do in the November 2026 sell-off? Pre-registration (DF1)

Version 3, written 29 November 2026 (version 2 was committed at 10:38 CET the same day, 727ae13). No New York Fed primary dealer statistic for an as-of date after 19 August 2026
had been read by the author when this was written; the project's files hold primary-dealer values to 19 August 2026
only. Version 1 was attacked by Grok under a blind rule and checked by Gemini Neon against the Bank's series catalogue;
version 2 was attacked again by Grok and read by Neon as a builder would read it. Their findings, checked by the
supervisor, are summarised at the end. The commit time of this file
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
Two identities are REPORTED, never used to stop the build or to drop a week: PDGSWOEXTTOT against PDGSIDBEXT plus
PDGSWOEXT, and PDPOSGST-TOT against bills (PDPOSGS-B), FRNs (PDPOSGS-BFRN) and the seven coupon buckets. Tolerance is
$1 million times the number of parts. No scored line depends on either identity.

## Weeks and auctions

- The report week runs Thursday to Wednesday. The week ending **Wednesday 25 November** holds 19, 20, 23, 24 and
  25 November, five full bond-market sessions (Thanksgiving, 26 November, is in the next week). The week ending
  **18 November** holds 12 to 18 November (11 November, Veterans Day, was a bond-market holiday and falls in the week
  ending 11 November).
- Treasury auctioned the 2-year note on 23 November, the 5-year note and 2-year FRN on 24 November and the 7-year note
  on 25 November (Treasury's tentative schedule for Q4 2026). The 20-year bond was auctioned on 18 November and the
  10-year TIPS on 19 November. Dealers' auction awards enter their positions on the auction day, so **no net Treasury
  position line carries a verdict.** They are reported, by bucket, with percentiles.
- The 2-, 5- and 7-year notes of November settle on 30 November, in the next report week, so fails on those new
  notes are not in the primary week.

**Primary window:** the report week ending 25 November. **Secondary window:** the week ending 18 November.

## Definitions fixed before the data

- **Report weeks** are the as-of dates the API publishes, in order. The "week ending 11 November" is the latest as-of
  date on or before 11 November 2026, whatever its label. A report week's span is the day after the previous as-of
  date to its own as-of date.
- **Sessions** in a report week are the weekdays in its span on which Treasury's Daily Treasury Par Yield Curve has a
  row (Treasury publishes none on bond-market full closes and does publish on early closes, so an early close counts
  as a session). A week with fewer than three sessions is dropped from every yardstick; a scored week with fewer than
  three is NO READING.
- **Baseline.** For a report week w, the baseline is the mean of the 13 report weeks w-14 to w-2 (one week skipped).
  For the primary week (25 November) that is the 13 weeks ending 11 November, so the week ending 18 November, which
  is part of the episode, is never in a baseline. If any of those 13 weeks is missing, null or dropped, or two
  consecutive as-of dates among w-14 to w are more than 8 days apart, week w is dropped (yardstick) or NO READING
  (scored).
- **Trading per session** = the week's sum divided by its sessions. **Trading ratio** = per-session value divided by
  the baseline mean of per-session values. **Fails** = the week's sum (no session adjustment; fails are summed over
  calendar days); **fails ratio** = that sum divided by the baseline mean of sums.
- **Corporate position change** = the change from the previous as-of date in the sum of the four buckets, each read
  as a level. Investment grade: PDPOSCSBND-L13 (13 months or less), -G13 (over 13 months to 5 years), -G5L10 (over 5 to
  10 years), -G10 (over 10 years); the catalogue descriptions give these four ranges, which cover all maturities
  without overlap. Below investment grade: the four -BEL keys with the same ranges. Commercial paper is excluded. A
  null in any bucket makes that week's change missing (dropped or NO READING), never zero.
- **Yardsticks.** All: every report week with a computable value from the start of SBN2024 to the week ending
  11 November 2026. Auction weeks (T1 only): the report weeks whose span contains both the 2-year note and the 5-year
  note auction of their month, by auction date (FiscalData auctions_query, actual results; for a month not yet in
  that file, Treasury's tentative schedule). From July 2024 to September 2026 that is one week in every month
  (supervisor's count from FiscalData, 29 November); the primary week also holds the 7-year auction, which about two
  in three of the yardstick weeks do not, a bias toward firing that is stated here and not corrected.
- **Percentile** of a value x = (number of yardstick values less than or equal to x) / (number of yardstick values),
  the scored week excluded, no interpolation. High means at or above 0.90.
- **Scoring needs the rows.** Before the week ending 25 November is in the file, every scored line records PENDING;
  the script scores once, when it is.

## Scored lines

Credence is the author's, written before the data. A line fires only if every condition in its rule holds.

| id | rule (primary week, ending 25 November) | prediction | credence |
|---|---|---|---|
| T1 | Treasury trading with others (PDGSWOEXT): the trading ratio is High on the auction-week yardstick AND the per-session level is High on the same yardstick | fires | 45% |
| T2 | Treasury fails (PDFTD-USTET + PDFTR-USTET): the fails ratio of the sum is High on the all-weeks yardstick AND at least one leg's own fails ratio is High | fires | 25% |
| C2 | investment-grade corporate positions: the change is High on the all-weeks yardstick | fires | 35% |
| C3 | below-investment-grade corporate positions: the change is High on the all-weeks yardstick | fires | 35% |

- **C2 and C3** are changes in a fair-value stock. A rise in corporate bond prices marks a net long up with no buying,
  and a fall marks it down, so a High is "inventory value rose unusually", which includes both. The author does not
  know which way corporate prices moved in the week.
- **The published result** is each line's fire bit, and the Brier score of the four credences against those bits. No
  line is quoted without the other three.

## Reported, no verdict

- Treasury trading with others in the secondary week (18 November), on both yardsticks (was T1s; it is not scored
  because "does not fire" is the easy side of a 90th-percentile rule).
- Corporate trading with others (PDWOCS, including commercial paper), both weeks (was C1; commercial paper can drive
  it).
- Every Treasury position bucket, change and percentile; Treasury trading total and with inter-dealer brokers; fails
  to deliver and to receive separately; corporate fails (PDFTD-CS, PDFTR-CS); T1 on the all-weeks yardstick; both
  windows for every line; the two identities.

## What each outcome would mean

- **T1 fires:** dealers' Treasury trading with others was unusually heavy for an auction week. Not who bought.
- **T2 fires:** settlement strain in secondary-market Treasuries in the week of 19 to 25 November, the first free
  reading of that in this project.
- **C2 or C3 fires:** the value of dealers' corporate inventory rose unusually; with prices falling that would mean
  buying, with prices rising it need not.
- **Nothing fires:** the primary dealers' weekly reports show no unusual Treasury trading, fails or corporate
  inventory change in the crash week. That bounds the dealer side; it does not say no one sold.

## Known weaknesses, stated before the data

- **Weekly, Wednesday to Wednesday.** The primary week holds three sessions after the crash (23 to 25 November). For
  the corporate position lines a reversal can hide 19 to 20 November; for trading and fails, which are gross sums, a
  reversal adds to the total instead.
- **Primary dealers only.** Non-primary dealers and principal trading firms are not covered; neither are stocks.
- **About 120 weeks of history in one form structure,** and about 28 auction weeks for T1. Ranks are coarse.
- **Trading is gross and unsigned; "others" is not "customers".**
- **One episode.**
- **The as-of date of the week ending 11 November** (a bond-market holiday) is read from the API, not assumed.
- **Exchangeability.** The ratio design assumes the crash week's ratio to its baseline is comparable with earlier
  weeks' ratios to theirs. Holiday weeks and auction clusters inside a baseline make that only approximate.

## Not to be changed after the data

The measures, windows, yardsticks, rules and predictions are fixed from version 3. Any later change is a new test,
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

## Changes from version 2 (after Grok's second attack and Neon's builder read)

- T1s and C1 moved to reported, no verdict (an easy "does not fire"; commercial paper inside corporate trading).
- The baseline skips one week, so the week ending 18 November is never in the primary baseline.
- T1 needs both the ratio and the per-session level to be High; T2 needs the sum and at least one leg.
- Sessions are defined by Treasury's daily par curve; holidays, missing weeks, gaps and the 11 November as-of date have
  written rules; the percentile is defined exactly.
- Auction weeks are the weeks holding the 2-year and 5-year auctions, by actual date; the 7-year often falls in the
  next week, so requiring all three would have left about ten weeks.
- The identities are reported, never used to stop the build.
- C2 and C3 read as a change in inventory value, not as buying.
- A single published result: four fire bits and a Brier score.
- Credences: T1 45% (was 55%, because of the added level condition), T2 25% (was 30%).

## Note added 29 November, after registration (no scored rule changed)

The Treasury position total `PDPOSGST-TOT` includes TIPS despite its catalogue label: the gap to the nine nominal
parts equals the four TIPS position buckets to the dollar in all 124 weeks to 11 November. The script now also
reports an Identity 3 with the TIPS buckets added. Identity 2, the scored lines and the credences are unchanged.

