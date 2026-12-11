# US corporate and foreign bonds: which holders took the net increase, 2024Q1-2026Q2 (Federal Reserve Z.1, table F3.5)

This folder shows which kinds of holders took the net increase in US corporate and foreign bonds from 2024Q1 to 2026Q2, in the Federal Reserve's financial accounts (Z.1 table F3.5, release 20261210). US insurers (life and property-casualty) took 31.19% of the all-sector net, $746.6bn of $2,393.4bn (unadjusted basis, 2024Q1-2026Q2), ranking third of seven holder groups, behind registered funds and the rest of the world.

These are flows for the whole US corporate and foreign bond market; Z.1 has no line for the AI companies' bonds, so nothing here shows who holds AI debt or who bought any deal, and a net acquisition is purchases minus sales and redemptions, not purchases.

The wave-window shares were seen during review, before this spec was committed, so they are reported, not tested. Three statements about how the shares move when the next release arrives are registered in advance: the insurer, registered-fund and rest-of-the-world shares of the 2024Q1-2026Q2 net each move by less than 2.0 percentage points between the 11 Sep 2026 and the 10 Dec 2026 releases. They are scored on the 10 Dec 2026 release and read PENDING until it is cached; see "Revisions and the registered statements" below.

## What the net was made of, before any holder

Net issuance is new bonds issued minus redemptions. Over 2024Q1-2026Q2 (10 quarters, unadjusted), by issuer sector; the denominator of every share is the all-sector net of $2,393.4bn (line 1 of the table).

| Issuer sector | Net issuance | Per-quarter average | Share of the net |
| --- | --- | --- | --- |
| All issuers (line 1) | $2,393.4bn | $239.3bn | 100.00% |
| Nonfinancial corporate business | $943.1bn | $94.3bn | 39.41% |
| Domestic financial sectors | $814.5bn | $81.4bn | 34.03% |
| of which US-chartered depository institutions | -$10.2bn | -$1.0bn | -0.43% |
| of which issuers of asset-backed securities | $337.5bn | $33.7bn | 14.10% |
| of which finance companies | $56.8bn | $5.7bn | 2.37% |
| of which mortgage REITs | $33.4bn | $3.3bn | 1.40% |
| of which business development companies | $47.2bn | $4.7bn | 1.97% |
| of which security brokers and dealers | $204.0bn | $20.4bn | 8.52% |
| of which holding companies | $145.8bn | $14.6bn | 6.09% |
| of which other financial business | $0.0bn | $0.0bn | 0.00% |
| Rest of the world (foreign bonds US residents acquired) | $635.8bn | $63.6bn | 26.56% |

The instrument is all corporate and foreign bonds: investment grade and high yield, financial issuers, private-label ABS and MBS, and foreign bonds held by US residents. Z.1 has no line for the AI issuers, so this table cannot say who took their bonds. For context only, the BIS Quarterly Review of 16 March 2026 reports that hyperscalers' gross bond issuance was "topping $100 billion in 2025"; that is gross issuance by five firms, so it is not comparable with a net figure and no ratio is computed here.

## The holders, 2024Q1-2026Q2

Net acquisition is purchases minus sales and redemptions over the period. The denominator of the share of the net is the all-sector net of $2,393.4bn (line 13); the denominator of the share of the positive flows is $2,994.0bn, the sum of the positive net acquisitions of the nine groups. The offset ratio (the all-sector net divided by the sum of the absolute net acquisitions of the 28 holder lines) is 0.6472, so the stability flag is "ok".

