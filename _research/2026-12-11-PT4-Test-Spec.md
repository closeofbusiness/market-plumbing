# PT4 test specification, written blind (11 December 2026)

**Thesis PT4** ([practitioner-theses dossier](../dossiers/practitioner-theses.md)): real 10-year Treasury yields stay above
their 2015-2019 range while federal deficits, AI capital spending and defence spending are all rising.

This specification fixes the series, windows, the rule for "rising" and the verdicts **before** the decisive series are computed.
At the time of writing, the supervisor has seen three facts from the DR1 audit: a 10-year real yield of 2.95% on 3 Dec 2026, the
2015-2019 range (-0.09 to 1.17, 1,250 days), and single recent levels of the four drivers. The monthly history from 2020 onward
has not been computed or read for this test. Amendments after the build must be dated and kept beside the original text.

## What this test can and cannot say

PT4 is stated as a co-occurrence: high real yields *while* three spending lines rise. The test checks the co-occurrence and
whether it discriminates, meaning whether the yield is high only when the drivers rise. It cannot show that the spending
causes the yield level. Term premium, inflation expectations, the policy rate and foreign demand all move the real yield, and none is
controlled here. Every verdict below is about co-occurrence only.

## Series (all free issuer files, no key)

| Code | Series | Source | Frequency | Unit |
|---|---|---|---|---|
| Y | 10-year real yield, Treasury par real yield curve (TIPS), daily close | Treasury, Daily Treasury Par Real Yield Curve Rates | daily, monthly average | % |
| D | Federal deficit, trailing 12-month sum of monthly deficits (deficit positive) | Fiscal Data, Monthly Treasury Statement, Table 1 | monthly | $bn |
| C | Data-centre construction spending, private, seasonally adjusted annual rate, nominal | Census C30 Construction Spending | monthly | $bn SAAR |
| E | Private nonresidential equipment investment, nominal | BEA NIPA Table 5.3.5 (equipment line) | quarterly | $bn SAAR |
| F | National defence consumption expenditures and gross investment, nominal | BEA NIPA Table 3.11.5 (national defence total) | quarterly | $bn SAAR |

C and E together stand in for "AI capital spending"; neither is AI-specific. C is the narrower and E the broader proxy, and both
are reported. Nominal values are used throughout, because the thesis is about fiscal and funding flows, not volumes. The real
(chained-dollar) versions of E and F are reported beside the nominal ones but are not used for any verdict.

## Step 0: re-derive the range first

Recompute the 2015-2019 range of Y from Treasury's daily file: the minimum and maximum daily close and the count of days,
1 Jan 2015 to 31 Dec 2019. The DR1 audit found -0.09 (29 Aug 2019), 1.17 (8 Nov 2018), n = 1,250. If the build's figures differ,
the build's figures are used, the difference is stated, and nothing else in this specification changes. **The threshold is the
range maximum, H = 1.17 (or the re-derived value).** "Above the range" means a monthly average of Y strictly above H.

## Rule for "rising"

- **D, rising:** the trailing 12-month deficit in month m is larger than in month m-12.
- **C, rising:** the 3-month average of C ending in month m is larger than the 3-month average ending in month m-12.
- **E and F, rising:** the quarter's value is larger than the same quarter a year earlier. Each month takes the value of the
  quarter it falls in.
- Strictly greater, with no tolerance band. The year-on-year change is reported beside every flag, so a near-zero change is
  visible.
- **All rising (R)** is true in month m only if D, C, E and F are all rising.

## Windows

- **History window:** January 2015 to the last month in which all five series have a value. Data are at the build-date vintage,
  not real-time vintages, which is a stated limitation: revised data can flip a flag that was different when first published.
- **Forward window:** December 2026 to December 2027, scored monthly as each month's data arrive (rule in Part 3).

## Part 1: state now

