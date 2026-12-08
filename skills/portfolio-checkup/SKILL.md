---
name: portfolio-checkup
description: Review a portfolio or watchlist for SEC filings, insider transactions, red flags in the press and upcoming dates using AlphAI. Use for a monthly or year-end check-up, or when someone asks what deserves attention across their holdings.
---

# Portfolio check-up

Go through a list of names the way a careful analyst would before a holiday
break: what each company told the SEC, what insiders did with their own
money, whether the press is reporting trouble, and what is scheduled next.
Sort it so the user first sees the names that need a look.

Report what the issuer disclosed, what the press reported and what dates the
reader can check next.

## Steps

Use the connected AlphAI tools. If they are unavailable, give the connection
instructions at https://alphai.io/mcp. For each news search, use
`page_size=20`, `detail="compact"` and the same publication window. Pass
`next_cursor` back as `cursor` with the original filters. Track completion
per search and ticker group. Send calls in small batches: Free allows 20 a
minute. On a minute 429, resume after `Retry-After`.
On a daily limit, return the evidence already collected and mark the
unfinished checks **Partial**.

1. **Get the list.** Use the tickers the user gave in batches of up to 50. With none,
   call `alphai_watchlist_brief(hours=168)` and take its `tickers`; an empty
   list means no saved watchlist, so ask for the names (company names are
   fine: resolve them with `alphai_tickers(q=...)`). If the user has no list
   at all, offer the market-wide sweep in step 8.
2. **Set the window.** Default to the preceding 30 days, or use the user's
   dates. Pin `from_date` and `to_date` on all searches. Search clips to the
   plan's archive without an error (Free 30 days, Basic 90, Pro 180).
   Disclose any clipped or unverified portion of a requested window.
3. **Filings.** Full SEC rows are large (twenty run to about 85,000
   characters), so list them compact and open only what matters.
   - Every filing: `alphai_news_search(tickers=[...], source_type=["sec_form8k", "sec_form6k"], from_date=<from>, to_date=<to>, min_relevance=1)`.
     Keep `min_relevance=1`: the score is not a filter here. Most 8-K titles
     name the SEC item ("Departure of Directors or Certain Officers…").
   - Risk events: the same search with
     `event_type=["offering", "bankruptcy", "restructuring", "exec_change", "guidance_update", "listing_notice"]`.
     Compact rows carry no `event.type`, so these two searches are what
     sorts the filings.
   - Good events: the same search with
     `event_type=["buyback", "dividend", "m_and_a", "contract_award", "clinical_regulatory"]`.
   - Open with `alphai_article(uid)`, in this order, at most ten:
     rows from the risk search; any title naming item 4.02, 4.01, 3.01, 2.04,
     2.06, 1.03 or 1.05, a missed payment or a default; any other filing with
     `actionability` `high` or a score of 8 or more whose title is not plainly
     routine (a missed payment can carry `event.type` `other` and show up in
     neither event search); then rows from the good search. Collapse repeats
     first: a company filing the same weekly update (an at-the-market sales
     report, say) needs one article, with the rest counted from their titles.
     Past ten, sort the rest by title and say which were not opened.
   Read the article according to its form as described below.
4. **Insider trades.**
   - All names at once: `alphai_news_search(tickers=[...], source_type=["sec_form4"], from_date=<from>, to_date=<to>, min_relevance=4)`.
     Titles read "<insider> bought / sold $X of <TICKER>" and give the
     filing date, not the trade date.
   - Buying: for each name with a purchase, call
     `alphai_insider_clusters(symbol=<SYM>, days=30)`. Several independent
     insiders buying is a tailwind; say how many and the total. A single
     purchase of $1M or more, or by the CEO or CFO, is worth one line too:
     open it with `alphai_article(uid)`. Code `P` includes both open-market
     and private purchases. Say "reported a purchase" unless the filing or
     its footnote identifies the venue. Cite the Form 4, using
     `insider.transaction_date` for the trade and `insider.filed_at` for disclosure.
   - Selling: for the five tickers with the largest sales, call
     `alphai_insider_news(ticker=<SYM>, decision="discretionary", from_date=<from>, detail="compact")`.
     Only a `discretionary` sale gets a line; planned and tax sales are
     routine.
