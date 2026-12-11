# D1 / D2 / D3 series refresh: 23 Aug 2026 vintage against 11 Dec 2026 vintage

*Draft for the supervisor to check and land. Offline comparison of `data/series.tsv` (rows with `pulled_at` beginning 2026-08-23 and 2026-12-11) and `data/history/*.csv`. No network, no re-pull, no edit to any finding. Regenerate the tables with `python3 bin/d123_refresh.py`; only the blocks between `<!-- GEN:... -->` markers are regenerated, the verdict tables in section 4 are hand-written from them.*

## 0. What the brief got right and what it did not

- A 2026-08-23 vintage exists: 54 rows, 54 distinct keys (all pulled 12:42Z to 18:51Z that day).
- A 2026-12-11 vintage exists: 75 rows, 65 distinct keys, in three pulls (07:15Z, 07:19Z, 19:41Z). I took the latest row per key. Ten keys appear twice (the company cash keys, with an identical second pull, except NVIDIA marketable securities, which changed; see 2.2).
- The "Jun-2023-base" and "YE2021-base" deltas are not defined in `RESEARCH_STATE.md` or `CORRECTIONS.md` as formulas. They are defined by the printed tables: D1 section 3 (Jun-23 column, `findings/2026-08-22-D1-Bill-Supply-vs-Shadow-Money.md:61-79`) and D1 section 2 / D3 sections 8-9 (YE2021 column). `CORRECTIONS.md:487` and D1:121-122 give the only prose statement ("Always state the base date"). I recovered the rule empirically and it reproduces every printed base (section 3): base = the last observation dated inside the base month (June 2023 or December 2021) in `data/history/<key>.csv`; latest = the key's value in the vintage; delta = latest minus base. **The base values are not in `data/series.tsv`** (it holds only recent observations); they come from `data/history/`. So the script uses both files, not `series.tsv` alone.
- The August-vintage reproduction matches the printed numbers (section 3.1 and 3.2), with one exception: Treasury General Account (391 to 954, D1:78) has no key in either file and could not be checked.

## 1. Result in brief

- Vintage diff, denominators stated: 46 of 54 August keys have a later period in December (0 stale); 8 of 54 August keys are absent in December (dropped); 19 of 65 December keys are new relative to the 23 Aug vintage (all but one were first pulled between 24 Aug and 27 Sep, i.e. new since 23 Aug, not new to the file).
- **One sentence no longer holds as written**: D1:121-122, "measured from YE2021 it shows -$0.4trn". Uninsured deposits at 2026Q3 are $8,855.8bn, $51.8bn *above* YE2021 ($8,804.0bn). The related base-date caution at `CORRECTIONS.md:487` ("the 2021->2026 change is negative") also no longer holds. The June-2023 base now shows +$1.53trn, not +$1.04trn.
- **A second sentence stops holding as written**: D3:188-190, the collateral-minus-borrowing residual "grew +55%, roughly with gross assets". At 2026Q2 it is +95% against gross assets +67%.
- The headline verdicts survive: bills up, ON RRP still about zero, MMFs rotated out of Fed repo, every private component still higher than at Jun-2023, hedge-fund collateral roughly doubled since YE2021.
- **2026Q1 hedge-fund values were restated** in `data/history/` after the August pull (for example QHF net assets 4,918 printed, 4,994 now; collateral posted 8,211 printed, 8,265 now). Q1-to-Q2 changes in the vintage-diff CSV therefore mix a new quarter with a revision of the old one; section 3.3 separates them.
- Not refreshable from these files: reserve balances, foreign-official RRP, retail MMF (H.6), FICC GSD volumes, ACTRIX, Treasury General Account (the Dec pull did not include them; `data/history` ends 2026-08-19 / 2026-07-06 / 2026-07). Everything from Z.1 (D3 sections 1-4, D2 section 2.1) is outside `series.tsv`.

## 2. Vintage diff (task 1)

Full table: `data/d123_refresh/vintage_diff_20260823_20261211.csv` (73 rows = 54 + 19; columns include the revision of the August period as it stands in `data/history/` and a flags column).

### 2.1 Table

<!-- GEN:vintage -->
Keys in the 2026-08-23 vintage: 54. Keys in the 2026-12-11 vintage (latest pull per key): 65. Matched (in both): 46 of 54 August keys; of those, 46 have a later period and 0 are stale (Dec period not later than Aug period). Dropped (in Aug, absent in Dec): 8 of 54. New (in Dec, not in the Aug-23 vintage): 19 of 65.