| Holder group | Net acquisition | Per-quarter average | Share of the net | Share of the positive flows |
| --- | --- | --- | --- | --- |
| **All holders (line 13)** | $2,393.4bn | $239.3bn | 100.00% | - |
| **US insurers (life and property-casualty)** | $746.6bn | $74.7bn | 31.19% | 24.94% |
| Life insurers | $573.2bn | $57.3bn | 23.95% | 19.15% |
| of which life insurers' general accounts | $429.2bn | $42.9bn | 17.93% | 14.33% |
| of which life insurers' separate accounts | $144.0bn | $14.4bn | 6.02% | 4.81% |
| Property-casualty insurers | $173.4bn | $17.3bn | 7.24% | 5.79% |
| **Pension funds** | $25.1bn | $2.5bn | 1.05% | 0.84% |
| Private pension funds | -$27.2bn | -$2.7bn | -1.14% | - |
| Federal government pension funds | $2.2bn | $0.2bn | 0.09% | 0.07% |
| State and local pension funds | $50.1bn | $5.0bn | 2.09% | 1.67% |
| **Registered funds** | $1,135.0bn | $113.5bn | 47.42% | 37.91% |
| Mutual funds | $477.2bn | $47.7bn | 19.94% | 15.94% |
| Closed-end funds | $0.9bn | $0.1bn | 0.04% | 0.03% |
| Exchange-traded funds | $645.0bn | $64.5bn | 26.95% | 21.54% |
| Interval and tender-offer funds | $11.9bn | $1.2bn | 0.50% | 0.40% |
| **Rest of the world** | $932.8bn | $93.3bn | 38.97% | 31.16% |
| **Banks and credit unions** | $90.3bn | $9.0bn | 3.77% | 3.01% |
| **Households and nonprofits (residual)** | -$583.5bn | -$58.4bn | -24.38% | - |
| **Hedge funds and private debt funds** | -$17.1bn | -$1.7bn | -0.72% | - |
| Hedge funds (domestic) | -$10.6bn | -$1.1bn | -0.44% | - |
| Private debt funds | -$6.5bn | -$0.7bn | -0.27% | - |
| Households plus hedge funds plus private debt funds (derived) | -$600.7bn | -$60.1bn | -25.10% | - |
| **Government-sponsored enterprises and security brokers and dealers** | $14.7bn | $1.5bn | 0.61% | 0.49% |
| **Other holders** | $49.6bn | $5.0bn | 2.07% | 1.66% |

A share can be below zero or above 100% because the total is a net: groups that reduced their holdings count as negative, so the rest add to more than 100%.

Ranked by net acquisition among the seven groups (insurers, pension funds, registered funds, rest of the world, banks, households, hedge funds and private debt funds): 1 Registered funds; 2 Rest of the world; 3 US insurers; 4 Banks and credit unions; 5 Pension funds; 6 Hedge funds and private debt funds; 7 Households and nonprofits.

## Against 2017-2019, and the yearly path

Each cell is the group's share of the all-sector net for that window, with the net acquisition in $bn in brackets; unadjusted basis. The rows between the two windows are in the same table; no sentence here compares two windows.

