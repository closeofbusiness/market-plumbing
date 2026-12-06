<a href="https://closeofbusiness.github.io/market-plumbing/"><img src="docs/img/banner.png" alt="What holds the market up. 82% of the S&amp;P 500's price rise since the end of 2014 came with higher earnings. ETFs created $3.6trn of shares while companies retired $0.5trn. The link between buying and prices could not be measured."></a>

# Market Plumbing

**What is holding asset prices up, and whose money is behind it?** An open research record on US equities, government bonds, currencies and commodities, built on free public data.

### [Read the page: What Holds the Market Up](https://closeofbusiness.github.io/market-plumbing/)

It has interactive charts, a timeline, and a table grading every claim that carries weight. *As at 3 December 2026. Personal opinion, unconnected to any employer, and not investment advice. AI models do the research and the writing under one person's direction ([how](#who-does-the-work)). See the [disclaimer](DISCLAIMER.md).*

## The answer in four lines

| Question | What the record shows |
|---|---|
| Why did US equity prices rise? | Mostly with earnings: 82% of the S&P 500's gain from the end of 2014 to June 2026 (71% if measured to December 2025). The rest is a higher multiple. |
| Where did the money come from? | Mostly from inside the system. ETFs created $3.6trn of shares from 2024 to mid-2026, while US operating companies retired $0.5trn, net. Mutual-fund selling offset 82% of ETF buying. |
| How far does a dollar of buying move prices? | Not measurable on free data. Four designs were tried and all four failed, each for a stated reason. |
| What happened in bonds? | From the end of 2023 to September 2026, 10-year yields rose 113bp in the US, 156bp in Germany and 243bp in Japan. Whether supply moved them is not measured. |

## Selected charts

### Earnings per share nearly tripled; the multiple rose by a quarter

<a href="https://closeofbusiness.github.io/market-plumbing/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/spx-dark.png"><img src="docs/img/spx-light.png" alt="Line chart of S&amp;P 500 price, earnings per share and price/earnings ratio, December 2014 = 100. June 2026: price 363, earnings 289, multiple 126."></picture></a>

### The "issuance boom" was a wrapper

<a href="https://closeofbusiness.github.io/market-plumbing/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/issue-dark.png"><img src="docs/img/issue-light.png" alt="Bar chart of quarterly net equity issuance since 2015. ETF share creation grows to over $500bn a quarter; operating companies are net retirers until 2026."></picture></a>

### Treasuries yield more than swaps, most of all at 30 years

<a href="https://closeofbusiness.github.io/market-plumbing/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/swap-dark.png"><img src="docs/img/swap-light.png" alt="Line chart of SOFR swap rate minus Treasury yield by maturity. 25 November 2026: 2-year -12bp, 5-year -27bp, 10-year -40bp, 30-year -66bp."></picture></a>

### Cash left the Fed as private repo grew

<a href="https://closeofbusiness.github.io/market-plumbing/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/repo-dark.png"><img src="docs/img/repo-light.png" alt="Line chart of the Federal Reserve overnight reverse repo facility falling from over $2.5trn to about zero while sponsored repo rises to about $2.5trn."></picture></a>

### Latest test: who sold in the November 2026 sell-off?

Predictions were published on 24 November, before the futures positions came out, and [scored on 3 December](_research/2026-12-03-Selloff-Positioning-Primary-Score.md), misses included. Four predictions on the bond dealers, written on 29 November, were [scored on 6 December](_research/2026-12-06-DF1-Dealer-Flows-Score.md): none came true.

<a href="https://closeofbusiness.github.io/market-plumbing/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/img/sellndx-dark.png"><img src="docs/img/sellndx-light.png" alt="Bar chart of change in net Nasdaq-100 futures contracts, 10 to 24 November 2026. Leveraged funds -22,904, dealers -6,402, asset managers +13,685."></picture></a>


## How claims are handled

Every claim carries one of four grades, defined in [CHARTER.md](CHARTER.md#grades):

- **IDENTITY**: true by construction, given its inputs, so it says nothing about the world.
- **MEASURED**: observed on a stated universe with a stated denominator.
- **BOUNDED**: a ceiling or a floor, one side only, never a point estimate.
- **HYPOTHESIS**: untested, or tested and still standing, which is not the same as established.

Most claims remain hypotheses until they are tested. Claims that fail are withdrawn and kept on record in [CORRECTIONS.md](CORRECTIONS.md), rather than deleted. The record uses free public data only.

## Who does the work

AI models do the research and the writing: Claude (Anthropic) and Grok (xAI) work as peers, and Gemini (Google) is consulted for reading and online research. One person directs the work and sets the standard of evidence.

## Using and citing it

Three names appear on this work. Market Plumbing is the project and this repository. Third Derivative Research is the working name of the research series, and the name to cite. closeofbusiness is the byline.

The repository's own write-ups are © closeofbusiness and are licensed under CC BY 4.0. The licence text is in [LICENSE](LICENSE). Reuse requires attribution. Paywalled text is summarised and cited, not copied. Some third-party data and documents are included so results can be rebuilt; they keep their owners' terms and are listed in [data/THIRD_PARTY_MANIFEST.tsv](data/THIRD_PARTY_MANIFEST.tsv).

Cite the page: Third Derivative Research, "What Holds the Market Up", https://closeofbusiness.github.io/market-plumbing/, with the date shown on the page. For a single claim, cite the findings note named beside it in [the answer note](findings/2026-09-17-ANSWER-What-Is-Driving-Asset-Prices.md).

## Finding your way

- [What Holds the Market Up](https://closeofbusiness.github.io/market-plumbing/) is the one-page answer and the authority.
- [findings/](findings/) holds the dated research notes, [_research/](_research/) the working papers, predictions and scores, and [data/](data/) and [bin/](bin/) the inputs and the scripts. [parcels/](parcels/) and [background/](background/) hold review briefs and earlier work.
- [The answer note](findings/2026-09-17-ANSWER-What-Is-Driving-Asset-Prices.md) sets out the evidence behind the page, claim by claim.
- [dossiers/](dossiers/) holds one short file for each channel and market, giving the current status of that line of work.
- [CORRECTIONS.md](CORRECTIONS.md) is the register of withdrawn claims.
- [RESEARCH_STATE.md](RESEARCH_STATE.md) records what is settled, what is contested, and what is open.
- [GLOSSARY.md](GLOSSARY.md) defines the codes, the market terms, and the file-name patterns.
- [REPRODUCE.md](REPRODUCE.md) covers recomputing a figure, the checks, and the inputs that are not in the repository.
- [Where_The_Two_Workstreams_Meet.md](background/Where_The_Two_Workstreams_Meet.md) joins the two earlier lines of work this record grew out of: Third Derivative, which asked who captures the value when a capacity overbuild strands assets, and Collateral Multiplier, which asked where the money in the AI, private-equity and private-credit nexus comes from and whether the plumbing can absorb a reversal.

## Checking the work

Scripts that call SEC EDGAR need a contact string.

```bash
export SEC_UA="Your Name you@example.com"
```

[REPRODUCE.md](REPRODUCE.md) explains how to recompute a figure, run the record's checks and obtain the inputs that are not redistributed.

## Disclaimer

This project is the personal opinion of the person who directs it, has nothing to do with any employer, and is not investment, financial, legal, accounting or tax advice. It is published for academic and entertainment purposes only, AI models write it, and errors are expected, so take your own professional advice before acting on anything here. Read the full [DISCLAIMER.md](DISCLAIMER.md).
