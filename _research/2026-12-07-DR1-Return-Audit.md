# DR1 return: audit under C-055 (7 December 2026)

The return is filed verbatim as [`2026-12-07-DR1-Practitioner-Theses-Return.md`](2026-12-07-DR1-Practitioner-Theses-Return.md).
It came from Gemini Deep Research on parcel DR1 v2 and was received 7 Dec 2026, a week before it was due. It has 7 tables, 67 rows
and 132 works cited. Four Sonnet agents audited one group of tables each (PT1c; PT2a-c; PT4; PT5a-b). Each fetched every row URL
and every cited URL it could reach, and re-derived every number from the issuer. The supervisor fetched the sec.gov URLs with the
declared contact (all four returned 200) and re-read two figures at source: the Treasury 10-year real yield, 2.95 on 3 Dec 2026, and
the Fed H.10 yen rate, 160.03 on 1 Sep and 153.50 on 9 Sep 2026. Nothing below is a finding about the theses. It records which
leads hold.

## Result in one paragraph

No URL was invented. One cited page is dead (an EFMA PDF, 404). Eight hosts refused scripted access, and none was routed
around: CME, ResearchGate, IMF, CBO, the Federal Register, congress.gov bill pages, parliament.uk and tokyobrief. The number of
rows in each verdict class, out of 67:

| Verdict | Rows |
|---|---|
| Supported | 20 |
| Partly supported | 25 |
| Not supported by its own footnote | 1 |
| Unverifiable (refused host, design text, or a negative claim) | 16 |
| Analysis or definition with no source to check | 5 |

No row carries an unasked DOI, working-paper number or volume/page number in its text. Legal instrument numbers (Directive
(EU) 2025/2, Delegated Regulation (EU) 2026/269, Regulation (EU) 2024/1623, PRA PS1/26) name the measures themselves. They were
checked and are correct, so they are kept. The usual Deep Research failure shows again. The sources are real; what they are said
to contain is often stretched (fuller notes below).

## Contamination: our own dossier was in its context

Works-cited entry 22 is "practitioner-theses.md", this project's own register, with no URL. The file was evidently attached when
the prompt was pasted. The parcel kept our own figures out of the prompt so that they could not anchor the answer, and this
undid that. Two traces of it:
- The CME yen contract size, "JPY 12,500,000", is cited to entry 22 alone.
- The "160-162" intervention zone in PT1c row 7 is the wording of our PT1a and appears on none of the cited pages.

Rule from now on: the operator pastes only the text below the `---` line, with no files attached. This goes into the DR2 handoff
before DR2 is pasted.

## By thesis: what holds and what it changes

**PT1c (yen reversals and rate checks): not testable on free data.**
- Japan's Ministry of Finance publishes intervention amounts, but no log of rate checks. The return's JPY 15,399.3 billion for
  July to September 2026 re-derives on the quarterly page as 7,975.6 + 5,552.3 + 1,871.4. So does JPY 0 for 29 Oct to 26 Nov.
- Free intraday yen futures volume does not exist. Historical intraday data is sold by CME. CME's free daily volume pages refused
  scripts.
- Prior work:
  - Ito and Yabu (NBER w26644) holds, including the T+2 settlement-date point.
  - Dominguez (2006) is misstated. The 10-minute effect is for DEM/USD; for USD/JPY the Bank of Japan effect lasts about an hour.
- The two contested amounts are settled by Ministry of Finance data:
  - 30 Jul 2026: JPY 7,975.6 billion. The JPY 8.45 trillion figure is a Bloomberg estimate.
  - 11 Jul 2024: JPY 3,167.8 billion, not 3.57 trillion.
- Change to the register: none. PT1c stays open and untestable on free data.

**PT2a (autocallable issuance since 2022): partly measurable.**
- EUSIPA's quarterly European report holds: EUR 51 billion in Q4 2025, up 31%. It pools all investment and leverage products, so
  it is not a series for autocallables alone.
- US Form 424B2 pricing supplements could be counted by script. SEC's submissions.zip opens (1.58 GB, updated 5 Dec 2026). Telling
  autocallables apart from plain notes needs a parser; that is a project of its own.
- The Korean figures rest on secondary sources (SRP, BigGo), and the two measure different things:
  - KRW 96.7 trillion: all derivative-linked securities, end-June 2026.
  - KRW 11.5 trillion: capital-at-risk ELS only, end-2025.
  - Whether SEIBro's interface needs an API key is unknown.
- The JSDA file is about options on bonds, not autocallables, so it is not a measure for this thesis.
- The SRP row is not supported by its own footnote.

**PT2b and PT2c (dealer hedging dampens volatility inside barriers and amplifies moves at them): no free data.**
- No free data on hedging flows or on the barrier map currently outstanding.
- Prior work that holds:
  - The BIS Quarterly Review of September 2026. It says hedging near the upper barrier tends to amplify moves, and that
    structured-product hedging "now likely reinforces" the leveraged-ETF channel in Samsung and SK Hynix. The return dropped the
    "likely".
  - Barthe's EDHEC thesis (29 Jan 2025). Its abstract says popular US equities have lower volatilities; the paper itself sits
    behind ResearchGate's refusal.
