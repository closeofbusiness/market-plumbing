# Parcel DR1 — practitioner theses, December 2026: what would it take to track them? (Gemini DEEP RESEARCH)

VERSION: v2, 5 December 2026. Changes from v1:
- Scope cut to 7 items: PT1c, PT2a, PT2b, PT2c, PT4, PT5a, PT5b, the theses whose data sources are genuinely unknown. The rest are tested in-house (see dossiers/practitioner-theses.md).
- Our own figures are removed from the pasted prompt (no "OUR OWN CHECK" blocks), so they cannot anchor the answer.
- NONE FOUND or NO URL RETRIEVED is an acceptable answer for every item (a) to (e); a thesis may get an empty table. Questions are phrased neutrally.
- Frequency and first date are asked for only if shown on the data page itself.

ROUTING: Gemini Deep Research, run by the operator on gemini.google.com. Deep Research is used to MAP
sources and measurements; its citation layer is the known weak point, so every URL is resolved and every
figure re-derived before anything enters the register.

WHY THIS PARCEL
In early December 2026 a set of theses came up in market discussion between practitioners. Some sit
inside what the project already measures; several do not. This parcel asks Deep Research for one thing per
thesis (seven theses only): **which free, public data would measure it, who has already measured it, and what observation would
show it wrong.** It does not ask whether the theses are true. The answers decide which theses become
register entries (THE_ASK.md: every claim is a hypothesis until tested) and which become CALENDAR rows.

WHAT WE ALREADY HAVE (not sent to Deep Research; listed so the return can be read against them)
- MoF intervention dates and amounts (fx_rate_gap; Apr, May, 30 Jul to 3 Aug 2026 operations).
- CFTC TFF positioning by class, yen futures (CME code 097741) included (selloff_positioning).
- Yen- and euro-hedged 10-year Treasury carry (hedged_ust_yield); cross-currency basis from the DTCC tape.
- Japan term-premium split (Nakajima); Japanese life insurers' foreign-bond flows (MoF monthly).
- Fed reserve management purchases as a SOMA bill line (D1 note; RMPs are stance-neutral by the Fed's own
  description, so they are not counted as QE).
- Bill supply versus money-like instruments (D1); TIC holdings by country.

NOT COVERED AT ALL: autocallable and structured-product hedging; mandatory spending against receipts;
euro-area excess liquidity and any new ECB lending facility; the Bank of Canada's balance sheet; any
explicit measure of financial repression.

HANDOFF
1. gemini.google.com, Deep Research mode.
2. Paste everything below the line. Use "continue" if it truncates.
3. Save the return verbatim to _research/ (date-stamped). Known landing issue: returns copied through the
   Dropbox share have lost every "$" figure, so the prompt asks for "USD" written out.
4. The supervisor resolves every URL and re-derives every number before a single row is used.

BLIND RULE: lifted 6 December 2026, when DF1 was scored (_research/2026-12-06-DF1-Dealer-Flows-Score.md). The
out-of-scope line on New York Fed primary-dealer statistics was removed from the prompt the same day; a copy pasted
before then still carries it, which does no harm.

---

You are a research librarian and data scout for an open, non-commercial research project on what drives
asset prices and where the money comes from. Do not judge whether the theses below are true. For each one,
map how it could be measured with free public data, and who has already tried.

THE THESES (each is a claim heard in market discussion in December 2026, not an established fact)

PT1c. Sharp yen reversals near the level where Japan's Ministry of Finance has sold dollars for yen, on heavy
futures volume (for example about 18,000 contracts in ten minutes), coincide with official rate checks or intervention.
PT2a. Autocallable note issuance has grown since 2022.
PT2b. Dealer hedging of autocallables lowers realised volatility of the underlying while prices stay inside the barriers.
PT2c. When autocallable barriers are breached, dealer hedging adds to the move in the underlying.
PT4. Real 10-year Treasury yields stay above their 2015-2019 range while federal deficits, AI capital spending and
defence spending are all rising.
PT5a. Since 2025, rule changes in the US, euro area, UK or Japan have increased banks', pension funds' or insurers'
required or favoured holdings of their own government's debt.
PT5b. The number of such explicit measures rises through 2027.

FOR EACH THESIS, FIND
(a) The measurement: a free, official or openly published data series that would test it. Give the publisher, the
    series or table name and a URL to the data itself (a download page or file, not a press release). Give the frequency
    and the first date available only if shown on the data page itself; otherwise leave them blank. Say if access needs a
    login, a paid licence or an API key; those count as NOT FREE.
(b) The definition that matters, where a number in the thesis depends on one: the competing definitions.
(c) Prior work: zero to five studies, central-bank notes, official reports or well-documented analyses that have
    measured the thesis, with what each found.
(d) What would show it wrong: one or two observations, stated in terms of the series in (a).
(e) Dates: any scheduled release or policy decision in December 2026 to March 2027 that would bear on it.
"NONE FOUND" or "NO URL RETRIEVED" is an acceptable answer for EVERY item (a) to (e), and a thesis may get an empty
table. It is better than a weak or loosely related item; do not pad.

QUESTIONS
- PT1c: Does any free source report daily or intraday volume in yen futures (CME) or yen spot? Is there published
  work on detecting Ministry of Finance rate checks?
- PT2a to PT2c: Does any free source report autocallable issuance (for example Korean, Japanese or European statistics,
  or SEC EDGAR pricing supplements that could be counted by script)? Is there BIS, IMF, central-bank or academic work
  measuring a hedging effect on volatility?
- PT4: Which free series give real 10-year Treasury yields, and which free sources give federal deficits, AI-related
  capital spending and defence spending?
- PT5a, PT5b: Which dated, primary-source measures in the US, euro area, UK or Japan since 2025 bear on these
  holdings? Which published method counts or sizes such measures?

OUT OF SCOPE
- Forecasts, price targets, trade ideas and any view on what to buy or sell.
- Paid data (Bloomberg, Refinitiv, SRP, EPFR and the like), except to say that a series exists only there.
- Free data only. If a series needs a licence, say so and stop there.

RETURN EXACTLY THIS
One table per thesis, PT1c, PT2a, PT2b, PT2c, PT4, PT5a, PT5b:
| # | item (measurement / definition / prior work / falsifier / date) | publisher or author | year | what it is or found | free? | URL |

Then three lines:
EASIEST TO TRACK: the two theses that free data could test soonest, and why.
CONFLICTS: any place where sources disagree on a number or a definition.
WHAT I COULD NOT FIND: state plainly.

RULES
- Write currency amounts as "USD 15 billion" or "EUR 200 billion", never with a dollar or euro sign symbol.
- Do not ask clarifying questions. If something is ambiguous, state the assumption and answer anyway.
- Give only authors or publisher, year, title and a URL that opens. Do NOT supply DOIs, working-paper numbers, volume
  or page numbers or other identifiers I did not ask for; an unasked identifier causes the whole row to be discarded.
- Every URL must be one you actually retrieved, not built from a pattern. If you have the source but no retrieved
  URL, write NO URL RETRIEVED.
- Every number must come with the source it was read from. Mark anything inferred rather than read as UNCERTAIN and
  say what would settle it.
- If you cannot answer part of this, say which part and why, and answer the rest.
- Do not say you have verified your references. They will be checked; a self-audit is not evidence.