5. **Red flags in the press.** Some never reach an 8-K: a late 10-Q, a
   material weakness in controls, a regulator or prosecutor investigating, a
   going-concern warning, a recall. Search for them by text over all names:
   Run three `alphai_news_search` calls with the same tickers and dates,
   `source_type=["gdelt"]`, `min_relevance=6` and `collapse_stories=true`.
   Pass each line as a separate `query`, including its uppercase ORs and quotation marks.

   ```text
   investigation OR subpoena OR probe OR lawsuit
   "delayed filing" OR "material weakness" OR restated OR "going concern" OR auditor
   "product recall" OR "guidance cut" OR "credit rating" OR default
   ```

   Single words match close spellings, so keep the phrases quoted and read
   each hit's `search_match.context`. If one ticker fills the pages, run
   the search again, without a cursor, for the other tickers and finish the
   busy ticker on its own; repeat if another ticker then fills the pages.
   Give a busy ticker at most two more pages, then mark its press check
   Partial; a name already under Needs a look does not need every page.
   Press rows often carry price targets and share moves: leave them out. Inspect `query_interpretation`: `mode` `unresolved`
   means the general feed came back, so mark that check partial (an empty
   `query_interpretation.tickers` is normal with a ticker filter).
   Compare `query_interpretation.search.window_from`, when present, with
   the requested start. Qualify gaps and narrow crowded searches by ticker
   or date before clearing a company. Verify each lead concerns the issuer.
   Open `alphai_story(story_id)` for
   multiple publishers. For a single source, a preparing summary or
   `not_a_story`, open `alphai_article(uid)` and cite the source actually read.
6. **The week's biggest story per name, optional.** One search,
   `source_type=["gdelt"], min_relevance=8, collapse_stories=true`, one page.
   It is context for the reader, not evidence that a name is quiet.
7. **What is ahead.**
   - `alphai_earnings_calendar(tickers=[...], days_ahead=45, detail="full")`:
     the next confirmed report date, and from `previous_read` the guidance and
     `what_to_watch` the company set last time. A missing date means none is
     confirmed yet, not that there is no report.
   - `alphai_calendar(days_ahead=21, importance="high")`: FOMC, CPI, jobs and
     the other releases that move every name at once.
   - Dates found in the flags (a payment deadline, an investor day, a filing
     deadline) go here too.
8. **No list: market-wide sweep.** Call `alphai_news_search` with
   `source_type=["sec_form8k"]`, `min_relevance=1`, `from_date` 7 days back and one of
   `item="4.02"`, `"3.01"`, `"2.04"`, `"1.03"`, `"4.01"`, one item per call,
   then `event_type=["bankruptcy", "restructuring", "listing_notice"]` once.
   Report what turns up as "red flags filed this week" and offer a check-up
   of the user's own names.

## Reading a filing

For an 8-K, read `filing.items` when the filing block is present. A 6-K
has no SEC item codes and can return `filing=null`. Read the linked company
release and use `event.facts` when available. `event.also` can carry a
second event, such as a buyback announced alongside earnings. Attribute
the disclosure to the company and per-ticker sentiment to AlphAI. Resolve
disagreements from the filing itself.

**Red flags: the name goes under "Needs a look".** Most serious first:
1. A missed interest or principal payment, or a default (read from the title
   and summary; `event.type` can be `other`).
2. Item 1.03 or `event.type` `bankruptcy`: bankruptcy or receivership.
3. Item 4.02: earlier financial statements can no longer be relied on. From
   the press: a late 10-Q or 10-K, or a material weakness in controls.
4. Item 2.04: an event that makes debt due early. Item 2.06: a material
   impairment.
