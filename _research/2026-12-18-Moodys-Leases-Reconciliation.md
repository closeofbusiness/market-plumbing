# Moody's "$662bn" against our lease series: reconciliation

18 December 2026. Closes the Moody's leg of CALENDAR row 22 (added 26 Oct): "state each difference in dollars before quoting either".

## What Moody's said, and where it was read

| Figure | Wording | Read at |
|---|---|---|
| $662bn | data-centre lease commitments "not yet begun", five hyperscalers | Fortune, 25 Feb 2026, fetched by the supervisor 18 Dec |
| 113% | the $662bn as a share of the five's "most recent adjusted debt" (Moody's analysts Gonzales and Drake) | same page |
| $969bn | "total undiscounted future lease commitments" at the end of 2025; the $662bn is part of it | same page |
| above $1trn | not-yet-commenced data-centre leases, "up more than 50% from $662 billion at the end of 2025", Moody's report of 23 Sep 2026 | aiindustrytoday.com, a secondary site that itself cites "a report summarizing Moody's analysis" (fetched 18 Dec). Second-hand twice; not used for a number |

The five firms are Amazon, Meta, Alphabet, Microsoft and Oracle. The Moody's reports themselves need a login (moodys.com returned an empty shell) and were not read.

## How it compares with our series

Our series is the ASC 842 line "leases signed but not yet commenced", undiscounted, as each filer prints it, for six filers (the five plus NVIDIA).

| Difference | Effect, $bn |
|---|---|
| Filer set: our six include NVIDIA ($45bn in the July-quarter 10-Q: $25bn plus a $20bn third-party line) | our 30 Jun 2026 total $1,122.9bn becomes **$1,077.9bn** on Moody's five |
| Date: Moody's $662bn is at end-2025; our first six-filer total is at 30 Jun 2026 | not measured: we have no end-2025 total. The September report's "more than 50%" rise to above $1trn is consistent with $1,077.9bn (+63% on $662bn), but that rise is read second-hand |
| Scope: Moody's counts data-centre leases; filers print all leases not yet commenced (Microsoft and Meta do not split out data centres) | not measurable from the filings; data centres are the bulk by the filers' own descriptions |
| Discounting: both undiscounted | none |
| Oracle's date: Oracle's quarter ends a month before the others | inside the $1,077.9bn, Oracle's figure is its 31 May 2026 10-K line (by difference, about $247bn) |

**Verdict.** Moody's $662bn (end-2025) and our $1,077.9bn (mid-2026, same five firms) are not in conflict: the gap is the six months between the dates plus scope, and Moody's own later report, read second-hand, puts the same measure above $1trn. Quote either only with its date and filer set.

## How this was found

Muse Spark 1.3 (orchestrator_muse, 18 Dec, 128 s, 14 URLs fetched, fence clean) found the Fortune article, the September report title and the secondary copies. The supervisor re-fetched Fortune and the September summary and read each quoted figure there. One correction to Muse: its "$969bn" quote came from an aggregator copy and is not Fortune's wording; Fortune's own line is quoted above. Low-quality secondary sites Muse also cited (briefly-stg, tru.express, informedi, techinfrahub, flowverify) were not used.
