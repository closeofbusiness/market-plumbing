# What did the primary dealers do in the November 2026 sell-off? Scored (DF1)

6 December 2026. This scores the four lines of the pre-registration
([version 3](2026-11-29-DF1-Dealer-Flows-Preregistration.md), committed 29 November, before the data). The New York Fed
published the week ending 25 November on 3 December; the scoring was planned for that evening and ran three days late.
Script: `bin/df1_dealer_flows.py` (selftest 29 of 29 passed before the fetch); outputs in `data/df1_dealer_flows/`.

**Checked three ways.** The script, the supervisor's own code and a separate agent that saw only the rules and the
raw files gave the same values, the same four verdicts and the same Brier score. Two denominators differ by reading,
not by error, and neither changes a verdict (see "How it was checked").

"Percentile" is the share of yardstick weeks at or below this week's value; High means 0.90 or more.

| line | value, week ending 25 November | percentile (weeks) | prediction (credence) | result |
|---|---|---|---|---|
| T1 Treasury trading with others, per session against its 13-week baseline | ratio 1.097; level $163.6bn a session | ratio 0.72 (25 auction weeks); level 0.93 (28) | fires (45%) | **did not fire**: the level was High, the ratio was not |
| T2 Treasury fails, to deliver plus to receive, against baseline | ratio 0.718 (to deliver 0.672, to receive 0.760) | 0.14 (110); legs 0.11 and 0.21 | fires (25%) | **did not fire** |
| C2 investment-grade corporate positions, change | −$1,607m | 0.22 (123) | fires (35%) | **did not fire** |
| C3 below-investment-grade corporate positions, change | −$1,376m | 0.06 (123) | fires (35%) | **did not fire** |

**Brier score 0.1275**, the mean of 0.45², 0.25², 0.35² and 0.35² against four zeros. Every credence was below 50%, so
four misses cost less than they would at even odds (0.25).

## What it shows

- **Nothing unusual in the dealers' weekly reports for the crash week.** Their Treasury trading with others was heavy in
  dollars ($163.6bn a session, 93rd percentile of auction weeks) but only 10% above its own recent average, an ordinary
  rise (72nd percentile). The 13 weeks it is compared with averaged $149.1bn a session, which would itself rank at the
  80th percentile of all 124 weeks since July 2024.
- **Settlement fails were lower than usual**, not higher: about 28% below their 13-week average.
- **The value of dealers' corporate-bond inventories fell**, by $1.6bn for investment grade and $1.4bn below investment
  grade. Positions are at fair value, so this is falling prices, selling, or both; the data cannot split them. The
  below-investment-grade fall is near the bottom of the range (6th percentile) but the rule was registered for a rise.
- **This bounds the dealer side only.** It does not say no one sold, and it covers primary dealers, not other dealers,
  principal trading firms or stocks.

## Reported, no verdict (as registered)

- **The week ending 18 November.** Treasury trading with others: ratio 1.039, 56th percentile of auction weeks and 55th of
  all weeks. Fails ratio 0.871 (39th percentile). Investment-grade corporate positions −$1,243m (28th percentile),
  below investment grade +$273m (63rd).
- **Treasury positions rose $67.2bn in the week to 25 November** (99th percentile), $29.4bn of it in bills and $9.5bn in
  FRNs. The 2-year, 5-year and 7-year notes and the 2-year FRN were auctioned that week, and dealers' awards enter their
  positions on the auction day, which is why no position line carries a verdict.
- Corporate trading with others (including commercial paper): ratio 0.997 in both weeks, 46th percentile. Corporate
  fails: ratio 0.940 (35th percentile) in the primary week, 1.200 (71st) in the secondary.
- Every line, both windows: `data/df1_dealer_flows/results.csv`. Identities 1 and 3 close to the dollar in all 126
  weeks; Identity 2 shows the known TIPS gap ($38.4bn in the primary week).

## How it was checked

- **The supervisor** recomputed T1, T2, C2 and C3 for both windows from `raw/` with separate code: same values to six
  decimals, same percentiles, same sample sizes (110 weeks for ratios, 123 for changes, 25 and 28 auction weeks).
- **A blind agent** (Sonnet, given only the pre-registration and `raw/`, not the script or its output) got the same values
  and verdicts. It reported 109 weeks for the ratios and 24 auction weeks, for two reasons:
  - The first week in the data (3 July 2024) has no earlier report date. The script gives it the registered Thursday to
    Wednesday span; the agent dropped it, which removes one baseline. The script's reading follows the registration's
    definition of a report week.
  - FiscalData's auction file still ends on 22 October 2026. The script holds the October 2-year (26 October) and 5-year
    (27 October) dates in a fallback table committed on 29 November, before the data, taken from TreasuryDirect. The
    agent had no web access and left October out; with those dates added it got 25 and 0.72, as the script did.
  - For the per-session level it also required a valid baseline, which the registration does not ask for (24 weeks
    instead of 28). The level percentile was High either way.
- **Data**: fetched 6 December 09:53 UTC, uncapped (`raw/fetch_log.csv`); every New York Fed series has 126 weeks,
  3 July 2024 to 25 November 2026, no nulls and no gap over 7 days. Both scored weeks have five sessions.
- **Revisions.** Against the capped fetch of 29 November, the New York Fed had revised two baseline weeks of Treasury
  trading: 7 October (with others −$53m, with inter-dealer brokers +$54m) and 21 October (−$140m and +$139m), on weekly
  totals of $596bn to $698bn. The registration does not address revisions; the score uses the data as published on
  6 December. The effect on the T1 baseline is under 0.01%.

## Limits

- One episode, weekly data, Wednesday to Wednesday: the week to 25 November mixes the crash days (19 and 20 November) with
  three sessions after.
- About 25 auction weeks for T1; ranks are coarse.
- Trading is gross and unsigned, and "others" includes other dealers and the New York Fed.