5. Item 3.01 or `event.type` `listing_notice`: a delisting or deficiency
   notice from the exchange.
6. Item 4.01: the auditor changed (say whether it resigned or was dismissed,
   if shown). Item 1.05: a cybersecurity incident.
7. From the press: a regulator, prosecutor or legislature investigating, or a
   going-concern warning.
8. An abrupt CEO or CFO exit (item 5.02 with "resigned", "terminated" or
   "effective immediately", or no successor named).
9. `event.type` `restructuring` (item 2.05: exit and layoff costs).
10. `event.type` `guidance_update` with negative facts: guidance cut, or a
    provision or charge raised.
11. `event.type` `offering` or item 3.02: new shares sold. A proposed
    convertible "may dilute" once converted; say it that way.
12. `event.type` `m_and_a` with `stage` `terminated`, when the name was the
    company to be acquired.

**Tailwinds.**
- `event.type` `buyback`: a new or larger repurchase, with the amount.
- `event.type` `dividend` when the facts show a raise or a special dividend.
- `event.type` `guidance_update` with positive facts.
- `event.type` `m_and_a` where the name is the target and the facts carry a price.
- `event.type` `contract_award` or `clinical_regulatory` with positive facts.
- Insider buying from step 4.

**Worth knowing, one line each:** a planned succession (a CFO handover with
the outgoing officer staying on), a merger that ended without the name being
the target, any other filing scored 8 or more that fits nowhere above.

**Routine, not worth a line:** shareholder vote results (5.07), bylaw
changes (5.03), exhibits only (9.01), plan adoptions, an unchanged dividend,
a debt issue or refinancing at an investment-grade company.

When `event.verified` is false, extraction may be pending or some details
may have failed verification. Use the facts present, check important
amounts and deadlines against the linked filing, and call them unverified
when you cannot. A late 10-Q or 10-K known only from the press is "reported
by the press; check EDGAR", since AlphAI does not carry those forms.

## Output

Lead with a two-line verdict for the list, then the detail. Keep it to two
screens.

- **Header**: date · number of names · the window · "filings, insider
  trades, red-flag news, calendar".
- **Needs a look**: one block per flagged name, most serious name first.
  Each flag: what was filed or reported · date · the fact that matters
  (amount, deadline, who left) · link.
- **Tailwinds**: name · what happened · amount or count.
- **Insiders**: cluster or large single buys; sales the insider chose to make
  (with "a sale is not bearish by itself"); or "nothing notable".
- **Worth knowing**: the one-liners.
- **Quiet** requires a recognized symbol and completed filing, insider and press checks for that
  ticker across the requested window, with no qualifying flag or unopened
  material lead. State the score thresholds used. Put missing history,
  unresolved symbols, unfinished pagination, unread material leads and
  unavailable checks under **Partial**, naming the affected ticker and check.
- **Ahead**: earnings dates with one `what_to_watch` line each, company
  deadlines from the flags, then the macro dates.
- **Limits** names the window, completed searches and any material leads
  still awaiting verification. Frame the findings as financial research.

## Guardrails

- A screen, not a call. Never say buy, sell, hold, a price target or a
  position size. Don't repeat analysts' price targets or share-price moves as
  numbers. Say what was filed and why a reader might look closer.
- Never fill a fact in from a headline. A press lead that rests on one
  outlet is "reported by <outlet>", not established.
- An insider sale is not bearish by itself. Count a sale as a choice only when
  `insider.decision` is `discretionary`.
- AlphAI covers 8-K, 6-K and Form 4, not 10-K, 10-Q or 13F. If the user asks
  about an annual report or fund holdings, say so.
- Free allows 20 tool calls per minute and 100 per day. Busy names can use
  several pages in just one search. Prioritize material SEC filings and
  reserve calls for opening leads. Cite the filing, story or publisher beside
  each material finding.
- An empty result is normal for a quiet month. Don't pad.
