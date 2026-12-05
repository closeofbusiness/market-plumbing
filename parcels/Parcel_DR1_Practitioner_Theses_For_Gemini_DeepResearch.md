# Parcel DR1 — practitioner theses, December 2026: what would it take to track them? (Gemini DEEP RESEARCH)

ROUTING: Gemini Deep Research, run by the operator on gemini.google.com. Deep Research is used to MAP
sources and measurements; its citation layer is the known weak point, so every URL is resolved and every
figure re-derived before anything enters the register.

WHY THIS PARCEL
In early December 2026 a set of theses came up in market discussion between practitioners. Some sit
inside what the project already measures; several do not. This parcel asks Deep Research for one thing per
thesis: **which free, public data would measure it, who has already measured it, and what observation would
show it wrong.** It does not ask whether the theses are true. The answers decide which theses become
register entries (THE_ASK.md: every claim is a hypothesis until tested) and which become CALENDAR rows.

WHAT WE ALREADY HAVE (do not re-map these; listed so the return can be read against them)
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

BLIND RULE: the DF1 dealer-flow test is still open. The prompt excludes New York Fed primary-dealer
statistics after 11 November 2026.

---

You are a research librarian and data scout for an open, non-commercial research project on what drives
asset prices and where the money comes from. Do not judge whether the theses below are true. For each one,
map how it could be measured with free public data, and who has already tried.

THE THESES (each is a claim heard in market discussion in December 2026, not an established fact)

T1. Yen intervention level and positioning. The market treats roughly 160 to 162 yen per dollar as the
zone where Japan's Ministry of Finance intervenes. Speculative positioning against the yen is very large
(on the order of USD 15 billion net short) and is shifting from hedge funds to asset managers. Sharp
reversals near that zone on heavy futures volume (for example, about 18,000 contracts in ten minutes) are
the visible sign of official "rate checks" or intervention.

T2. Autocallables make markets binary. Dealers who sell autocallable notes (Korean ELS, Japanese,
European and US issues, on indices and single stocks) hedge in ways that damp volatility while prices stay
in range and amplify moves once barriers are hit. Issuance has grown since 2022 and makes market dynamics
more binary. (Public source for the thesis: David Dredge, interview of late 2026.)

T3. Fiscal dominance. US mandatory spending (with net interest) runs at about 106 to 108 percent of
federal receipts. Higher interest costs, ageing and entitlement spending, together with political limits
on austerity, constrain fiscal policy.

T4. Competition for capital. Government deficits, the AI build-out, defence and reshoring all compete
for the same savings and resources, which pushes up real interest rates and inflation structurally.

T5. Financial repression is under way, so far implicitly: regulation (bank capital and liquidity rules,
pension and insurance rules) and tax preferences steer savings into government debt, and this is becoming
more explicit.

T6. Global liquidity injection without the name QE. Since late 2025 central banks have been adding
liquidity: the Federal Reserve through reserve management purchases, the Bank of Canada through restarted
asset purchases for balance-sheet growth. Classic QE is unlikely unless coordinated globally, because of
structural inflation pressure.

T7. Euro-area reserve drain. Excess liquidity in the euro area is falling. The ECB will need a new
lending facility soon, possibly a TLTRO-like operation paired with a change in the main refinancing rate
to cap its cost.

T8. "Run the economy hot". Policy will rely on fiscal spending, negative real interest rates and
short-dated funding (more Treasury bills), hoping AI delivers a productivity gain.

T9. A stronger dollar after Fed tightening causes foreign funding pressure, foreign selling of Treasuries
and tighter global financial conditions.

FOR EACH THESIS, FIND
(a) The measurement: the free, official or openly published data series that would test it. Give the
    publisher, the series or table name, the frequency, the first date available and a URL to the data
    itself (a download page or file, not a press release). Say if access needs a login, a paid licence or
    an API key; those count as NOT FREE.
