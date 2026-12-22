# Velocity bracket refreshed to 2026Q3 (numbers and sources only)

Built 18 Dec 2026; corrected 22 Dec 2026 after an internal review (section 8). Every ratio below is Singh's global pledged pool in the numerator ($13trn, fixed, Jan 2026) over the stated denominator. "Singh estimates" about 2.0; the figures here are this project's recomputation, not his.

## 1. Formulas as the documents state them

Numerator in both readings: **N = $13trn**, Singh's round figure from his Risk.net piece of 12 Jan 2026 (N3 line 82; N3R line 7). It is a single fixed number. It is NOT a bank permitted-to-repledge sum and it has no quarterly series.

Reading A (securities only):
- Velocity = N / (S + L), S = Form PF securities posted as collateral (`FPF-COLLATERALTYPE_SECURITIES_COLLATERAL_SUM`), L = real-money / securities-lending leg = $1.6trn.
- Sources: CORRECTIONS.md:834-835; N3 line 209 (banner) and line 134 (`13/(4.92+1.5)`); N3v4 line 86; J4, `_research/2026-10-13-Grok-Wave-Reviews-Return.md:238`.

Reading B (bracket, "most of the bracket is source"):
- Hedge-fund source HF = S + p x (C + O), with p = (C + O - W) / (C + O), so HF = S + C + O - W. C = cash-like bucket (`..._CASH_COLLATERAL_SUM`), O = other (`..._OTHER_COLLATERAL_SUM`), W = downward wedge = $0.88trn = FICC GSD initial margin $78bn + $300bn CCP ceiling + $500bn PB cash allowance (N3 lines 226-230; the "bucket" there is C + O, per the 11 Sep clarification at line 229-230, not C alone).
- Velocity = N / (HF + L), L = $1.6trn (1.46 at Q1) or $2.7trn (1.30 at Q1). Sources: N3 lines 232-234 (and 190 for the two L values); CORRECTIONS.md:835; N3v4 lines 91-99; J4 line 238.
- L is the ISLA/DataLend real-money on-loan leg: EUR 3.9trn on loan x 61% real-money x 1.1498 = $2.74trn full (N3 lines 175-186), $1.6trn after a dealer-share haircut (N3 line 232). The $1.6trn itself is a rounded figure; the haircut share is not written out as a formula in the documents.
- Repo borrowing ($3.24trn) vs C ($2.92trn) is the argument for B (N3 lines 219-222), and the argument C-135 says does not follow. It is not an input to the velocity arithmetic; it is carried below for reference only.

## 2. Inputs by quarter ($trn unless stated)

| Input | Source / mnemonic | 2026Q1 | 2026Q2 | 2026Q3 |
|---|---|---:|---:|---:|
| N, pledged pool | Singh, Risk.net 12 Jan 2026 (round) | 13 | 13 | 13 (no later figure; carried, not updated; MISSING for Q2/Q3, latest 12 Jan 2026) |
| S, securities posted | OFR `FPF-COLLATERALTYPE_SECURITIES_COLLATERAL_SUM` | 4.962 | 5.639 | 5.487 |
| C, cash-like posted | OFR `FPF-COLLATERALTYPE_CASH_COLLATERAL_SUM` | 2.940 | 3.138 | 3.007 |
| O, other posted | OFR `FPF-COLLATERALTYPE_OTHER_COLLATERAL_SUM` | 0.370 | 0.405 | 0.422 |
| S + C + O (all collateral) | derived | 8.272 | 9.182 | 8.916 |
| Repo borrowing | OFR `FPF-BORROW_REPO_SUM` | 3.249 | 3.382 | 3.246 |
| Prime-broker borrowing | OFR `FPF-BORROW_PRIMEBROKER_SUM` | 3.241 | 3.689 | 3.637 |
| Other secured borrowing | OFR `FPF-BORROW_OTHERSECURED_SUM` | 0.785 | 0.886 | 0.885 |
| OCR, all (percent) | OFR `FPF-OCRATEALL_PERCENT` | 13.7 | 15.4 | 14.8 |
| L, lending leg, ISLA-based | ISLA page, as of 31 Mar 2026 (series.tsv rows 89-93, 129-130) | 1.6 (full 2.7) | MISSING | MISSING |
| W, wedge: FICC GSD IM $78bn | N3 line 227; not in data/series.tsv; FIA tracker excludes FICC (series.tsv line 45) | 0.078 | MISSING | MISSING |
| W, wedge: CCP ceiling $0.300trn and PB cash allowance $0.500trn | ISDA YE2025 and a stated allowance (N3 lines 227-229); assumptions, not measured | 0.300 / 0.500 | MISSING | MISSING |
| Bank repledged / permitted, five banks ($bn) | CALENDAR.tsv line 48 (30 Jun 4,849.6 / 5,990.3; 30 Sep 4,724.6 / 5,827.0) | not an input | not an input | not an input |

OFR values were read from the API on 18 Dec 2026 (series last_update 2026-12-09). The three Form PF dates cover 31 Mar, 30 Jun and 30 Sep 2026.

## 3. Readings (numerator $13trn in every cell)

Denominators shown; rounding to three places.

| Reading | Denominator | 2026Q1 | 2026Q2 | 2026Q3 |
|---|---|---:|---:|---:|
| A, L = 1.6 | S + 1.6 | 6.562 -> 1.981 | 7.239 -> 1.796 | 7.087 -> 1.834 |
| A, L = 2.7 | S + 2.7 | 7.662 -> 1.697 | 8.339 -> 1.559 | 8.187 -> 1.588 |
| B, L = 1.6, W = 0.88 held at its Q1 value | S + C + O - 0.88 + 1.6 | 8.992 -> 1.446 | 9.902 -> 1.313 | 9.636 -> 1.349 |
| B, L = 2.7, W = 0.88 held at its Q1 value | S + C + O - 0.88 + 2.7 | 10.092 -> 1.288 | 11.002 -> 1.182 | 10.736 -> 1.211 |
| Implied bracket position p | (C + O - 0.88)/(C + O) | 0.734 | 0.752 | 0.743 |