| key | unit | Aug period | Aug value | Dec period | Dec value | change | % change | status | flags |
|---|---|---|---:|---|---:|---:|---:|---|---|
| abcp_outstanding_bn | $bn | 2026-08-19 | 488.4 | 2026-12-09 | 509.3 | +20.9 | +4.3% | updated | SOURCE_STRING_CHANGED |
| alphabet_cash_equivalents_bn | $bn | 2026-06-30 | 55.9 | 2026-09-30 | 56.3 | +0.4 | +0.7% | updated | 2_dec_pulls_identical |
| alphabet_marketable_securities_current_bn | $bn | 2026-06-30 | 186.6 | 2026-09-30 | 208.8 | +22.2 | +11.9% | updated | 2_dec_pulls_identical |
| amazon_cash_equivalents_bn | $bn | 2026-06-30 | 78.2 | 2026-09-30 | 55.8 | -22.4 | -28.6% | updated | 2_dec_pulls_identical |
| amazon_marketable_securities_current_bn | $bn | 2026-06-30 | 44.8 | 2026-09-30 | 58.4 | +13.6 | +30.4% | updated | 2_dec_pulls_identical |
| bills_outstanding_total_bn | $bn | 2026-07-31 | 6,988.9 | 2026-11-30 | 7,608.6 | +619.7 | +8.9% | updated |  |
| ccp_im_required_15ccp_fia_bn | $bn | 2026-03-31 | 1,071.0 | 2026-06-30 | 1,063.6 | -7.4 | -0.7% | updated |  |
| cp_total_bn | $bn | 2026-08-19 | 1,441.2 | 2026-12-09 | 1,479.7 | +38.5 | +2.7% | updated | SOURCE_STRING_CHANGED |
| fed_on_rrp_bn | $bn | 2026-08-21 | 0.2 | 2026-12-10 | 2.6 | +2.4 | +1200.0% | updated | SOURCE_STRING_CHANGED |
| fed_soma_tbills_bn | $bn | 2026-08-19 | 537.8 | 2026-12-09 | 594.7 | +56.9 | +10.6% | updated | SOURCE_STRING_CHANGED |
| ficc_sponsored_dvp_bn | $bn | 2026-08-20 | 1,556.5 | 2026-12-08 | 1,787.7 | +231.2 | +14.9% | updated | SOURCE_STRING_CHANGED |
| ficc_sponsored_gc_bn | $bn | 2026-08-20 | 739.1 | 2026-12-08 | 860.1 | +121 | +16.4% | updated | SOURCE_STRING_CHANGED |
| ficc_sponsored_repo_bn | $bn | 2026-08-20 | 1,030.8 | 2026-12-08 | 1,201.0 | +170.2 | +16.5% | updated | SOURCE_STRING_CHANGED |
| ficc_sponsored_reverse_repo_bn | $bn | 2026-08-20 | 1,264.8 | 2026-12-08 | 1,446.7 | +181.9 | +14.4% | updated | SOURCE_STRING_CHANGED |
| ficc_sponsored_total_bn | $bn | 2026-08-20 | 2,295.6 | 2026-12-08 | 2,647.8 | +352.2 | +15.3% | updated | SOURCE_STRING_CHANGED |
| financial_cp_bn | $bn | 2026-08-19 | 623.0 | 2026-12-09 | 605.5 | -17.5 | -2.8% | updated | SOURCE_STRING_CHANGED |
| hf_collateral_posted_cashlike_bn | $bn | 2026-03-31 | 2,921.0 | 2026-06-30 | 3,137.0 | +216 | +7.4% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_collateral_posted_other_bn | $bn | 2026-03-31 | 366.0 | 2026-06-30 | 404.0 | +38 | +10.4% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_collateral_posted_securities_bn | $bn | 2026-03-31 | 4,924.0 | 2026-06-30 | 5,627.0 | +703 | +14.3% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_long_treasury_exposure_bn | $bn | 2026-03-31 | 2,348.0 | 2026-06-30 | 2,362.0 | +14 | +0.6% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_other_secured_borrowing_bn | $bn | 2026-03-31 | 781.0 | 2026-06-30 | 882.0 | +101 | +12.9% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_prime_brokerage_borrowing_bn | $bn | 2026-03-31 | 3,221.0 | 2026-06-30 | 3,688.0 | +467 | +14.5% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_qhf_gross_assets_bn | $bn | 2026-03-31 | 12,626.0 | 2026-06-30 | 13,863.0 | +1,237 | +9.8% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_qhf_net_assets_bn | $bn | 2026-03-31 | 4,918.0 | 2026-06-30 | 5,511.0 | +593 | +12.1% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_repo_borrowing_bn | $bn | 2026-03-31 | 3,243.0 | 2026-06-30 | 3,382.0 | +139 | +4.3% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_reverse_repo_exposure_bn | $bn | 2026-03-31 | 1,399.0 | 2026-06-30 | 1,320.0 | -79 | -5.6% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_short_treasury_exposure_bn | $bn | 2026-03-31 | 1,567.0 | 2026-06-30 | 1,498.0 | -69 | -4.4% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| hf_unencumbered_cash_bn | $bn | 2026-03-31 | 702.3 | 2026-06-30 | 685.0 | -17.3 | -2.5% | updated | AUG_PERIOD_RESTATED_IN_HISTORY |
| large_time_deposits_bn | $bn | 2026-07-01 | 2,537.6 | 2026-10-01 | 2,617.5 | +79.9 | +3.1% | updated | SOURCE_STRING_CHANGED;AUG_PERIOD_RESTATED_IN_HISTORY |
| meta_cash_equivalents_bn | $bn | 2026-06-30 | 15.5 | 2026-09-30 | 11.2 | -4.3 | -27.7% | updated | 2_dec_pulls_identical |
| meta_marketable_securities_current_bn | $bn | 2026-06-30 | 74.8 | 2026-09-30 | 71.2 | -3.6 | -4.8% | updated | 2_dec_pulls_identical |
| microsoft_cash_equivalents_bn | $bn | 2026-06-30 | 20.9 | 2026-09-30 | 20.3 | -0.6 | -2.9% | updated | 2_dec_pulls_identical |
| mmf_agency_repo_bn | $bn | 2026-07-31 | 957.6 | 2026-10-31 | 942.6 | -15 | -1.6% | updated |  |
| mmf_agency_securities_bn | $bn | 2026-07-31 | 1,214.8 | 2026-10-31 | 1,236.6 | +21.8 | +1.8% | updated |  |
| mmf_bank_related_assets_bn | $bn | 2026-07-31 | 467.4 | 2026-10-31 | 484.2 | +16.8 | +3.6% | updated |  |
| mmf_other_assets_bn | $bn | 2026-07-31 | 352.0 | 2026-10-31 | 342.7 | -9.3 | -2.6% | updated |  |
| mmf_repo_ficc_cleared_bn | $bn | 2026-07-31 | 1,075.9 | 2026-10-31 | 1,081.7 | +5.8 | +0.5% | updated |  |
| mmf_repo_other_collateral_bn | $bn | 2026-07-31 | 169.5 | 2026-10-31 | 159.0 | -10.5 | -6.2% | updated |  |
| mmf_repo_with_fed_bn | $bn | 2026-06-30 | 6.8 | 2026-09-30 | 6.1 | -0.7 | -10.3% | updated |  |
| mmf_total_investments_bn | $bn | 2026-07-31 | 8,411.9 | 2026-10-31 | 8,473.4 | +61.5 | +0.7% | updated |  |
| mmf_treasuries_bn | $bn | 2026-07-31 | 3,452.6 | 2026-10-31 | 3,620.5 | +167.9 | +4.9% | updated |  |
| mmf_treasury_repo_bn | $bn | 2026-07-31 | 1,798.1 | 2026-10-31 | 1,687.7 | -110.4 | -6.1% | updated |  |
| nvidia_cash_equivalents_bn | $bn | 2026-04-26 | 13.2 | 2026-10-25 | 29.1 | +15.9 | +120.5% | updated | 2_dec_pulls_identical |
| nvidia_marketable_securities_current_bn | $bn | 2025-10-26 | 49.1 | 2026-10-25 | 24.4 | -24.7 | -50.3% | updated | SOURCE_STRING_CHANGED;2_dec_pulls_DIFFER |
| oracle_cash_equivalents_bn | $bn | 2026-05-31 | 31.3 | 2026-08-31 | 36.4 | +5.1 | +16.3% | updated | 2_dec_pulls_identical |
| uninsured_deposits_all_insts_bn | $bn | 2026-03-31 | 8,373.0 | 2026-09-30 | 8,855.8 | +482.8 | +5.8% | updated |  |
| actrix_direct_cleared_repo_adv_trn | $trn ADV | 2026-06 | 4.0 |  |  |  |  | dropped |  |
| actrix_sponsored_cleared_repo_adv_trn | $trn ADV | 2026-06 | 2.5 |  |  |  |  | dropped |  |
| actrix_total_cleared_repo_adv_trn | $trn ADV | 2026-06 | 6.5 |  |  |  |  | dropped |  |
| ficc_gsd_monthly_net_obligations_trn | $trn/month | 2026-07 | 85.0 |  |  |  |  | dropped |  |
| ficc_gsd_monthly_value_compared_trn | $trn/month | 2026-07 | 258.0 |  |  |  |  | dropped |  |
| foreign_official_rrp_bn | $bn | 2026-08-19 | 373.4 |  |  |  |  | dropped |  |
| reserve_balances_bn | $bn | 2026-08-19 | 2,935.3 |  |  |  |  | dropped |  |
| retail_mmf_h6_bn | $bn | 2026-07-06 | 3,017.8 |  |  |  |  | dropped |  |
| bgcr_pct | % |  |  | 2026-12-09 | 3.9 |  |  | new | first_pulled_2026-09-27 |
| finra_free_credit_cash_bn | $bn |  |  | 2026-11 | 214.4 |  |  | new | first_pulled_2026-08-24 |
| finra_free_credit_margin_bn | $bn |  |  | 2026-11 | 212.7 |  |  | new | first_pulled_2026-08-24 |
| finra_margin_debit_balances_bn | $bn |  |  | 2026-11 | 1,360.7 |  |  | new | first_pulled_2026-08-24 |
| h8_ci_loans_weekly_bn | $bn |  |  | 2026-11-25 | 3,018.3 |  |  | new | first_pulled_2026-09-27 |
| h8_ndfi_loans_weekly_bn | $bn |  |  | 2026-11-25 | 2,131.6 |  |  | new | first_pulled_2026-09-27 |
| nvidia_marketable_equity_securities_current_bn | $bn |  |  | 2026-10-25 | 44.2 |  |  | new | first_pulled_2026-12-11 |
| pd_ust_repo_out_bn | $bn |  |  | 2026-11-25 | 3,169.3 |  |  | new | first_pulled_2026-08-30 |
| pd_ust_repo_sponsored_bn | $bn |  |  | 2026-08-26 | 364.8 |  |  | new | first_pulled_2026-08-30 |
| pd_ust_repo_triparty_gc_bn | $bn |  |  | 2026-12-02 | 919.5 |  |  | new | first_pulled_2026-08-30 |
| pd_ust_rev_sponsored_dvp_bn | $bn |  |  | 2026-12-02 | 674.8 |  |  | new | first_pulled_2026-08-30 |
| pd_ust_rev_uncleared_bilateral_bn | $bn |  |  | 2026-12-02 | 1,520.5 |  |  | new | first_pulled_2026-08-30 |
| pd_ust_reverse_in_bn | $bn |  |  | 2026-12-02 | 2,917.8 |  |  | new | first_pulled_2026-08-30 |
| sofr_p1_pct | % |  |  | 2026-12-09 | 3.9 |  |  | new | first_pulled_2026-09-27 |
| sofr_p99_pct | % |  |  | 2026-12-09 | 4.0 |  |  | new | first_pulled_2026-09-27 |
| sofr_pct | % |  |  | 2026-12-09 | 3.9 |  |  | new | first_pulled_2026-09-27 |
| sofr_volume_bn | $bn |  |  | 2026-12-09 | 3,255.0 |  |  | new | first_pulled_2026-09-27 |
| stablecoin_total_outstanding_bn | $bn |  |  | 2026-12-11 | 281.0 |  |  | new | first_pulled_2026-08-29 |
| tgcr_pct | % |  |  | 2026-12-09 | 3.9 |  |  | new | first_pulled_2026-09-27 |
<!-- /GEN:vintage -->

