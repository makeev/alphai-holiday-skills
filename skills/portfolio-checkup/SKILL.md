---
name: portfolio-checkup
description: Run a check-up of a watchlist or portfolio with the AlphAI MCP — for every name, the SEC filings, insider trades and red-flag news of the last 30 days sorted into needs-a-look, tailwinds and quiet, plus the earnings and macro dates ahead. Use when the user asks for a "portfolio check-up", "year-end review of my stocks", "anything bad filed on my holdings?", "red flags in my watchlist", "what should I know before the new year about <tickers>", or wants a monthly health check of a list of names.
---

# Portfolio check-up

Go through a list of names the way a careful analyst would before a holiday
break: what each company told the SEC, what insiders did with their own
money, whether the press is reporting trouble, and what is scheduled next.
Sort it so the user first sees the names that need a look.

The check-up reads filings and news, not prices: it says what was disclosed,
never where a stock should go.

## Steps

Pass `page_size=20` and `detail="compact"` on every search unless a step says
otherwise, and follow `next_cursor` until a search runs out.

1. **Get the list.** Use the tickers the user gave (up to 50). With none,
   call `alphai_watchlist_brief(hours=168)` and take its `tickers`; an empty
   list means no saved watchlist, so ask for the names (company names are
   fine: resolve them with `alphai_tickers(q=...)`). If the user has no list
   at all, offer the market-wide sweep in step 8.
2. **Set the window.** `from_date` = 30 days before today: the Free archive.
   Search clips to the plan's archive without an error (Basic 90 days, Pro
   180), so widen it only on request and only on those plans.
3. **Filings.** Full SEC rows are large (twenty run to about 85,000
   characters), so list them compact and open only what matters.
   - Every filing: `alphai_news_search(tickers=[...], source_type=["sec_form8k", "sec_form6k"], from_date=<from>, min_relevance=1)`.
     Keep `min_relevance=1`: the score is not a filter here. Most 8-K titles
     name the SEC item ("Departure of Directors or Certain Officers…").
   - Risk events: the same search with
     `event_type=["offering", "bankruptcy", "restructuring", "exec_change", "guidance_update", "listing_notice"]`.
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
   The article carries `filing.items`, the `event` block and the per-ticker
   sentiment. Sort what you opened by "Reading a filing" below.
4. **Insider trades.**
   - All names at once: `alphai_news_search(tickers=[...], source_type=["sec_form4"], from_date=<from>, min_relevance=4)`.
     Titles read "<insider> bought / sold $X of <TICKER>" and give the
     filing date, not the trade date.
   - Buying: for each name with a purchase, call
     `alphai_insider_clusters(symbol=<SYM>, days=30)`. Several independent
     insiders buying is a tailwind; say how many and the total. A single
     purchase of $1M or more, or by the CEO or CFO, is worth one line too:
     open it with `alphai_article(uid)` and check the `insider` block shows
     an open-market purchase (transaction code `P`).
   - Selling: for the five names with the largest sales, call
     `alphai_insider_news(ticker=<SYM>, decision="discretionary", from_date=<from>, detail="compact")`.
     Only a `discretionary` sale gets a line; planned and tax sales are
     routine.
5. **Red flags in the press.** Some never reach an 8-K: a late 10-Q, a
   material weakness in controls, a regulator or prosecutor investigating, a
   going-concern warning, a recall. Search for them by text over all names:
   - `alphai_news_search(tickers=[...], query="investigation subpoena probe lawsuit", from_date=<from>, min_relevance=6, collapse_stories=true)`
   - the same with `query="delayed filing material weakness restatement going concern auditor"`
   - the same with `query="recall guidance cut downgrade default"`
   Each item carries `search_match.context`, a snippet of what matched; the
   search broadens, so read the items as leads. Check each is about the
   company on the list: a ticker can collide with an unrelated company's
   name. For a lead you use, take the facts from
   `alphai_story(story_id)` when `sources_count` is 2 or more; if it answers
   `not_a_story` or `summary_state` `preparing`, open the article instead and
   say the story rests on one outlet. Skip facts that are share-price moves
   or price targets.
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
   `source_type=["sec_form8k"]`, `from_date` 7 days back and one of
   `item="4.02"`, `"3.01"`, `"2.04"`, `"1.03"`, `"4.01"`, one item per call,
   then `event_type=["bankruptcy", "restructuring", "listing_notice"]` once.
   Report what turns up as "red flags filed this week" and offer a check-up
   of the user's own names.

## Reading a filing

Each opened 8-K or 6-K carries `filing.items` (the SEC item codes), an
`event` block (`type`, `stage`, `role`, `facts`) and in
`analysis.ticker_analysis` a per-ticker `sentiment`, which is AlphAI's read,
not the company's. Item codes and event facts are what the company filed;
quote them. Use the sentiment only to tell a good guidance change from a bad
one, and when it disagrees with the facts, go with the facts.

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

`event.verified` false means some facts were dropped because their quote was
not found in the filing. Say "some details did not pass AlphAI's check
against the filing" and quote only the facts that are present.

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
- **Quiet**: names with no flag in filings, insider trades or the red-flag
  searches, on one line. That is a result, not a gap.
- **Ahead**: earnings dates with one `what_to_watch` line each, company
  deadlines from the flags, then the macro dates.
- **Limits**: one line: the window, which searches ran, what was not opened,
  and "filings and news only, no prices; not investment advice".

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
- Budget: on Free a check-up of 15 names takes about 25 to 35 calls of the
  100 a day, most of them articles and sale checks. For a list longer than
  20, say so before starting, or check the names in two halves.
- An empty result is normal for a quiet month. Don't pad.
