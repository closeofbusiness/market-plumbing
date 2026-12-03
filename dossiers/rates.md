# Rates — US Treasuries, JGBs, euro-area government bonds

## Hypothesis

The same three questions apply. First the price: carry, roll, the expected path of policy and inflation, versus term premium. Then who bought, against net supply, after wrappers. Then each channel, including fiscal supply, QT/QE, and cross-currency basis regimes.

## Status

**US 10-year: first pass done and reviewed (R1, R2, 27 Sep 2026). JGBs and euro-area bonds: first pass done and reviewed (R3, [`2026-09-27-R3-JGB-And-Euro-Area-Bonds.md`](../findings/2026-09-27-R3-JGB-And-Euro-Area-Bonds.md)).** R3, as corrected after the R3R review (C-126 to C-128): the 10-year JGB rose 243bp, of which breakeven inflation 82-97bp (a third to two-fifths, depending on the inflation-indexed issue used); the Bund rose 156bp, mostly real over the window (real in 2024–25, measured 8 Oct from the Bundesbank's files; C-127 update), but market breakevens from inflation-linked Bunds say inflation compensation did about half or more of 2026's rise; the term premium is not measured for either. Banks and public pensions absorbed the BoJ's net reduction; banks and foreign investors absorbed the Eurosystem's (HYPOTHESIS as a cause of the yield moves). At constant yields Japan's public took 11–25% more fixed-coupon JGB rate risk, depending on the measure (16–25% on the method used for the US figure) from end-2023 or Oct 2024 to Aug 2026 (8 Oct follow-up in the R3 note; the upper end rests on an estimated start stock). The price side is decomposed in [`2026-09-27-R1-Treasury-10y-Decomposition.md`](../findings/2026-09-27-R1-Treasury-10y-Decomposition.md). Both were corrected on 27 Sep after outside review (C-122 to C-125). Real yields did almost all of the 10-year's rise; after February 2026 the front end led. Models and surveys agree that expected short rates for the next four years fell over 2024–26 and disagree about years 5 to 10, so the split between term premium and expected rates is not settled on free data (HYPOTHESIS). Duration supply against buyers is measured in [`2026-09-27-R2-Treasury-Duration-Supply-And-Holders.md`](../findings/2026-09-27-R2-Treasury-Duration-Supply-And-Holders.md): the public absorbed about 36% more 10-year equivalents at constant prices, though per face dollar the debt did not get longer. Treasury issuance supplied most of it, and the Fed's share is 4%, and at most about 13% (a ceiling, C-123). Which buyers took the duration is HYPOTHESIS; the household row of the buyer table is likely to be largely offshore hedge funds that TIC misses (C-124). Do not treat Treasury holdings or Fed purchases as a yield result.

## Evidence

What exists is measurement, not the decomposition:

- Treasury net issuance in the monitor is about **$1,930bn** for 2025, with a 2026:Q1 fragment in the note on that row. Source: Z.1, key `treasury_net_issuance_bn`.
- Fed purchases and money-fund sales in 2026 are in the official-plumbing dossier.
- Foreign official, Japan, and China holdings through July 2026 are in the TIC note. They move. The source does not say they caused a curve move.
- A synthesis of who buys Treasuries exists: [`2026-09-11-Who-Buys-Treasuries-Synthesis.md`](../findings/2026-09-11-Who-Buys-Treasuries-Synthesis.md). Bill supply versus shadow money is an earlier test ([`2026-08-22-D1-Bill-Supply-vs-Shadow-Money.md`](../findings/2026-08-22-D1-Bill-Supply-vs-Shadow-Money.md)): bill supply does not, on that test, shrink private shadow money. That is not a term-premium result.
- Dealer and sponsored-repo stocks are large and are collateral and clearing facts. FICC sponsored total was about **$2.3trn** on 20 August 2026, down from the year-end 2025 reading cited on the calendar. Whether that is migration out of sponsored clearing is an open calendar question, not a curve attribution.

**Not in the source, stated in the programme brief:** a net-supply identity for JGBs and for euro-area government bonds (R3 and its 8 Oct follow-up now measure holders by sector and, for JGBs, duration supply; read the R3 note for what is tied); a carry/roll/term-premium split for JGBs and euro-area bonds (the US 10-year now has one, R1; R3 does not measure the term premium); a cross-currency basis regime used as a cause of yields.

## What would change the conclusion

Running step 1 of the update cycle on a stated window for each market, with bands, and only then placing official, dealer, and foreign demand on the same denominator.

## Data used

Z.1 Treasury flows, FiscalData bill supply, TIC Table 5, SOMA, FICC and primary-dealer repo. The monitor extract does not yet carry the R3 series (`data/r3_rates/`, and the `jp_public_10yeq_fixed_trn` and `de_linker2033_*` keys in `data/series.tsv`).

**Flows map, 12 Oct 2026 (E-021):** who absorbs sovereign supply now, the funding behind it, and the free series to measure change: `2026-10-12-E021-Where-The-Money-Comes-From-Rates-FX-Commodities.md` (raw: `_research/2026-10-12-E021-rates-inhouse-return.md`).