### 2.2 Flags to read before using the table

- **Stale (Dec period not later than Aug period): 0 of 46 matched keys.** One *new* key is old in absolute terms: `pd_ust_repo_sponsored_bn` has period 2026-08-26 in the Dec pull (the other five `pd_ust_*` keys run to 2026-11-25 / 2026-12-02), so it stopped updating after 26 Aug.
- **`nvidia_marketable_securities_current_bn` is not like-for-like.** The August value (49.1, period 2025-10-26) is a year old. The first 11 Dec pull (07:19Z) repeated it; the second (19:41Z) switched the XBRL tag from `MarketableSecuritiesCurrent` to `DebtSecuritiesCurrent` and returned 24.4 at 2026-10-25, and added a new key `nvidia_marketable_equity_securities_current_bn` (`EquitySecuritiesFvNi`, 44.2). The -50.3% in the table is a definition change, not a fall. D2's own row label "NVIDIA (Apr/Oct 2026 mix)" (D2:150) was off: the 49.1 was October 2025.
- **Restated Aug periods** (flag `AUG_PERIOD_RESTATED_IN_HISTORY`): all 12 Form PF hedge-fund keys and `large_time_deposits_bn` (13 of 46 matched keys) (2,537.6 printed, 2,530.3 now). Tolerance 0.6bn, because `series.tsv` stores some values rounded to $1bn (uninsured deposits 8,373.0 vs 8,373.5 in history is not flagged).
- **Dropped keys, 8 of 54:** `reserve_balances_bn`, `foreign_official_rrp_bn`, `retail_mmf_h6_bn`, `ficc_gsd_monthly_value_compared_trn`, `ficc_gsd_monthly_net_obligations_trn`, `actrix_total/sponsored/direct_cleared_repo_adv_trn`. The Dec pull simply did not include them; their `data/history` files end in July/August 2026. D1 rows built on them are untestable (section 4).
- **Source strings changed for 12 of the 46 matched keys** (flag `SOURCE_STRING_CHANGED`): ABCP, financial CP and total CP moved from FRED mirrors to the Fed Board CP release (DDP package, series stated as SA); ON RRP and SOMA bills moved from FRED to the NY Fed Markets API; large time deposits moved from FRED `LTDACBM027NBOG` to the Fed H.8 DDP series (NSA, as before); the five FICC sponsored keys only changed the DTCC URL host; NVIDIA marketable securities changed XBRL tag (above). For the CP, ON RRP, SOMA and FICC keys the value at the August period is identical in the current `data/history` (revision column zero), so no break is visible at the overlap; I cannot tell from these files whether the August FRED CP rows were SA or NSA, so a seasonal-adjustment basis change is not excluded for the three CP keys. Large time deposits are the one such key with a visible revision (-7.3bn at 2026-07-01).
- Mixed dates inside one comparison are inherent: the Dec latest periods run from 2026-06-30 (Form PF, FIA) to 2026-12-10 (ON RRP).

## 3. Base-date deltas (task 2)

### 3.1 Jun-2023 base (D1 section 3)

<!-- GEN:jun23 -->
Rule used (reproduces every printed base): base value = the last observation dated inside the base month (June 2023) in `data/history/<key>.csv`; latest = the key's value in the named vintage in `data/series.tsv`; delta = latest minus base, in $bn. Check column compares my recomputation from the AUGUST vintage with the number printed in D1 s.3 (findings/2026-08-22-D1-Bill-Supply-vs-Shadow-Money.md:63-79).

