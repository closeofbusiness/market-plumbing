# DR1 integration spec, 5 December 2026

Status: drafted in worktree mp-wt-dr1 (branch dr1-v2), nothing committed. For supervisor review and landing.

## a. What enters where

| piece | file | action |
|---|---|---|
| Register | `dossiers/practitioner-theses.md` | NEW. Same intro style and columns as `dossiers/ai-theses.md`. 18 rows: PT1a, PT1b, PT1c, PT1d, PT2a, PT2b, PT2c, PT3, PT4, PT5a, PT5b, PT6a, PT6b, PT6c, PT7a, PT7b, PT8, PT9, each one sentence that could be wrong (see section f). PT1a, PT1b, PT1d and PT3 carry the re-derived reading of 5 Dec in the status cell. |
| Parcel | `parcels/Parcel_DR1_Practitioner_Theses_For_Gemini_DeepResearch.md` | REWRITTEN in place as v2, then cut to 7 items with no figures of ours in the prompt (section f). Routing unchanged (Gemini Deep Research, mapping only). |
| Calendar | `CALENDAR.tsv` | 5 rows appended (section f; section b is the superseded draft). |
| State | `RESEARCH_STATE.md` section 5 | One entry inside the open-item inventory, after the CV1 block, names goal row A13; rewritten per section f. |
| Read table | `CLAUDE.md` | NO new row required. The M5 orphan check (`bin/check.sh`, orphan_check) only tests top-level `*.md` files and top-level folders against the read table; `dossiers/` is already a row (line 355) and `ai-theses.md` has no row of its own. The parcel sits in `parcels/`, also a folder-level row. Not edited. |
| Stale count (supervisor's call) | `CLAUDE.md` line 355 | The `dossiers/` row says "13 files"; it is now 14. Changed to 14 in the re-spec (section f, R7). |

Not entered: no pre-registration (D6; no thesis has a built series), no CORRECTIONS entry, no new data folder.

## b. CALENDAR rows (SUPERSEDED by section f, R5: only 5 rows are appended; this was the draft's 11) (5 tab-separated fields: due_date, what_to_observe, resolves, source, status)

Verification was by reading the official page on 5 Dec 2026. Where a page refused or did not give a date, the row says UNVERIFIED and the due_date is a "check by" date, not a claimed release date.

| due_date | event | verified? | URL read |
|---|---|---|---|
| 2026-12-12 | DR1 return received and audited under C-055 | internal obligation | none |
| 2026-12-09 | Bank of Canada rate announcement | yes | https://www.bankofcanada.ca/core-functions/monetary-policy/key-interest-rate/ |
| 2026-12-10 | Treasury MTS for November 2026 ("New Data Expected 12/10/2026") | yes | https://fiscaldata.treasury.gov/datasets/monthly-treasury-statement/ |
| 2026-12-17 | ECB Governing Council monetary policy meeting (16-17 Dec) | yes | https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html |
| 2026-12-31 | MoF intervention release, Nov 27 to Dec 25 period and Oct-Dec total | UNVERIFIED: the page read lists the monthly periods (latest 29 Oct - 26 Nov 2026) but states no release date | https://www.mof.go.jp/english/policy/international_policy/reference/feio/monthly/ |
| 2027-01-15 | Treasury MTS for December 2026 | UNVERIFIED: release calendar page is script-driven and showed no dates | https://fiscaldata.treasury.gov/release-calendar/ |
| 2027-01-27 | Bank of Canada announcement and Monetary Policy Report | yes | as above |
| 2027-01-31 | CBO Budget and Economic Outlook 2027 to 2037 | UNVERIFIED (site refused): cbo.gov/about/calendar returned HTTP 403; stopped, no other route tried | https://www.cbo.gov/about/calendar |
| 2027-02-04 | ECB meeting (3-4 Feb) | yes | ECB URL above |
| 2027-03-03 | Bank of Canada announcement | yes | BoC URL above |
| 2027-03-18 | ECB meeting (17-18 Mar); scores PT7b for the window | yes | ECB URL above |

Two things differ from the brief's wording. (1) The MoF publishes monthly releases (periods ending about the 26th to 29th), not only a quarterly one; the page read gave no release date, so the Oct-Dec row is a check-by date. A first mistaken URL (`.../reference/feio/index.htm` and a `foreign_exchange_intervention` path) returned 404; that is a wrong address, not a refusal, and the second route used is the one our own `fx_rate_gap` code already cites. (2) The MTS "for December" is published in January 2027; the November MTS (10 Dec) is added because it is the only verified Treasury date.

The exact rows are in `CALENDAR.tsv` lines 127 to 137 of the worktree copy (the final 11 lines).

## c. Applied in the worktree

- `CALENDAR.tsv`: (draft: 11 rows; now 5, section f) appended after the last row, joined with a newline, no trailing newline (the file's style). No existing row edited or reordered. A blank line 114 pre-exists (it is in HEAD); it is the only line without 5 fields.
- `RESEARCH_STATE.md`: entry "PRACTITIONER THEORIES (DR1)" before the D5 line, serving A13.

## d. Success criteria (run from the worktree root)

1. `bash bin/check.sh --all 2>&1 | grep -c '✗'` returns 0. Observed 0 (baseline before any edit also 0).
2. `grep -cE '^\| PT[0-9]' dossiers/practitioner-theses.md` returns 18 after the re-spec (draft: 14; the denominator is the 18 thesis rows; the AI register's 6 T rows are in another file).
3. `grep -nE '\bT[1-9]\b' parcels/Parcel_DR1_*.md` returns no lines. Observed: no lines (the header sentence that first named the old ids was reworded).
4. `awk -F'\t' 'NF>0 && NF!=5' CALENDAR.tsv | wc -l` returns 0 (non-blank rows with other than 5 fields; denominator: 136 non-blank lines, `awk -F'\t' 'NF>0' CALENDAR.tsv | wc -l`). Observed 0.
5. No personal names or employer in the new files: a case-insensitive grep of the register and the parcel for the operator's name, an @ sign and the word employer returns no lines. The one permitted name is the public source in PT2a to PT2c (the register only; the v2 prompt does not name it), per D2.
6. No dollar sign before a figure in the parcel: `grep -nE '\$ ?[0-9]' parcels/Parcel_DR1_*.md` returns no lines. (Two lines contain a quoted "$" inside the rules; they are instructions.)
7. Blind rule kept: `grep -c 'after 11 November 2026' parcels/Parcel_DR1_*.md` returns at least 1 after the re-spec (header and prompt).
8. "Zero to five" present, "up to five" gone: `grep -ci 'up to five' parcels/Parcel_DR1_*.md` returns 1 (only inside the v2 change note quoting the old wording) and `grep -c 'NONE FOUND' ...` returns at least 2.
9. Every UNVERIFIED row names the refusal or gap: `grep -c 'UNVERIFIED' CALENDAR.tsv` counts the rows (3 new rows, plus any older ones; use after the re-spec the 5 new rows say "check-by" and "date not verified" instead).

## e. Open questions not settled

- OPEN: which definition gives "106 to 108 percent" of receipts (PT3). The row says the premise does not match FY2024-25 actuals; the source of the figure is unknown.
- OPEN: where "about USD 15 billion net short" and "161.81 intraday on 18 June" come from. Both asked of Deep Research.
- OPEN: release dates of the MoF Oct-Dec release, CBO's Budget and Economic Outlook (site refused) and the December MTS. Check-by dates stand in; re-date when readable. The CBO site should be tried again by a human or later, not by another route.
- OPEN: the PT6c, PT7b and PT8 theses are forecasts; they can be scored only against later events, so their "test" cells stay "awaiting the DR1 map".
- DECISION CHECK: D2 allows the name "David Dredge" in the register for PT2 and the parcel; this breaks the general "never name any person" rule only by decision and only for a public source. Followed. CLAUDE.md has no gate against it.
- For the attacker: the status cells of PT1a, PT1b and PT3 quote the supervisor's figures from the brief; I did not re-derive them (the task fixed them as verified premises).

## f. Supervisor re-spec, 5 Dec (after two adversarial reviews)

The reviewers' required changes were adopted except where R9 says otherwise. Earlier sections (a, b, c, d, e) are amended where they contradicted these decisions; sections b, d and e describe the draft and are read with this section.

- R1. The Deep Research brief covers only PT1c, PT2a, PT2b, PT2c, PT4, PT5a and PT5b, where the data sources are unknown. The other theses are tested in-house and are removed from the pasted prompt, with none of our own figures in it, so nothing anchors the answer. The duplicate "already have" block is kept once, in the header. The header has a v2 change note.
- R2. The prompt says NONE FOUND or NO URL RETRIEVED is acceptable for every item (a) to (e) and that a thesis may get an empty table. Frequency and first date are given only if shown on the data page itself. All v1 rules stay, including the exclusion of New York Fed primary-dealer statistics after 11 November 2026. Questions are neutral.
- R3. Every register row is one sentence that could be wrong, with a window or threshold for forecasts. PT1b is split so that PT1d holds the hedge-fund-to-asset-manager claim. PT2 is split into PT2a to PT2c, PT5 into PT5a and PT5b. The register has 18 rows. The intro says the Deep Research request covers only rows marked "awaiting the DR1 map".
- R4. Status cells and RESEARCH_STATE say the figures were re-derived from the public source by the supervisor and, independently, by a reviewer on 5 Dec 2026, and that the inputs are public tables not stored in the repo.
- R5. CALENDAR gets exactly 5 rows (14 Dec DR1 return, 31 Dec MoF check-by, 31 Jan CBO check-by, 18 Mar ECB, 7 Apr ECB excess liquidity). The draft's other 6 rows are dropped.
- R6. RESEARCH_STATE section 5 entry rewritten: Deep Research for 7 items, in-house tests queued for PT1a, PT1b, PT1d, PT3, PT6a, PT6b, PT7a, PT9, forecasts PT6c, PT7b, PT8.
- R7. CLAUDE.md dossiers/ count changed from 13 to 14.
- R8. No person or employer names except the public source in PT2a to PT2c. Where CFTC dealers appear, the text says "CFTC dealer class (not New York Fed primary dealers)".
- R9. Overruled: the cost reviewer's suggestion to reroute the source hunt to Grok. The principal asked for a Gemini Deep Research brief; routing stays.