At the last common month: Y monthly average against H, and the flags D, C, E, F, with their year-on-year changes.
- **CONSISTENT NOW:** Y > H and R is true.
- **NOT CONSISTENT NOW:** Y > H and R is false (name which driver is not rising), or Y ≤ H.

## Part 2: does the co-occurrence discriminate? (history window)

Count months in the 2×2 table: R true or false, against Y above or not above H. Report all four cells, and the denominator.

- **DISCRIMINATES:** Y is above H in at least 80% of R-true months **and** in at most 20% of R-false months, with each row
  holding at least 12 months.
- **DOES NOT DISCRIMINATE:** both rows have Y above H in more than 50% of their months, or both in fewer than 50%. That is, high
  real yields occur whether or not the drivers rise, or occur in neither case.
- **MIXED:** anything else.
- **TOO FEW MONTHS:** a row has fewer than 12 months. Report the counts and give no verdict.

As a known counter-case, the 2020-2021 period of rising deficits is inside the window on purpose. Nothing is excluded.

## Part 3: forward, pre-registered

For each month from December 2026 to December 2027, use the monthly average of Y, and the latest released value of each
driver as known on the 20th of the following month:
- If R is true and Y ≤ H, the month **FALSIFIES** PT4 as stated. One such month is enough.
- If R is true and Y > H, the month is **CONSISTENT**.
- If R is false, the month is **NOT APPLICABLE** and is recorded with the driver that stopped rising.

At December 2027 the result is FALSIFIED, CONSISTENT (every applicable month consistent, at least 6 applicable months), or
UNDETERMINED (fewer than 6 applicable months).

## Build rules

- One builder script with a self-test, writing CSVs under `data/pt4/`. Every source file is kept with its fetch date. The verdicts
  are computed by the script, not by hand.
- The builder does not see this file's verdict thresholds until the series are built and checked. It is given the series
  definitions and the "rising" rule only, and the supervisor applies Parts 1-3.
- An outside attack on this specification (one Grok parcel) runs before the build. It carries the blind rule: it may criticise
  the specification but must not fetch or compute Y, D, C, E or F after 2019.

---

## Version 2 (11 December 2026, after the outside attack; still blind)

An outside reviewer attacked version 1 ([the return](2026-12-11-PT4-Spec-Grok-Attack.md), nine objections). The supervisor
re-read the data definitions it relied on and makes the rulings below. Version 1 above is kept unchanged as the record. **Where
the two versions differ, version 2 governs.** No post-2019 value of any of the five series had been computed when this was
written. Six objections are accepted in full, three in part. Each partial ruling is stated as such.

