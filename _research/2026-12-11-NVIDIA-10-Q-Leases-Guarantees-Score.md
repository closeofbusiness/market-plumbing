# NVIDIA's October-quarter 10-Q: leases not yet commenced scored, guarantees in the footnotes (11 December 2026)

Read by the supervisor at source on 11 December 2026: EDGAR submissions feed (data.sec.gov), then the filing on www.sec.gov.
10-Q for the quarter ended 25 October 2026, filed 9 December 2026, accession 0001045810-26-000101 (`nvda-20261025.htm`), the
last day of the Rule 12b-25 extension ([the late-filing note](2026-12-06-NVIDIA-Late-10-Q.md)). The July-quarter 10-Q
(accession 0001045810-26-000075, filed 26 Aug) was re-read for the prior figures.

## 1. The pre-registered lease line: FALSIFIED, above the range

The forecast (CALENDAR row PRE-REGISTERED 17 Oct; [g6 returns](2026-10-17-Grok-G6-Returns.md)) gave NVIDIA **56 (40-70)**, in
$bn, as "the sum of its not-commenced data-centre lease lines (now $25bn + $20bn)".

| | July quarter (26 Jul 2026) | October quarter (25 Oct 2026) |
|---|---|---|
| "Data center leases not commenced" (Note 10, future commitments table) | $25bn | **$74bn** |
| "Data center leases not commenced for third party" (additional commitments table) | $20bn | line no longer shown |
| Sum of the not-commenced data-centre lease lines | $45bn | **$74bn** |

- The $74bn is read twice: the table row ("— 1 2 4 4 63 74", in $bn by fiscal year, 2032 and later $63bn) and the inline XBRL fact
  `us-gaap:OtherCommitment` = 74 at scale 9 in the context tagged `nvda:DataCenterLeaseNotYetCommencedMember`. Whole billions, so
  the true figure is 73.5 to 74.5. The 70 bound is cleared by at least 3.5 either way.
- **Verdict: FALSIFIED (above 70).** Under the forecast's own reading, above the range means that signing ran ahead.
- **Presentation change, stated, not adjusted.** In July the $20bn third-party leases (about fifteen years, expected to commence
  in fiscal 2028-2029, "We expect to reassign these data center leases to third parties") sat in a separate table. In October
  that line is gone, and the single line says: "We may assign some of these leases to third parties in the future." The filing
  does not say whether the $20bn now sits inside the $74bn. Both readings falsify. If it does, the sum rose by $29bn. If it was
  dropped, own-use leases rose from $25bn to $74bn. The forecast counts the sum of lines, so neither reading is adjusted.
- The start window moved from "the third quarter of fiscal year 2027" to "the fourth quarter of fiscal year 2027", running to
  fiscal 2033. Terms are up to twenty years.

**Six-filer total.** At 30 Sep / 25 Oct, five filers stand at 355.73 + 130.5 + 164.922 + 364.6 + 74 = **$1,089.75bn**. The total
is scored when Oracle files its November-quarter 10-Q (mid-December; CALENDAR row 2026-12-15). With five lines in hand, the
pre-registered total range of 1,220-1,570 is reached only if Oracle reports at least $130.2bn. The total is not scored here.

## 2. Guarantees: now in the footnotes, with a stated measurement basis

The 22 August stack ([`guarantee_stack_raw.json`](guarantee_stack_raw.json), NVIDIA lens) called the conversion of the $105bn
SB Energy figure "from an 8-K narrative into a footnote with a stated measurement basis" the highest-value forward test. It has
happened.

| Maximum gross exposure, 25 Oct 2026 (Note 10) | $bn |
|---|---|
| Land, power and shell guarantees for neoclouds | 3.5 |
| SB Energy Corp. credit support guarantees (OpenAI affiliate tenant, about 4.25 GW, PORTS campus, Pike County, Ohio) | 105.0 |
| Power and systems credit support guarantees (two special-purpose entities, VIEs; new this quarter) | 9.5 |
| **Total** | **118.0** |

- **Basis.** All are "classified as credit derivatives", measured at fair value with Level 3 inputs (probability and loss given
  default, remedies, obligation amount, term), with changes in Other income, net. At 25 Oct the credit-derivative **asset** was
  **$450m** and the liability "was not significant". On $118bn of maximum exposure, NVIDIA's model values the guarantees,
  fees included, as worth more to NVIDIA than they are expected to cost.
- **Not yet live.** The SB Energy guarantees "generally" become effective on commencement of each lease. That cannot happen
  before ready-for-service, which needs SB Energy "to successfully finance the project". The amount increases phase by phase over
  nine phases, the first "originally scheduled for fiscal year 2029". The guarantees end on, among other things, "OpenAI
  achieving a satisfactory credit rating". In exchange, the site hosts NVIDIA infrastructure exclusively. NVIDIA holds an option
  for about 3.8 GW more, and the filing gives no dollar figure for it; none is imputed here.
- **VIEs.** NVIDIA now uses VIE language, for the SB Energy subsidiaries and the two power/systems entities, as "not the primary
  beneficiary". The August lens noted no VIE note existed.
- Escrow of $712m against the neocloud guarantees. "To date, we have not made any payments related to our guarantees."
- The $3.5bn appears again, unchanged. As in August, this is a carried-forward ceiling; its current level is not disclosed.

The project's $228.3bn guarantees-contracted figure (22 August) is not restated here. That needs the full stack re-read across
filers, not one filer's line.

## 3. Other lines read in passing (not scored)

- Future commitments (Note 10) total $518bn, against $366bn in July. Supply and capacity: $390bn, against $279bn. Cloud service
  agreements: $28bn, against $29bn. Equity investments: $20bn, against $25bn. Capital expenditures: $6bn, against $8bn.
  Neocloud cloud service agreements (formerly "AI cloud agreements"): $32bn, against $36bn.
- Equity investments held: $114bn, plus $20bn committed.
- Operating lease liabilities on balance sheet: $6.342bn present value ($8.433bn undiscounted), at a weighted term of 11.1 years.
- Controls: disclosure controls "were not effective" because of the material weaknesses already disclosed in the NT 10-Q.
  Management "performed additional procedures" and concluded that the statements fairly present, in all material respects.
  None of this note's figures depends on the controls finding, but each is a figure from a filer whose ICFR is currently
  ineffective.

## What changes

- CALENDAR: the ASC 842 re-read row (NVIDIA part) and the PRE-REGISTERED lease row record NVIDIA. Both stay open for Oracle.
- `dossiers/ai-funding.md`: the "Data used" line now points here.
- No page figure moves until Oracle's line closes the six-filer total.