| series | Jun-23 base (history) | printed base | Aug latest (period) | printed latest | Aug delta | printed delta | check | Dec latest (period) | **Dec delta** | Dec delta % of base |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| Bills outstanding | 4,466.7 | 4,467 | 6,988.9 (2026-07-31) | 6,989 | +2,522.2 | +2,522 | base EXACT; latest EXACT; delta EXACT | 7,608.6 (2026-11-30) | **+3,141.9** | +70.3% |
| ON RRP | 2,034.3 | 2,034 | 0.2 (2026-08-21) | 0.2 | -2,034.1 | -2,034 | base EXACT; latest EXACT; delta EXACT | 2.6 (2026-12-10) | **-2,031.7** | -99.9% |
| MMF repo with the Fed | 1,906.0 | 1,906 | 6.8 (2026-06-30) | 7 | -1,899.2 | -1,899 | base EXACT; latest EXACT; delta EXACT | 6.1 (2026-09-30) | **-1,899.9** | -99.7% |
| MMF Treasuries | 1,243.7 | 1,244 | 3,452.6 (2026-07-31) | 3,453 | +2,208.9 | +2,209 | base EXACT; latest EXACT; delta EXACT | 3,620.5 (2026-10-31) | **+2,376.8** | +191.1% |
| MMF total | 5,919.3 | 5,919 | 8,411.9 (2026-07-31) | 8,412 | +2,492.6 | +2,493 | base EXACT; latest EXACT; delta EXACT | 8,473.4 (2026-10-31) | **+2,554.1** | +43.1% |
| MMF Treasury repo, all cpty | 2,613.2 | 2,613 | 1,798.1 (2026-07-31) | 1,798 | -815.1 | -815 | base EXACT; latest EXACT; delta EXACT | 1,687.7 (2026-10-31) | **-925.5** | -35.4% |
| implied Treasury repo non-Fed | 707.2 | 707 | 1,791.3 (2026-06-30,2026-07-31) | 1,791 | +1,084.1 | +1,084 | base EXACT; latest EXACT; delta EXACT | 1,681.6 (2026-09-30,2026-10-31) | **+974.4** | +137.8% |
| MMF FICC-cleared repo | 335.1 | 335 | 1,075.9 (2026-07-31) | 1,076 | +740.8 | +741 | base EXACT; latest EXACT; delta EXACT | 1,081.7 (2026-10-31) | **+746.6** | +222.8% |
| MMF agency repo | 553.0 | 553 | 957.6 (2026-07-31) | 958 | +404.6 | +405 | base EXACT; latest EXACT; delta EXACT | 942.6 (2026-10-31) | **+389.6** | +70.5% |
| MMF agency securities | 754.8 | 755 | 1,214.8 (2026-07-31) | 1,215 | +460.0 | +460 | base EXACT; latest EXACT; delta EXACT | 1,236.6 (2026-10-31) | **+481.8** | +63.8% |
| MMF private-collateral repo | 67.0 | 67 | 169.5 (2026-07-31) | 169 | +102.5 | +102 | base EXACT; latest +-1 (rounding); delta +-1 (rounding) | 159.0 (2026-10-31) | **+92.0** | +137.3% |
| Uninsured deposits | 7,329.9 | 7,330 | 8,373.0 (2026-03-31) | 8,373 | +1,043.1 | +1,043 | base EXACT; latest EXACT; delta EXACT | 8,855.8 (2026-09-30) | **+1,525.9** | +20.8% |
| Large time deposits | 1,963.0 | 1,963 | 2,537.6 (2026-07-01) | 2,538 | +574.6 | +575 | base EXACT; latest EXACT; delta EXACT | 2,617.5 (2026-10-01) | **+654.5** | +33.3% |
| Financial CP | 597.4 | 597 | 623.0 (2026-08-19) | 623 | +25.6 | +26 | base EXACT; latest EXACT; delta EXACT | 605.5 (2026-12-09) | **+8.1** | +1.4% |
| ABCP | 289.3 | 289 | 488.4 (2026-08-19) | 488 | +199.1 | +199 | base EXACT; latest EXACT; delta EXACT | 509.3 (2026-12-09) | **+220.0** | +76.0% |
| Reserve balances | 3,171.6 | 3,172 | 2,935.3 (2026-08-19) | 2,935 | -236.3 | -237 | base EXACT; latest EXACT; delta +-1 (rounding) | n/a (ABSENT in Dec) |  |  |
| Foreign-official RRP | 326.7 | 327 | 373.4 (2026-08-19) | 373 | +46.7 | +47 | base EXACT; latest EXACT; delta EXACT | n/a (ABSENT in Dec) |  |  |
| Private stack (uninsured+LTD+FinCP+ABCP) | 10,179.6 | 10,179 | 12,022.0 (2026-03-31,2026-07-01,2026-08-19) | 12,022 | +1,842.4 | +1,843 | base +-1 (rounding); latest EXACT; delta +-1 (rounding) | 12,588.1 (2026-09-30,2026-10-01,2026-12-09) | **+2,408.5** | +23.7% |

Not reproducible from these files: Treasury General Account (`WTREGEN`, 391 -> 954 printed at D1:78) - no `tga` key in series.tsv or data/history; the long-run 2013->2025 claim is tested in the next block.
<!-- /GEN:jun23 -->

Reading of the check column: 18 of 18 reproducible rows match the printed numbers within rounding (15 EXACT on base, latest and delta; 3 differ by 1 in one column only: MMF private-collateral repo 169.5 printed 169 and delta 102.5 printed 102, reserve balances delta -236.3 printed -237, private stack base 10,179.6 printed 10,179). 0 of 18 DIFF. The Treasury General Account row of D1:78 (the 19th printed row) is not reproducible from these files. No row needed me to choose between two readings.

### 3.2 YE2021 base (D1 section 2, D3 sections 8-9)

<!-- GEN:ye21 -->
Rule used: base = last observation dated inside December 2021 in `data/history/<key>.csv`; latest as above. Composite rows are sums/differences of the keys named in the script (`YE21` list). Printed latest/delta/percent are from the cited lines.