In Reading B at Q2 and Q3, L and W are held at their Q1 values because no later value exists (both MISSING above). That is a stated carry, not a measurement. Reading A at Q2 and Q3 also holds L at 1.6 (and 2.7).

Sensitivity of Q3 to the two carried inputs, each on its own: each $0.1trn added to L lowers B by about 0.014 and A by about 0.026; each $0.1trn of W lowers HF by $0.1trn and raises B by about 0.014.

## 4. Q1 reproduction

| Figure | Documented | Reproduced | Denominator |
|---|---:|---:|---|
| A, L = 1.6 | about 1.98 (CORRECTIONS.md:834; J4 line 238, S = 4.956) | 1.981 with S = 4.962 (API now); 1.993 with S = 4.924 (series.tsv, 11 Sep vintage) | S + 1.6 = 6.562 (4.962 + 1.6) |
| B, L = 1.6 | 1.46 (N3 line 232) | 1.446 (API now); 1.455 on the 11 Sep vintage | HF + 1.6 = 8.992 (now) |
| B, L = 2.7 | 1.30 (N3 line 232) | 1.288 (API now); 1.295 on the 11 Sep vintage | HF + 2.7 = 10.092 (now) |

All within rounding of the documented values (A to 0.013, B to 0.014).

## 5. What changed since Q1

- OFR has revised the Q1 figures since the documents were written: securities 4.924 (11 Sep pull, series.tsv line 208), 4.956 (J4, 13 Oct), 4.962 (now); cash-like 2.921, 2.940, 2.940; Q2 securities 5.627 in series.tsv (lines 487, 607) and 5.639 now; Q2 cash-like 3.137 -> 3.138.
- S: +0.677 (Q1 to Q2), -0.152 (Q2 to Q3); Q3 is +0.525 on Q1.
- C: +0.198, then -0.131; O: +0.035, then +0.017.
- S + C + O: 8.272 -> 9.182 -> 8.916.
- Repo borrowing: 3.249 -> 3.382 -> 3.246; Q3 sits at Q1's level while S is up 0.525. Prime-broker borrowing 3.241 -> 3.689 -> 3.637.
- Repo borrowing against C: 1.105 (Q1), 1.078 (Q2), 1.079 (Q3).
- Reading A (L = 1.6): 1.981 -> 1.796 -> 1.834. Reading B (L = 1.6): 1.446 -> 1.313 -> 1.349. B (L = 2.7) at Q3 is 1.211, below the 1.30 documented low end.
- Not refreshed: N ($13trn, Jan 2026), L (ISLA, 31 Mar 2026; the ISLA page still states "as of 31 March 2026" on 18 Dec, archived), W components.
- Bank census (CALENDAR.tsv line 48): five-bank repledged / permitted 4,724.6 / 5,827.0 = 81.1% at 30 Sep, from 4,849.6 / 5,990.3 = 81.0% at 30 Jun. It is not an input to either reading.

## 6. Where this differs from the brief

- The numerator in the documents is Singh's fixed $13trn pool, not bank permitted-to-repledge collateral. The bank census is not in the formula.
- Reading B is not "cash-like bucket" arithmetic alone: it uses the whole bracket C + O less a $0.88trn wedge, and the lending leg takes two values (1.6 and 2.7).
- The $1.6trn lending leg is an ISLA-based figure at 31 Mar 2026 with no later value available.

## 7. Files

- Raw API responses: `data/vintages/ofr_hf/ofr_hf_<MNEMONIC>_2026-12-18.json` (seven files, full history).
- ISLA page: read on 18 Dec, but no copy was kept (a third-party page is not republished here), so the "as of 31 March 2026" reading rests on this note alone.


## Outside check (18 Dec)

Muse Spark 1.3 (orchestrator_muse, 108 s, 8 fetches, fence clean) re-read all 21 OFR inputs from the API (all match), recomputed every reading (no difference above 0.005) and found none of five method objections survived (series choice, double counting, carried inputs, dates, scope of the $13trn). It found Singh's Risk.net piece of 12 Jan 2026; the supervisor re-fetched it and read both quoted lines there: the "$13 trillion market" and velocity "near 2.0 for the past decade". Not checked by Muse: the 11 Sep vintage reproduction and the N3/J4 line references (outside its staged file).

## 8. Correction and reading notes (22 Dec 2026)

- **Bank of America at 30 Sep 2026 is in `data/series.tsv`** (read 8 Nov: about 1,300 permitted, 1,200 repledged, both rounded by the
  bank). Section 5 uses the five unrounded banks. With Bank of America the re-use share is 83.1%, against 83.2% at 30 June.
- **The width comes from two choices, not one:** how the cash-like bucket is treated, and whether the lending leg is 1.6 or 2.7.
  Securities only gives 1.83 with the smaller leg and 1.59 with the larger. No 30 September reading reaches 2.0; that would need a
  lending leg of about $1.0trn.
- **Assumptions, not data:** the $1.6trn leg is a haircut on the ISLA-based $2.7trn with no written formula, and the $0.88trn
  deduction is this project's allowance.
- **Evidence against the securities-only end:** OFR's note says cash collateral includes Treasury and agency securities, and Singh's
  2017 hedge-fund source ($2.2trn) is above Form PF's securities line for that year ($1.824trn). He seems to count part of the bucket.
- **Coverage:** only qualifying hedge funds file these lines, so sources are understated by an unknown amount.
