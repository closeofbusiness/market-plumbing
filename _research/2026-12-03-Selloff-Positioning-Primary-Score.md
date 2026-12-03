# The November 2026 sell-off in the futures data: the full window (10 to 24 November), scored

3 December 2026. This scores the primary-window lines of the pre-registration
([version 2](2026-11-24-Selloff-Positioning-Preregistration.md), committed before any of the data was pulled). The reports
came out on 30 November; the scoring was planned for that evening and ran three days late because the session had closed.
Script: `bin/selloff_positioning.py`; outputs in `data/selloff_positioning/`. The supervisor recomputed every E-mini S&P 500,
Nasdaq-100, Russell 2000 and yen net line from the raw file with separate code, and the changes, ranks and sample sizes
matched. The VIX and Treasury lines were not recomputed.

"Rank" is the share of all two-week changes since 2018 (461) at or below this one.

| line | change | rank | prediction | result |
|---|---|---|---|---|
| P1 Leveraged Funds, E-mini S&P 500 net | **+70,623** contracts (−303,060 to −232,437) | 85th percentile | sold (50%) | **INCONCLUSIVE**: they ended the window having bought |
| P2 Asset Managers rose more than Leveraged Funds | +2,420 against +70,623 | n/a | holds (55%) | **wrong** |
| P3 Leveraged Funds, E-mini Nasdaq-100 net | **−22,904** contracts (+13,967 to −8,937) | 5th percentile, Low | sold (45%) | **right** |
| P5a dollar-yen, H.10 | +0.25% (yen slightly weaker) | 49th percentile | yen not unusually stronger (60%) | INCONCLUSIVE by rule |
| P5b Leveraged Funds, yen net | +9,173 contracts | 78th percentile | no unusual covering (55%) | INCONCLUSIVE by rule |
| P6 Leveraged Funds, Treasury gross short | +$5.9bn of 10-year equivalents | 57th percentile | not cut (70%) | INCONCLUSIVE by rule |
| Seller rule: are Leveraged Funds the largest net seller of the S&P 500 contract? | Dealers −107,341; Asset Managers +2,420; Leveraged Funds +70,623; Other Reportables +33,454; Non-Reportables +844 | n/a | stated, not predicted | **not met** |

By the registration, a miss on the primary window is INCONCLUSIVE, because positions sold in the fall and rebuilt by the 24th
cancel out. The "does not fire" predictions (P5a, P5b, P6) could therefore be scored wrong but never right.

## What it shows

- **Leveraged Funds sold the technology index and bought the broad one.** The first week's pattern held over the whole
  window: Nasdaq-100 down 22,904 contracts, S&P 500 up 70,623 and Russell 2000 up 35,890 (97th percentile).
- **The largest net seller of S&P 500 futures was the Dealer class**, by 107,341 contracts (7th percentile). Dealers usually
  take the other side of clients' trades, so this does not show that dealers wanted to sell.
- **No sign of a yen-funded unwind** in the yen rate or in Leveraged Funds' yen futures over these two weeks.
- **Leveraged Funds had not cut their Treasury futures short** by the 24th.
- **The VIX (no verdict, as registered: a contract settled inside the window).** Leveraged Funds' gross short was 23,245
  contracts larger than on 10 November (95th percentile), and Asset Managers' net rose by 51,950 (99th percentile).
- **Japan's weekly flows (Ministry of Finance, descriptive).** In the week of 15 to 21 November, Japanese residents were net
  sellers of foreign equity (¥351bn) and net buyers of foreign long-term bonds (¥454bn). Foreign residents sold ¥571bn of
  Japanese equity, net.

## Limits

Futures only: cash shares, ETFs and options are not covered. The CFTC classifies traders, not trades. Two-week changes hide
anything sold and bought back inside the window. Nothing here shows why prices fell.