| Window | All-sector net ($bn) | Insurers | Pensions | Registered funds | Rest of the world | Banks | Households (residual) | Hedge and private debt funds | GSEs and dealers | Other |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2017Q1-2019Q4 | 1,132.1 | 40.4% (456.9) | -2.1% (-23.6) | 47.0% (531.6) | 36.7% (415.3) | -2.8% (-31.9) | -23.6% (-267.5) | 2.9% (33.1) | -2.4% (-27.2) | 4.0% (45.5) |
| 2017 | 562.2 | 17.0% (95.5) | 6.0% (33.8) | 40.9% (230.1) | 57.2% (321.5) | -3.1% (-17.5) | -21.8% (-122.5) | 0.9% (5.0) | -1.6% (-9.0) | 4.5% (25.3) |
| 2018 (offsetting) | 271.9 | 68.5% (186.2) | 11.1% (30.3) | 57.5% (156.4) | -22.9% (-62.2) | -7.2% (-19.5) | -8.6% (-23.3) | -1.5% (-4.1) | -4.2% (-11.5) | 7.2% (19.7) |
| 2019 (offsetting) | 298.1 | 58.8% (175.2) | -29.4% (-87.6) | 48.7% (145.2) | 52.3% (156.0) | 1.7% (5.1) | -40.8% (-121.7) | 10.8% (32.2) | -2.2% (-6.7) | 0.2% (0.5) |
| 2020 | 963.5 | 25.9% (250.0) | 12.3% (118.3) | 43.3% (417.5) | 22.1% (213.4) | 2.2% (21.5) | 3.1% (30.1) | -2.8% (-26.7) | -2.2% (-21.6) | -4.1% (-39.0) |
| 2021 | 786.9 | 33.8% (265.7) | 17.1% (134.3) | 50.1% (394.2) | 9.2% (72.7) | 26.7% (210.3) | -42.2% (-331.8) | -4.0% (-31.8) | 6.3% (50.0) | 3.0% (23.4) |
| 2022 (offsetting) | 433.2 | 57.9% (250.8) | 13.4% (58.2) | -1.9% (-8.3) | 24.4% (105.6) | 35.8% (155.1) | -54.1% (-234.6) | 10.8% (46.6) | 1.7% (7.5) | 12.0% (52.2) |
| 2023 | 601.1 | 21.1% (126.7) | -1.5% (-8.8) | 13.5% (81.1) | 49.9% (299.8) | -14.2% (-85.5) | 26.5% (159.1) | 7.0% (42.0) | 2.3% (13.7) | -4.5% (-26.9) |
| 2024 | 788.4 | 37.4% (294.9) | 5.5% (43.6) | 44.4% (350.0) | 37.9% (298.8) | -3.0% (-24.0) | -20.6% (-162.4) | -1.7% (-13.5) | -0.3% (-2.7) | 0.5% (3.7) |
| 2025 | 919.1 | 31.8% (292.1) | -1.8% (-16.9) | 39.5% (363.1) | 42.0% (386.2) | -0.2% (-2.1) | -13.9% (-128.2) | -1.1% (-10.1) | 0.3% (2.3) | 3.5% (32.6) |
| 2026H1 | 685.8 | 23.3% (159.6) | -0.2% (-1.6) | 61.5% (421.9) | 36.1% (247.8) | 17.0% (116.3) | -42.7% (-293.0) | 0.9% (6.4) | 2.2% (15.2) | 1.9% (13.2) |
| 2024Q1-2026Q2 | 2,393.4 | 31.2% (746.6) | 1.0% (25.1) | 47.4% (1,135.0) | 39.0% (932.8) | 3.8% (90.3) | -24.4% (-583.5) | -0.7% (-17.1) | 0.6% (14.7) | 2.1% (49.6) |

A window marked offsetting (2018, 2019, 2022) has an offset ratio below 0.5: groups adding and groups reducing holdings largely cancel, so a small change in any line moves every share in that row a lot.

## The insurer line and reinsurance

Only uncollateralised coinsurance moves the bonds to the reinsurer, which is in the rest of the world if it is offshore. Under funds withheld and modified coinsurance the US insurer keeps investing the assets, and US captives are brought into the life sector (Board FEDS Note, 12 Oct 2018). The size of each structure is unknown, so the insurer line may be understated by an unknown amount. Bonds held through funds sit in the fund sectors.

## The household line is a residual

Households and nonprofits are what is left of the table after the other 27 holder lines: any error in those lines, and any holder the Fed cannot place, lands in this line, so it is the least secure number in every table. Domestic hedge funds and private debt funds are separate lines. Over 2024Q1-2026Q2 (unadjusted; the denominator of each share is the all-sector net of $2,393.4bn):

| Line | Net acquisition | Share of the net |
| --- | --- | --- |
| Households and nonprofits (residual) | -$583.5bn | -24.38% |
| Hedge funds (domestic) | -$10.6bn | -0.44% |
| Private debt funds | -$6.5bn | -0.27% |
| Hedge funds and private debt funds | -$17.1bn | -0.72% |
| Households plus hedge funds plus private debt funds (derived) | -$600.7bn | -25.10% |