| series | YE2021 base | printed base | base check | Aug latest (period) | printed latest | Aug delta | printed delta | Aug % | printed % | Dec latest (period) | **Dec delta** | **Dec %** | where printed |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Bills outstanding | 3,770.1 | 3,770 | EXACT | 6,988.9 (2026-07-31) |  | +3,218.8 |  | +85% |  | 7,608.6 (2026-11-30) | **+3,838.5** | +102% | D1:41 |
| ON RRP | 1,904.6 | 1,905 | EXACT | 0.2 (2026-08-21) |  | -1,904.4 |  | -100% |  | 2.6 (2026-12-10) | **-1,902.0** | -100% | D1:42 |
| Reserve balances | 4,116.2 | 4,116 | EXACT | 2,935.3 (2026-08-19) |  | -1,180.9 |  | -29% |  | n/a (ABSENT in Dec) |  |  | D1:43 |
| MMF total (OFR) | 5,228.7 | 5,229 | EXACT | 8,411.9 (2026-07-31) | 8,412 | +3,183.2 |  | +61% |  | 8,473.4 (2026-10-31) | **+3,244.7** | +62% | (not printed; D3:18 '$3.0trn -> $8.4trn' is 2013) |
| MMF Treasuries | 1,821.9 | 1,822 | EXACT | 3,452.6 (2026-07-31) |  | +1,630.7 |  | +90% |  | 3,620.5 (2026-10-31) | **+1,798.6** | +99% | D1:45 |
| MMF repo with the Fed | 1,739.7 | 1,740 | EXACT | 6.8 (2026-06-30) |  | -1,732.9 |  | -100% |  | 6.1 (2026-09-30) | **-1,733.6** | -100% | D1:46 |
| MMF FICC-cleared repo | 97.0 | 97 | EXACT | 1,075.9 (2026-07-31) |  | +978.9 |  | +1009% |  | 1,081.7 (2026-10-31) | **+984.7** | +1015% | D1:47 |
| MMF private-collateral repo | 52.9 | 53 | EXACT | 169.5 (2026-07-31) |  | +116.6 |  | +220% |  | 159.0 (2026-10-31) | **+106.1** | +201% | D1:48 |
| MMF bank-related assets | 301.6 | 302 | EXACT | 467.4 (2026-07-31) |  | +165.8 |  | +55% |  | 484.2 (2026-10-31) | **+182.6** | +61% | D1:49 |
| Uninsured deposits | 8,804.0 | 8,804 | EXACT | 8,373.0 (2026-03-31) | 8,373 | -431.0 | -431 | -5% |  | 8,855.8 (2026-09-30) | **+51.8** | +1% | D1:121-122 ('-$0.4trn'); CORRECTIONS.md:487 |
| Large time deposits | 1,394.3 | 1,394 | EXACT | 2,537.6 (2026-07-01) |  | +1,143.3 |  | +82% |  | 2,617.5 (2026-10-01) | **+1,223.2** | +88% | D1:51 |
| Financial CP | 579.7 | 580 | EXACT | 623.0 (2026-08-19) |  | +43.3 |  | +7% |  | 605.5 (2026-12-09) | **+25.8** | +4% | D1:52 |
| ABCP | 268.6 | 269 | EXACT | 488.4 (2026-08-19) |  | +219.8 |  | +82% |  | 509.3 (2026-12-09) | **+240.7** | +90% | D1:53 |
| HF QHF net assets | 4,182.0 | 4,182 | EXACT | 4,918.0 (2026-03-31) | 4,918 | +736.0 |  | +18% |  | 5,511.0 (2026-06-30) | **+1,329.0** | +32% | D3:158 |
| HF unencumbered cash | 521.8 | 522 | EXACT | 702.3 (2026-03-31) | 702 | +180.5 | +180 | +35% | +34% | 685.0 (2026-06-30) | **+163.2** | +31% | D3:162 (+$180bn, +34%) |
| HF collateral posted, total | 4,384.0 | 4,384 | EXACT | 8,211.0 (2026-03-31) | 8,211 | +3,827.0 | +3,827 | +87% | +87% | 9,168.0 (2026-06-30) | **+4,784.0** | +109% | D3:173,185 (+87%; '$3.8trn more') |
| HF collateral cash-like | 1,442.0 | 1,442 | EXACT | 2,921.0 (2026-03-31) | 2,921 | +1,479.0 |  | +103% | +103% | 3,137.0 (2026-06-30) | **+1,695.0** | +118% | D3:174 (+103%) |
| HF collateral securities | 2,688.0 | 2,688 | EXACT | 4,924.0 (2026-03-31) | 4,924 | +2,236.0 |  | +83% | +83% | 5,627.0 (2026-06-30) | **+2,939.0** | +109% | D3:175 (+83%) |
| HF secured borrowing, total | 3,760.0 | 3,760 | EXACT | 7,245.0 (2026-03-31) | 7,245 | +3,485.0 |  | +93% | +93% | 7,952.0 (2026-06-30) | **+4,192.0** | +111% | D3:176 (+93%) |
| HF repo borrowing | 1,151.0 | 1,151 | EXACT | 3,243.0 (2026-03-31) | 3,243 | +2,092.0 |  | +182% | +182% | 3,382.0 (2026-06-30) | **+2,231.0** | +194% | D3:177 (+182%; x2.8 at :186) |
| HF prime-brokerage borrowing | 1,975.0 | 1,975 | EXACT | 3,221.0 (2026-03-31) | 3,221 | +1,246.0 |  | +63% | +63% | 3,688.0 (2026-06-30) | **+1,713.0** | +87% | D3:178 (+63%; x1.6 at :187) |
| HF other secured | 634.0 | 634 | EXACT | 781.0 (2026-03-31) | 781 | +147.0 |  | +23% | +23% | 882.0 (2026-06-30) | **+248.0** | +39% | D3:179 (+23%) |
| HF collateral posted minus secured borrowing | 624.0 | 624 | EXACT | 966.0 (2026-03-31) | 966 | +342.0 |  | +55% | +55% | 1,216.0 (2026-06-30) | **+592.0** | +95% | D3:180 (+55%) |
| HF long UST exposure | 1,001.0 | 1,001 | EXACT | 2,348.0 (2026-03-31) | 2,348 | +1,347.0 |  | +135% | +135% | 2,362.0 (2026-06-30) | **+1,361.0** | +136% | D3:181 (+135%) |
| HF short UST exposure | 759.0 | 759 | EXACT | 1,567.0 (2026-03-31) | 1,567 | +808.0 |  | +106% | +106% | 1,498.0 (2026-06-30) | **+739.0** | +97% | D3:182 (+106%) |
| HF gross assets | 8,323.0 | 8,323 | EXACT | 12,626.0 (2026-03-31) | 12,626 | +4,303.0 |  | +52% | +52% | 13,863.0 (2026-06-30) | **+5,540.0** | +67% | D3:183 (+52%) |
| CCP initial margin, 15 CCPs | 757.2 | 757 | EXACT | 1,071.0 (2026-03-31) | 1,071 | +313.8 | +314 | +41% | +41% | 1,063.6 (2026-06-30) | **+306.4** | +40% | D3:221,225 (+41%; '$314bn') |
<!-- /GEN:ye21 -->

Reading: 27 of 27 YE2021 bases equal the printed base after rounding. For the 16 rows where the finding prints a latest value, 16 of 16 agree with the August vintage. For the 13 rows where it prints a percentage, 12 of 13 agree; the exception is hedge-fund unencumbered cash, +34.6% computed (180.5 / 521.8) against +34% printed (D3:163), a truncation. The printed deltas (uninsured -431, collateral +3,827, CCP +314, cash +180) all agree. Reserves are blank in the Dec columns because the key is absent in the Dec pull.

### 3.3 Hedge-fund 2026Q1 as printed, as restated, and 2026Q2