| # | Objection | Ruling |
|---|---|---|
| 1 | The AI proxies are wrong. C30 excludes "racks or servers in data centers" and files computer centres under office; total equipment includes trucks and industrial machinery | **Accepted.** AI capital is two series: (C) Census C30 private data-centre construction and (E) BEA Table 5.3.5 information-processing equipment plus software. Total nonresidential equipment becomes a memo. If C and E disagree in a period (one rising, one not), the period is **PROXIES DISAGREE**. It is not counted as R-false, and in the forward window it is not applicable |
| 2 | NIPA defence is a production measure (pay, depreciation), not the fiscal flow | **Accepted.** F is the trailing 12-month sum of Monthly Treasury Statement outlays for the national defence function (budget, cash). NIPA 3.11.5 becomes a memo |
| 3 | The deficit includes interest, which moves with the yield; `record_date` is the publication date; nominal totals usually rise | **Accepted in part.** D is the trailing 12-month **primary** deficit (unified deficit minus net interest outlays), dated by accounting month, never by `record_date`. The verdict keeps a nominal D, because the thesis says "deficits are rising", not "deficits as a share of GDP". D as a share of trailing four-quarter nominal GDP (NIPA 1.1.5) is reported beside every flag as a sensitivity. The supervisor overrules the reviewer on making the GDP ratio the verdict series |
| 4 | Nominal changes reward price rises | **Accepted in part.** Flags stay nominal (the thesis is about financing flows), but every rising flag is labelled **RISING IN DOLLARS ONLY** when the real series falls (chained dollars for E; for C, the published construction price-deflated series if one exists, otherwise not labelled). The label is reported and does not change R. The supervisor overrules the reviewer on using real series for the verdict |
| 5 | "Rising" is fragile: strict inequality, revisions, quarters copied onto months, lags before 2015 | **Accepted.** Rising means at least **1 percent** above the same period a year earlier; between -1 and +1 percent is **FLAT**, which is not rising. C compares the not-seasonally-adjusted sum of the latest three months with the same three months a year earlier. E is used as quarters, never copied onto months, in Part 2. Data before January 2015 may be used for lags |
| 6 | H is a daily maximum compared with monthly averages; 2015-2019 months cannot be above it; Treasury changed method in December 2021 | **Accepted.** H_m is the highest monthly average of the official 10-year par real yield, January 2015 to December 2019, from the rates Treasury still marks official (the pre-December 2021 method, not restated). The daily maximum (audit: 1.17) becomes a memo. 2015-2019 is used only to set H_m and is excluded from Part 2. If H_m cannot be rebuilt, stop and amend before any verdict |
| 7 | Overlapping months are not independent; the threshold order is ambiguous | **Accepted in part.** Part 2 uses non-overlapping **quarters**, 2020Q1 to the quarter before the forward window. Y for a quarter is the mean of its three monthly averages. D, C and F are taken at the quarter's last month. The verdict uses the pooled table, with this precedence: (a) TOO FEW if either row has fewer than 8 quarters; (b) **CO-OCCURS** if at least 80% of R-true quarters and at most 20% of R-false quarters have Y above H_m; (c) **ASSOCIATION NOT SPECIFIC** if both row rates lie on the same side of 50%; (d) MIXED otherwise. Sub-tables 2020Q1-2021Q4 and 2022Q1 onward are reported but not scored. The supervisor overrules the reviewer on requiring both sub-tables to qualify, because the first has only 8 quarters by construction |
| 8 | The forward rule is too fragile (one month) and scores before the data exist | **Accepted in part.** A forward month is **scorable** on the first business day when four things exist: that month's par real yields, that month's MTS, that month's C30 print, and the BEA advance estimate for the quarter containing it. That day's files are archived, and later revisions do not change the score. No earlier period is substituted. Applicable means every flag is rising and the proxies agree. **FALSIFIED:** at least **two** applicable months with Y at or below H_m. **CONSISTENT:** at least 6 applicable months and none at or below H_m. Otherwise **UNDETERMINED** at the end of the window. The supervisor sets two months, not the reviewer's three: the thesis says "stay above", and two failures while every driver rises is enough to reject that |
| 9 | The labels will be read as causal | **Accepted.** Labels are as in rulings 7 and 8. Every verdict sentence carries this text: "Co-occurrence only: this count does not estimate the effect of spending on the real yield. The primary deficit excludes interest; the policy rate, inflation expectations, term premium and foreign demand are not held fixed." These thresholds are frozen; a later change is a new dated specification and does not apply to the forward window |

**Disclosure carried forward.** Before writing either version, the supervisor had seen one recent daily real yield (2.95 on
3 Dec 2026), the 2015-2019 daily range and single recent levels of the drivers. Version 1 picked H with that in view. The
reviewer's change to a monthly-average H_m was not chosen by the supervisor.

**The load-bearing assumption**, as the reviewer named it and as amended here: that the real yield above its 2015-2019 monthly
peak, in a period when the primary deficit, data-centre construction, information-processing investment and defence outlays
each rise by at least 1 percent a year, is what PT4 means. If the principal means something else by "AI capital spending" or
"deficits", the series change before the build, not after.

**Build order.** Step 0 (H_m) and the five series are built and checked first, by an agent that is not shown Parts 1-3 or the
thresholds. The supervisor then applies Parts 1-3 as amended.