(b) The definition that matters: where a number in the thesis depends on a definition (T3: which outlays
    count as "mandatory", whether net interest is included, fiscal year; T1: which positioning measure),
    give the competing definitions and which one produces the figure quoted.
(c) Prior work: up to five studies, central-bank notes, official reports or well-documented analyses that
    have measured the thesis, with what each found.
(d) What would show it wrong: one or two observations, stated in terms of the series in (a).
(e) Dates: any scheduled release or policy decision in December 2026 to March 2027 that would bear on it
    (for example ECB or Bank of Canada meetings, CBO or Treasury releases, MoF intervention releases).

SPECIFIC QUESTIONS THAT NEED ANSWERS
- T1: Is there any free source for daily or intraday volume in yen futures (CME) or yen spot? Is there
  published work on detecting MoF "rate checks", and on whether intervention levels act as anchors? Did
  the MoF intervene, or was it reported to have checked rates, around 18 to 19 June 2026?
- T2: What free data exists on autocallable issuance: Korea's FSS or KOFIA ELS statistics, Japanese
  statistics, SEC EDGAR filings (424B2 pricing supplements) that could be counted by script, European
  exchange or regulator data? Any BIS, IMF, central-bank or academic work measuring the hedging effect
  on volatility or on single stocks?
- T3: Which official table (CBO, OMB historical tables, Treasury Monthly Treasury Statement) lets the
  ratio of mandatory outlays plus net interest to receipts be computed, and what was it for fiscal years
  2024, 2025 and 2026?
- T5: List explicit 2025 to 2026 measures in the US, euro area, UK and Japan that steer domestic savers or
  institutions toward government debt (for example leverage-ratio changes, liquidity-rule changes,
  pension-fund rules, tax-advantaged accounts). For each: date, authority, primary-source URL. Which
  published method measures the size of repression (for example the "liquidation effect" of negative real
  rates on debt)?
- T6: Give the dated primary-source announcements of the Fed's reserve management purchases and of any
  Bank of Canada purchase programme since 2025, and the series showing their size. How do the central
  banks themselves distinguish these from QE?
- T7: Which ECB series show excess liquidity and recourse to its operations? What has the ECB said about
  its operational framework (the 2024 review, the main refinancing rate spread, any structural longer-term
  operations or structural bond portfolio), and when?

OUT OF SCOPE
- Forecasts, price targets, trade ideas and any view on what to buy or sell.
- Paid data (Bloomberg, Refinitiv, SRP, EPFR and the like), except to say that a series exists only there.
- New York Fed primary-dealer statistics for any week after 11 November 2026.

RETURN EXACTLY THIS
One table per thesis, T1 to T9:
| # | item (measurement / definition / prior work / falsifier / date) | publisher or author | year | what it is or found | free? | URL |

Then four lines:
EASIEST TO TRACK: the two theses that free data could test soonest, and why.
HARDEST TO TRACK: the theses free data cannot test, and what is missing.
CONFLICTS: any place where sources disagree on a number or a definition.
WHAT I COULD NOT FIND: state plainly.

RULES
- Write currency amounts as "USD 15 billion" or "EUR 200 billion", never with a "$" or "€" sign.
- Do not ask clarifying questions. If something is ambiguous, state the assumption and answer anyway.
- Give only authors or publisher, year, title and a URL that opens. Do NOT supply DOIs, working-paper
  numbers, volume or page numbers or other identifiers I did not ask for; an unasked identifier causes the
  whole row to be discarded.
- Every URL must be one you actually retrieved, not built from a pattern. If you have the source but no
  retrieved URL, write NO URL RETRIEVED; that is an acceptable answer.
- Every number must come with the source it was read from. Mark anything inferred rather than read as
  UNCERTAIN and say what would settle it.
- If you cannot answer part of this, say which part and why, and answer the rest.
- Do not say you have verified your references. They will be checked; a self-audit is not evidence.