## Amounts outstanding, and level change minus net acquisition

Share of the holders' total of the amounts outstanding at the end of the quarter, with the level in $bn in brackets. The denominator is the sum of the 28 holder lines' levels ($17,610.6bn at 2026Q3); the instrument discrepancy (line 54) is printed beside it in level_shares.csv (-$309.2bn at 2026Q3).

| Holder group | 2016Q4 | 2019Q4 | 2021Q4 | 2023Q4 | 2026Q3 |
| --- | --- | --- | --- | --- | --- |
| US insurers (life and property-casualty) | 26.8% (3,126.7) | 27.9% (3,865.3) | 27.2% (4,313.6) | 27.2% (4,056.3) | 26.7% (4,705.6) |
| Pension funds | 10.2% (1,192.2) | 9.6% (1,334.1) | 10.0% (1,587.6) | 9.6% (1,429.4) | 7.7% (1,360.2) |
| Registered funds | 18.8% (2,193.4) | 20.6% (2,850.3) | 22.9% (3,631.7) | 21.2% (3,161.7) | 24.4% (4,297.1) |
| Rest of the world | 29.4% (3,429.8) | 28.8% (3,979.5) | 27.7% (4,401.6) | 28.8% (4,289.8) | 29.0% (5,114.6) |
| Banks and credit unions | 5.8% (682.5) | 4.7% (654.6) | 5.6% (888.0) | 6.1% (908.4) | 5.7% (1,012.5) |
| Households and nonprofits (residual) | 1.5% (178.1) | 1.5% (211.8) | 1.3% (210.2) | 1.3% (199.0) | 1.1% (189.0) |
| Hedge funds and private debt funds | 2.2% (260.9) | 2.2% (305.6) | 1.6% (248.8) | 2.0% (302.3) | 1.6% (288.1) |
| Government-sponsored enterprises and security brokers and dealers | 1.0% (113.4) | 0.6% (87.6) | 0.4% (68.8) | 0.6% (82.7) | 0.6% (110.0) |
| Other holders | 4.2% (491.2) | 3.9% (546.3) | 3.2% (513.3) | 3.2% (471.7) | 3.0% (533.4) |

Change in the amount outstanding over the window minus the window's net acquisition is, for most groups, mainly price changes and other changes in volume; for the household line it is not (see the note below the table). For 2024Q1-2026Q2, from the end of 2023Q4 to the end of 2026Q2, in $bn:

| Holder group | Level, start | Level, end | Net acquisition | Level change minus net acquisition |
| --- | --- | --- | --- | --- |
| All holders (sum of the 28 holder lines) | $14,901.3bn | $18,066.9bn | $2,393.4bn | $772.3bn |
| US insurers (life and property-casualty) | $4,056.3bn | $4,855.5bn | $746.6bn | $52.6bn |
| Pension funds | $1,429.4bn | $1,473.5bn | $25.1bn | $19.0bn |
| Registered funds | $3,161.7bn | $4,356.2bn | $1,135.0bn | $59.5bn |
| Rest of the world | $4,289.8bn | $5,244.7bn | $932.8bn | $22.0bn |
| Banks and credit unions | $908.4bn | $1,018.3bn | $90.3bn | $19.7bn |
| Households and nonprofits (residual) | $199.0bn | $192.0bn | -$583.5bn | $576.6bn |
| Hedge funds and private debt funds | $302.3bn | $290.6bn | -$17.1bn | $5.4bn |
| Government-sponsored enterprises and security brokers and dealers | $82.7bn | $99.2bn | $14.7bn | $1.7bn |
| Other holders | $471.7bn | $537.0bn | $49.6bn | $15.8bn |