- The gamma/vega sign-flip claim cited to the BIS is not in the BIS text.
- Change to the register: none. Both stay open.

**PT4 (real 10-year yields stay above their 2015-2019 range while deficits, AI capex and defence rise): testable now on issuer
data.**
- Every figure re-derives at the issuer:
  - 10-year real yield 2.95% on 3 Dec 2026 (Treasury).
  - Nominal 10-year 5.08% (Treasury).
  - October 2026 deficit USD 404.06 billion (Monthly Treasury Statement).
  - Q3 2026 nonresidential equipment USD 2,054.8 billion SAAR (BEA table 5.3.5).
  - National defence USD 1,232.2 billion SAAR (BEA table 3.11.5).
- The FY2026 deficit, USD 1,992.47 billion, is the September statement's figure, restated to 1,992.57 in the October statement.
  It is not an OMB figure.
- The "USD 4.4 billion of data-centre construction in June 2026" is Our World in Data's inflation-adjusted number. Census's nominal
  figure is USD 6.24 billion (not seasonally adjusted); the seasonally adjusted annual rate is 72.7 billion.
- The auditor computed the 2015-2019 range of the Treasury 10-year real yield over 1,250 days: -0.09 (29 Aug 2019) to 1.17
  (8 Nov 2018). On 3 Dec 2026 it is 2.95, far above that range.
- Prior work holds:
  - Laubach (2003): deficit effect about seven times the debt effect.
  - BIS September 2026: 10-year yields up 31, 34, 27 and 24 bp in the US, Germany, Japan and the UK, 1 Jun to 3 Sep 2026; term
    premia explain about 40%.
  - The IMF 2025 paper could not be opened (403).
- Release dates confirmed at the issuers: Monthly Treasury Statement 10 Dec 2026, BEA 23 Dec 2026, Census 4 Jan 2027. BEA's
  Q4 2026 dates are 28 Jan, 25 Feb and 31 Mar 2027; the return wrongly said they were not shown.
- Change to the register: PT4 can be tested in-house on Treasury, Fiscal Data, BEA and Census files. Calendared.

**PT5a (rule changes since 2025 raise required or favoured holdings of own-government debt): a legal audit is feasible, and the
measures point both ways.**
- Measures confirmed at primary sources:
  - US eSLR final rule: 25 Nov 2025, effective 1 Apr 2026. It replaces the 2% buffer with 50% of the Method 1 surcharge, with a
    1% cap for depository institutions. It eases a constraint; it requires no holdings. In a speech posted by the BIS (given by a
    Fed Governor, 1 Oct 2026), seven of the eight US GSIBs adopted it early.
  - GENIUS Act (Public Law 119-27, 18 Jul 2025). Section 4(a)(1)(A)(iii) limits Treasury reserve assets to a remaining maturity
    of 93 days or less. The return could not find this clause. The OCC final rule was published 23 Oct 2026 and takes effect
    18 Jan 2027.
  - SEC Treasury clearing: cash trades 31 Dec 2026, repo 30 Jun 2027 (confirmed through Treasury's TBAC charge; the SEC page also
    opens).
  - Japan's ESR came into effect at the end of March 2026. Its effect on JGB holdings is not shown.
  - Solvency II: Directive (EU) 2025/2 and Delegated Regulation (EU) 2026/269 apply from 30 Jan 2027. The Commission aims to
    channel insurers toward the real economy. The return's "rather than sovereign debt" is its own addition.
  - UK: PRA PS1/26 (20 Jan 2026, effective 1 Jan 2027); Pension Schemes Act 2026, Royal Assent 29 Apr 2026.
- Holdings data: Z.1 L.210. Depositories hold USD 1,744.8 billion at end-2025. For property-casualty insurers the return's 432.1 is
  the March 2026 vintage; the 11 Sep 2026 release shows 368.7. Always state the vintage.
- Change to the register: PT5a becomes a coded legal audit plus a holdings read. Calendared with the 10 Dec Z.1 release.

**PT5b (the count of explicit measures rises through 2027): no counter exists.**
- No free tracker counts these measures. IMF iMaPP refused, and its latest vintage is reportedly Sep 2025.
- A test needs a pre-registered coding rule. The return's definitions row usefully separates three choices:
  - stock against flow;
  - enactment against effective date;
  - one statute against several implementing rules.
- The two comment-close dates for the GENIUS rules (19 Oct and 30 Nov 2026) are unverified; the Federal Register refused.
- Change to the register: none until a rubric is written.

## Other corrections to the return

- Mis-mapped footnotes:
  - PT4 row 8: 75 should be 77 (SIPRI); 80 is the IMF paper, not CBO.
  - PT5a row 12: 122 should be 123-124 (BCBS).
  - PT5a row 4: 99 should be 100 (FSA).
- TFEMC's survey archive goes back to 2006, not 2018.
- The KDI paper cited for Korean ELS margin calls has an NBFI title; its body could not be read.

## Rows used anywhere in the project

None directly. Every figure the register uses was re-derived from the issuer, as listed above.