<!-- GEN:hfq1 -->
| QHF series, $bn | YE2021 | 2026Q1 as printed (Aug pull) | 2026Q1 now in history (restated) | 2026Q2 (Dec pull) | YE21->Q1 printed | YE21->Q1 restated | YE21->Q2 | Q1(restated)->Q2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| QHF net assets | 4,182 | 4,918 | 4,994 | 5,511 | +18% | +19% | +32% | +10.4% |
| Unencumbered cash | 522 | 702 | 711 | 685 | +35% | +36% | +31% | -3.7% |
| Collateral posted, total | 4,384 | 8,211 | 8,265 | 9,168 | +87% | +89% | +109% | +10.9% |
| Secured borrowing, total | 3,760 | 7,245 | 7,272 | 7,952 | +93% | +93% | +111% | +9.4% |
| Repo borrowing | 1,151 | 3,243 | 3,249 | 3,382 | +182% | +182% | +194% | +4.1% |
| Prime-brokerage borrowing | 1,975 | 3,221 | 3,241 | 3,688 | +63% | +64% | +87% | +13.8% |
| Gross assets | 8,323 | 12,626 | 12,779 | 13,863 | +52% | +54% | +67% | +8.5% |
<!-- /GEN:hfq1 -->

### 3.4 Ratios quoted in the findings