For households and nonprofits the $576.6bn is not a measured price effect: their net acquisition is the figure that closes the flow table, their amount outstanding is a separate series that moved only from $199.0bn to $192.0bn, and the two do not reconcile, so read this row, and the all-holder row that includes it, as a gap between two series.

## Revisions and the registered statements

Z.1 revises its history at every release. revisions.csv compares every window, group and basis between adjacent releases; 2 releases cached so far, so it holds 910 rows. The window 2024Q1-2026Q2 stays fixed in every release; a later quarter enters only the extended window wave_ext.

Registered statements (scored on the first release that carries 2026Q3, expected 10 Dec 2026): each group's share of the 2024Q1-2026Q2 net on that release is compared with the same share on the 11 Sep 2026 release. STABLE means the two differ by less than 2.0 percentage points, MOVED means 2.0 or more, PENDING means no release with 2026Q3 is cached yet. The 2.0 is not calibrated against any earlier revision. A MOVED is a result, written beside the old value.

| Statement | Group | Share, release 20260911 | Share, new release | Absolute change (pp) | Label |
| --- | --- | --- | --- | --- | --- |
| SREV | US insurers (life and property-casualty) | 33.26% | 31.19% | 2.070 | MOVED |
| SREV-F | Registered funds | 48.52% | 47.42% | 1.094 | STABLE |
| SREV-R | Rest of the world | 41.92% | 38.98% | 2.949 | MOVED |

## Columns and words

- **Net acquisition**: purchases minus sales and redemptions over the period, by holders in a sector. **Net issuance**: new bonds issued minus redemptions, by issuers in a sector.
- **Share of the net**: 100 times the group's window sum divided by the all-sector window sum (line 13 for holders, line 1 for issuers); a ratio of sums, never a mean of quarterly shares.
- **Share of the positive flows**: 100 times the group's net acquisition divided by the sum of the positive net acquisitions of the nine groups (three issuer groups); blank when the group's figure is zero or negative.
- **Per-quarter average**: the window sum divided by the number of quarters in the window.
- **Offset ratio**: the absolute all-sector net divided by the sum of the absolute window sums of the 28 holder lines (lines 2, 3 and 12 for issuers); below 0.5 every share in the window is marked offsetting.
- **Residual**: a figure obtained by subtraction (the household line); every error in the other lines lands in it.
- **Seasonally adjusted**: the Fed's annual-rate series divided by 4 (basis fa_div4); the headline basis fu is the unadjusted quarterly figure.
- **pp**: percentage points. **Release**: a dated posting of the Z.1 data (the folder date of its zip). **Z.1**: the Fed's Financial Accounts of the United States.
- **Level**: the amount outstanding at the end of a quarter; LM codes are market value, FL codes state no valuation basis in the dictionary (valuation fl_unspecified).

The twelve CSV files: quarterly.csv (every flow code, 2017Q1 to the latest quarter, both bases), levels.csv (every level code from 2016Q4), windows.csv (window sums, shares, offset ratio and stability flag by side, group and basis), level_shares.csv and level_change.csv, headline.csv (the 2024Q1-2026Q2 shares and the ranks), comparisons.csv (2024Q1-2026Q2 minus each comparison window, in pp), revisions.csv, registered.csv, checks.csv, vintages.csv and fetch_log.csv. Column names ending _usd_mn are millions of dollars; _pct is percent; _pp is percentage points. SOURCES.md lists every request, the wording of every series code and the builder's decisions.

## Citations

Board of Governors of the Federal Reserve System, Financial Accounts of the United States (Z.1), release 20260911, 20261210, tables F3.5 and S1281 (public domain, 17 U.S.C. 105). BIS Quarterly Review, 16 March 2026 (context figure only). Board of Governors FEDS Note of 12 October 2018 (reinsurance structures). The specification and the supervisor's rulings are in [the spec](../../_research/2026-10-26-Z1-Corporate-Bond-Holders-Spec.md). How the numbers were fetched, the checks and the builder's decisions are in [SOURCES.md](SOURCES.md).
