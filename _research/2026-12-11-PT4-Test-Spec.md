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