<!-- GEN:ratios -->
| ratio | printed | Aug vintage (2026Q1) | Dec vintage (2026Q2) |
|---|---|---:|---:|
| HF unencumbered cash / QHF NAV (D3:160 '21% -> 14%'; 2013 value 20.9 from history) | 14.3% at 2026Q1 | 14.3% | 12.4% |
| HF unencumbered cash / MMF total (D3:162 '8% of MMF assets'; MMF Jul-26 vs Oct-26, dates differ) | 8% | 8.3% | 8.1% |
| HF repo borrowing multiple vs YE2021 (D3:186 'x2.8') | 2.8 | 2.82 | 2.94 |
| HF prime-brokerage multiple vs YE2021 (D3:187 'x1.6') | 1.6 | 1.63 | 1.87 |
| Collateral posted total, $bn (D3:185 '$8.2trn') | 8,211 | 8,211 | 9,168 |
| Collateral posted minus YE2021 4,384, $bn (D3:189,RS:446 '$3.8trn more') | 3.8trn | 3,827 | 4,784 |
| CCP IM increment vs YE2021 757.2, $bn (D3:225 '$314bn') | 314 | 313.8 | 306.4 |
| OFR MMF total increment vs YE2021 5,228.7, $bn (OFR analogue of D3's Z.1 '$3.1trn MMF increment', D3:225) | (Z.1: 3.1trn) | 3,183.2 | 3,244.7 |
| OFR MMF total growth vs YE2021, % (OFR analogue of Z.1 '+59%', D3:26,64,221) | (Z.1: +59%) | 60.9% | 62.1% |
<!-- /GEN:ratios -->

### 3.5 Fixed-endpoint long-run claim (not touched by the refresh)

<!-- GEN:fixed -->
Fixed-endpoint check of the long-run claim (D1:33-35 '2013->2025 bills rose $5.0trn and the same private stack rose $5.0trn'). Last observation in Dec-2013 / Dec-2025 from `data/history`; these endpoints do not move with the 2026 refresh unless the sources restated them.

| series | Dec-2013 | printed | Dec-2025 | printed |
|---|---:|---:|---:|---:|
| bills | 1,592.0 | 1,592 | 6,547.3 | 6,547 |
| uninsured | 4,071.1 | 4,071 | 8,137.9 | 8,138 |
| large TD | 1,591.0 | 1,591 | 2,425.0 | 2,429 |
| financial CP | 609.3 | 609 | 584.5 | 584 |
| ABCP | 254.7 | 255 | 421.1 | 421 |

Bills change +4,955 (printed +5.0trn); private stack 6,526 -> 11,568 = +5,042 (printed +5.0trn).
<!-- /GEN:fixed -->

(Large time deposits at Dec-2025 are 2,425.0 in `data/history` against 2,429 printed in D1:51; it does not move the +$5.0trn result.)

### 3.6 D2 issuer cash pools (D2 section 5)

<!-- GEN:d2cash -->
Six-firm cash and short-term investments, $bn. Microsoft and Oracle marketable securities have no key in series.tsv, so the figures printed in D2:149,151 (55.9 and 0.6) are carried unchanged in both columns and flagged. NVIDIA's marketable-securities key changed meaning between the two 11-Dec pulls (see note); three readings shown.

| firm | Aug cash | Aug marketable | Aug total | Dec cash (period) | Dec marketable (period) | Dec total |
|---|---:|---:|---:|---:|---:|---:|
| Alphabet | 55.9 | 186.6 | 242.5 | 56.3 (2026-09-30) | 208.8 (2026-09-30) | 265.1 |
| Amazon | 78.2 | 44.8 | 123.0 | 55.8 (2026-09-30) | 58.4 (2026-09-30) | 114.2 |
| Meta | 15.5 | 74.8 | 90.3 | 11.2 (2026-09-30) | 71.2 (2026-09-30) | 82.4 |
| Microsoft | 20.9 | 55.9 | 76.8 | 20.3 (2026-09-30) | 55.9 (carried from D2 (no series key)) | 76.2 |
| Oracle | 31.3 | 0.6 | 31.9 | 36.4 (2026-08-31) | 0.6 (carried from D2 (no series key)) | 37.0 |
| NVIDIA | 13.2 | 49.1 | 62.3 | 29.1 (2026-10-25) | 24.4 (2026-10-25) | 53.5 |
| **Six-firm total** | | | **626.8** (D2:152 prints ~627) | | | **628.4** (NVIDIA = debt securities only) |

Dec six-firm total under each NVIDIA reading: debt securities only (latest key value): 628.4; debt + equity securities (new key 44.2): 672.6; stale 07:15 pull (49.1, as of 2025-10-26): 653.1.
<!-- /GEN:d2cash -->

## 4. Headline numbers and whether the sentence still holds (task 3)

Verdict key: **HOLDS** = number and sentence unchanged; **NUMBER CHANGES, SENTENCE HOLDS**; **SENTENCE NO LONGER HOLDS**; **NOT TESTABLE** = needs a series the Dec pull or `series.tsv` does not have. "Old" is what the finding prints (I reproduced it on the August vintage in section 3). "New" uses the latest Dec row per key; the end dates differ by series (Jun-23 base to Sep/Oct/Nov/Dec 2026), as they already did in the finding.

### 4.1 D1: `findings/2026-08-22-D1-Bill-Supply-vs-Shadow-Money.md`

| # | file:line, quoted | Old | New | Verdict |
|---|---|---|---|---|
| 1 | :27 "From June 2023 to July 2026 bills rose" | +$2.52trn | +$3.14trn to Nov-26 (+70% vs +56%, :33). The July-2026 figure itself is unrevised (6,988.9) | NUMBER CHANGES, SENTENCE HOLDS |
| 2 | :28 "RRP fell $2.03trn to effectively zero" | -$2.03trn, $0.2bn | -$2.03trn (-2,031.7), $2.6bn at 10 Dec | HOLDS |
| 3 | :28-29 "holdings of Treasuries rose $2.21trn" | +$2.21trn | +$2.38trn (Jun-23 to Oct-26) | NUMBER CHANGES, SENTENCE HOLDS |
| 4 | :29 "repo with the Fed fell $1.90trn" | -$1.90trn | -$1.90trn (-1,899.9; Sep-26 value 6.1) | HOLDS |
| 5 | :31 "uninsured deposits +$1.04trn" | +$1.04trn | +$1.53trn (to 2026Q3) | NUMBER CHANGES, SENTENCE HOLDS |
| 6 | :31 "large time deposits +$0.58trn" | +$0.58trn | +$0.65trn (Oct-26) | NUMBER CHANGES, SENTENCE HOLDS |
| 7 | :31 "ABCP +$0.20trn" | +$0.20trn | +$0.22trn (9 Dec) | NUMBER CHANGES, SENTENCE HOLDS |
| 8 | :32 "MMF private-collateral repo +$0.10trn" | +$0.10trn (+102.5bn) | +$0.09trn (+92.0bn) | NUMBER CHANGES, SENTENCE HOLDS |
| 9 | :32 "financial CP flat" | +$26bn | +$8bn (+1.4%) | HOLDS |
| 10 | :32-33 "$10.2trn to $12.0trn (+18%) while bills went up 56%" | 10.2 to 12.0, +18%; bills +56% | 10.2 to 12.6, +24%; bills +70% | NUMBER CHANGES, SENTENCE HOLDS (stack still grew far less than bills) |
| 11 | :33-35 "2013->2025, bills rose $5.0trn and the same private stack rose $5.0trn" | +4,955 / +5,042 | unchanged (fixed endpoints, 3.5) | HOLDS |
| 12 | :88-89 "The ON RRP is gone ($0.2bn)" | $0.2bn | $2.6bn (0.13% of its Jun-23 level) | NUMBER CHANGES, SENTENCE HOLDS (loosely: "gone" is now "about $3bn") |
| 13 | :89 "MMFs rotated $1.9trn of Fed repo into $2.2trn of bills" | 1.9 / 2.2 | 1.9 / 2.4 | NUMBER CHANGES, SENTENCE HOLDS |
| 14 | :90-91 "Every private component rose; the issuer-side stack +$1.8trn" | all four rose; +$1.84trn | all four rose (smallest: financial CP +$8bn); +$2.41trn | NUMBER CHANGES, SENTENCE HOLDS |
| 15 | :106 "rose $2.5trn in three years and $5.3trn since 2013" | +2,493; +5,362 (prints 5.3, rounds to 5.4) | +2,554 (to $2.6trn); +5,423 (to $5.4trn) | NUMBER CHANGES, SENTENCE HOLDS |
| 16 | :110 "From here it is **zero**" (ON RRP) | $0.2bn | $2.6bn | NUMBER CHANGES, SENTENCE HOLDS (loosely) |
| 17 | :114 "Treasury repo with non-Fed counterparties +$1.08trn" | +1,084 | +974 (Sep/Oct-26 mix of dates, as in the original) | NUMBER CHANGES, SENTENCE HOLDS |
| 18 | :114-115 "FICC-sponsored repo +$0.74trn to a $1.30trn peak" | +741; peak 1,301.1 (Jun-26) | +747; peak unchanged, Oct-26 is 1,081.7 | NUMBER CHANGES, SENTENCE HOLDS |
| 19 | :121 "$8.8trn at YE2021 -> $7.2trn trough (mid-2024, post-SVB)" | 8,804.0; 7,200.8 | unchanged in history | HOLDS |
| 20 | :121 "$8.4trn at 2026Q1" | 8,373 | 8,855.8 at 2026Q3 ($8.9trn) | NUMBER CHANGES, SENTENCE HOLDS (as a 2026Q1 statement) |
| 21 | :121-122 "Measured from the June-2023 start the window shows +$1.0trn" | +1,043 | +1,526 | NUMBER CHANGES, SENTENCE HOLDS |
| 22 | :122 "measured from YE2021 it shows -$0.4trn" | -431 | **+51.8** (8,855.8 against 8,804.0) | **SENTENCE NO LONGER HOLDS** (same for `CORRECTIONS.md:487`, "the 2021->2026 change is negative") |
| 23 | :152 "$272bn (Jun-23) -> $234bn (YE2025) -> $538bn (19 Aug 2026)" (SOMA bills) | 537.8 | 594.7 at 9 Dec | NUMBER CHANGES, SENTENCE HOLDS (Jun-23 271.8 and YE2025 233.6 reproduce) |
| 24 | :81-84 "The plumbing arithmetic closes. Bills +2.52trn" (needs reserves and TGA) | closes | reserves and TGA not in Dec pull | NOT TESTABLE |
| 25 | :156-157 "net bill supply to private cash pools this year is ~$140bn" | ~$140bn | not computed | NOT TESTABLE (definition of "net bill supply" is not stated; I stopped rather than guess) |

D1 tally, denominator 25 headline statements: HOLDS 5 (rows 2, 4, 9, 11, 19); NUMBER CHANGES, SENTENCE HOLDS 17 (rows 1, 3, 5-8, 10, 12-18, 20, 21, 23); SENTENCE NO LONGER HOLDS 1 (row 22); NOT TESTABLE 2 (rows 24, 25).

### 4.2 D3: `findings/2026-08-23-D3-Cash-Pools-vs-Asset-Management-Structure.md`

2026Q2 is the new quarter. Unless stated, "restated" Q1 values (section 3.3) are not used, so the Old column is what is printed.

| # | file:line, quoted | Old | New | Verdict |
|---|---|---|---|---|
| 1 | :17-18 "money fund assets rising $3.0trn -> $8.4trn (2013->2026)" (OFR) | 3,050 to 8,412 | 3,050 to 8,473 ($8.5trn, Oct-26) | NUMBER CHANGES, SENTENCE HOLDS |
| 2 | :26-33, :63-64, :221 Z.1 growth rates (+66%, +71%, +80%, +16%, +59%, +122%, +37%) | printed | Z.1 and H.6 are not in `series.tsv`; OFR analogue of "MMF +59%" is +60.9% (Aug) and +62.1% (Dec) vs YE2021 | NOT TESTABLE (analogue direction unchanged) |
| 3 | :78-79 "uninsured deposits fell from $8.8trn (YE2021) to $7.2trn (mid-2024)" | 8,804.0; 7,200.8 | unchanged | HOLDS (but at 2026Q3 the series is back above YE2021, 8,855.8) |
| 4 | :162 "Hedge-fund cash is ~$0.7trn - 8% of MMF assets" | 702; 8.3% | 685; 8.1% (MMF Oct-26) | NUMBER CHANGES, SENTENCE HOLDS |
| 5 | :163 "+$180bn (+34%) 2021->26Q1" (unencumbered cash) | +180.5, +35% | +163.2, +31% to 2026Q2 (restated Q1: +189, +36%) | NUMBER CHANGES, SENTENCE HOLDS |
| 6 | :164 "The ratio *fell* from 21% to 14%" (cash/NAV) | 20.9% to 14.3% | 20.9% to 12.4% | NUMBER CHANGES, SENTENCE HOLDS |
| 7 | :185-186 "$8.2trn of collateral posted at 2026Q1, up from $4.4trn at YE2021" | 8,211; +87% | 9,168; +109% | NUMBER CHANGES, SENTENCE HOLDS |
| 8 | :186 "the rise tracks secured borrowing almost one-for-one" | +3,827 vs +3,485 | +4,784 vs +4,192 (ratio 1.14, was 1.10) | HOLDS |
| 9 | :186-187 "repo borrowing x2.8 to $3.2trn; prime-brokerage x1.6 to $3.2trn" | 2.82x, 1.63x; 3.24, 3.22 | 2.94x, 1.87x; $3.4trn, $3.7trn | NUMBER CHANGES, SENTENCE HOLDS |
| 10 | :188-190 "grew +55%, roughly with gross assets" | residual 624 to 966, +55%; gross +52% | residual 624 to 1,216, **+95%**; gross +67% | **SENTENCE NO LONGER HOLDS** (the residual now outgrows gross assets by 28 points; "~$1trn" is now ~$1.2trn) |
| 11 | :189-190 "the doubling is the basis trade and prime-brokerage leverage, not overlay margin" | collateral +87% | collateral +109% | HOLDS (doubling now more than doubling) |
| 12 | :190-191 "Long Treasury exposure $1.0trn -> $2.3trn against short $0.8trn -> $1.6trn" | 2,348; 1,567 | 2,362 ($2.4trn); 1,498 ($1.5trn) | NUMBER CHANGES, SENTENCE HOLDS |
| 13 | :194 "hedge-fund repo borrowing rose $1.2trn -> $3.2trn" | 1,151 to 3,243 | 1,151 to 3,382 ($3.4trn) | NUMBER CHANGES, SENTENCE HOLDS |
| 14 | :193-194 "MMF repo cleared at FICC rose $335bn -> $1,298bn (Jun-23 -> Dec-25)" | 335.1 to 1,297.9 | dated to Dec-25; unchanged. Oct-26 is 1,081.7 (Jun-26 peak 1,301.1) | HOLDS |
| 15 | :207 "$3.8trn more posted" | +3,827 | +4,784 ($4.8trn) | NUMBER CHANGES, SENTENCE HOLDS |
| 16 | :220-221 "2021->26Q1 **+41%** (complex +16%, MMF +59%)" (CCP initial margin) | 757.2 to 1,071.0, +41% | 757.2 to 1,063.6 (2026Q2), +40.5% (-0.7% on the quarter). Complex and MMF (Z.1) not testable | NUMBER CHANGES, SENTENCE HOLDS |
| 17 | :225 "$314bn against a $3.1trn MMF increment" | +313.8; Z.1 +3.1trn | +306.4; OFR analogue +3,245 (Z.1 not testable) | NUMBER CHANGES, SENTENCE HOLDS (CCP margin is still about 9% of the MMF increment, "an order of magnitude too small") |
| 18 | `RESEARCH_STATE.md:446` "$4.4trn (YE2021) -> $8.2trn (2026Q1)" (same as row 7) | | | as row 7 |

D3 tally, denominator 17 statements (row 18 duplicates row 7): HOLDS 4 (rows 3, 8, 11, 14); NUMBER CHANGES, SENTENCE HOLDS 11 (rows 1, 4, 5, 6, 7, 9, 12, 13, 15, 16, 17); SENTENCE NO LONGER HOLDS 1 (row 10); NOT TESTABLE 1 (row 2).

### 4.3 D2: `findings/2026-08-22-D2-Who-Holds-The-AI-Paper.md`

Most of D2 rests on Z.1, N-MFP3, N-PORT and the Chicago Fed, none of which is in `series.tsv`. Only three headline statements depend on these series.

| # | file:line, quoted | Old | New | Verdict |
|---|---|---|---|---|
| 1 | :26 "against $8.4trn of MMF assets" | 8,411.9 (Jul-26) | 8,473.4 (Oct-26), $8.5trn. The numerator (July 2026 census, $0.26bn + $4.0bn) is not refreshed, so the two sides would carry different dates | NUMBER CHANGES, SENTENCE HOLDS |
| 2 | :82-83 "totalled **$169bn** in July 2026 (OFR)" and "~2.4% of MMF private-collateral repo and ~0.05% of MMF assets" | 169.5; 2.35%; 0.050% | 159.0 at Oct-26; 2.5%; 0.050% (same July numerator over Oct denominators). The July figure is a dated statement and stays true | NUMBER CHANGES, SENTENCE HOLDS |
| 3 | :35-36 and :173 "six largest AI capex firms held ~**$630bn** ... at mid-2026" | 626.8 reproduces | **628.4** at Sep/Oct 2026 if NVIDIA marketable securities means debt securities only (24.4); 672.6 if the new equity-securities line (44.2) is added; 653.1 if the stale 49.1 is kept. Microsoft and Oracle marketable securities are carried from D2 (no series key). "up ~$240bn in two years" cannot be tested (two-years-earlier values are not in `series.tsv`) | NUMBER CHANGES, SENTENCE HOLDS under the debt-only reading; the supervisor must choose the NVIDIA definition. "At mid-2026" would read "at Sep/Oct 2026" |

D2 tally, denominator 3 statements: NUMBER CHANGES, SENTENCE HOLDS 3 of 3 (row 3 conditional on the NVIDIA reading). Beyond these three, 0 of the other D2 numbers (Z.1 holder split, N-MFP3 census, N-PORT census, Chicago Fed, Oracle/Vantage) can be tested from `series.tsv`; I did not look at the `data/nport/` outputs.

## 5. What I did not do, and why

- **Treasury General Account** (D1:78): no key in `series.tsv` or `data/history`; Jun-23 base not reproducible.
- **Reserves, foreign-official RRP, retail MMF, FICC GSD, ACTRIX**: dropped in the Dec pull, no December value; Aug-vintage values only.
- **Z.1-based statements (D3 sections 1-4, D2 section 2.1)**: outside these series; I did not rebuild Z.1.
- **D1 section 9 absorption ratio and "net bill supply ~$140bn"**: matched-endpoint definition is not written out in the findings; two readings of the window (to 31 Jul against to 26 Aug) give different answers (63.6% against 44.4% per C-063). Stopped, not guessed.
- **Which NVIDIA marketable-securities definition D2 should use**: left to the supervisor (4.3 row 3).
- I did not edit findings, `CALENDAR.tsv`, `docs/`, `RESEARCH_STATE.md` or `CORRECTIONS.md`. Nothing is committed.

## 6. Reproduce

`python3 bin/d123_refresh.py` (from anywhere; add `--print` to echo the tables). It rewrites the CSV and the GEN blocks of this note; it does not touch the hand-written text, so after a re-pull the section 4 numbers must be re-read against the regenerated tables.
