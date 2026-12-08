---
name: insider-conviction
description: Find companies where several insiders bought their own stock on the open market recently and put each run of buying next to the news that came before it — buying into bad news, buying after good news, or quiet accumulation — using the AlphAI MCP. Use when the user asks "where are insiders buying the dip?", "insider buying after bad news", "show me insider conviction buys", "which insiders are putting their own money in?", or wants trade ideas from insider buying with the context behind it.
---

# Insider conviction

Several directors and officers buying their own company's stock on the open
market, in the same few days, is one of the few signals a public filing gives
for free. On its own it says little: the useful question is *what were they
buying into*. This skill finds the runs of buying and reads the news around
each one.

It is a research screen. It does not forecast returns and it does not say
what to trade.

## Before you start: how far back you can see

News search clips to the plan's archive without an error: 30 days on Free,
90 on Basic, 180 on Pro. The **archive floor** is today minus that many days.
The label for a run needs the 14 days of news before it, so on Free only runs
that began in about the last two weeks can be labelled in full. That is why
step 1 sorts differently on Free.

## Steps

1. **Find the runs of buying.**
   - Free: `alphai_insider_clusters(days=30, min_buyers=3, sort="recent", limit=10)`,
     newest first, so the runs you can label come first.
   - Basic and Pro: `alphai_insider_clusters(days=90, min_buyers=3, sort="buyers", limit=10)`.
   - One company: `symbol="<SYM>"`.
   Keep `limit` at 10: each row carries every filing and news link, and 20
   rows come to about 75,000 characters, more than many clients accept in one
   result. `next_cursor` set means more runs exist; say so.
   The default `open_market` view already drops IPO and PIPE allocations,
   employee plan lots and duplicate filings. A counted buyer is an officer, a
   director or a 10% holder who bought on the open market.
2. **Read each run from `buyers_detail`** (rows with `role` `independent`):
   - each buyer's `title`, `first_date`, `usd` and the officer, director and
     10%-owner flags. Name the CEO and CFO if they bought.
   - If one buyer that is a fund or holding company (a 10% holder, not an
     officer or director) put in more than half the dollars, say so: it is a
     large holder adding, not management.
   - The run's **anchor date** is the median of the buyers' `first_date`
     (with an even number of buyers, the earlier of the two middle dates).
     Insiders often start buying two or three days after results lift their
     trading blackout, and the median keeps one early buyer from moving it.
   - `days` counts when the filings reached EDGAR (`known_at`), so a trade
     can be older than the window. Give the trade dates.
3. **Drop the runs you cannot read.** A run whose anchor date is before the
   archive floor has none of its context visible. List those on one line at
   the end ("older runs, context outside the archive: ...") instead of
   labelling them. A run anchored less than 14 days after the floor is
   labelled from what is visible and marked "(partial)".
4. **Read the news around the rest, all names in one search.** Call
   `alphai_news_search(tickers=[<the run tickers>], source_type=["gdelt", "sec_form8k", "sec_form6k"], from_date=<earliest anchor minus 14 days, or the floor if later>, min_relevance=7, collapse_stories=true, detail="compact", page_size=20)`
   and follow `next_cursor` for up to five pages. A name absent from a
   search that ran out simply had nothing scored 7 or higher.
5. **Check each story is about the same company.** A ticker can collide with
   an unrelated company's name: an airline and a trucking firm can share
   three letters. Drop such a story. A story about the company's own
   subsidiary or affiliate stays.
6. **Read the tone of the main story before each run.** Compact titles are
   often neutral ("Results of Operations and Financial Condition"). For each
   run take the most relevant story in its 14-day window and open it:
   `alphai_story(story_id)` when `sources_count` is 2 or more, otherwise
   `alphai_article(uid)`. If `alphai_story` answers `not_a_story`, open the
   article. Take the tone from the facts first (guidance lowered, a miss, a
   recall, a contract), and from `ticker_takes` or `ticker_analysis` second.
   When the facts and the model's read disagree, label it mixed and quote
   the fact.
7. **Label each run** by the stories in the 14 days before its anchor date:
   - **Buying into bad news**: an earnings miss, a guidance cut, a lost
     customer or dispute, a recall, a downgrade or several analyst target
     cuts, a selloff the press covered, a dilutive offering. This is the label
     most readers want.
   - **Buying after good news**: a beat, raised guidance, a contract, an
     approval, an acquisition the market liked.
   - **Mixed**: good results and analyst cuts in the same days (common after
     earnings), or facts and the model's read pointing different ways.
   - **Quiet**: nothing scored 7 or higher in a window that was fully
     visible.
   A story that came out while the buying was going on, including after the
   close on the day of the last buy, is stated with its date as "during".
   Then one line on anything material published after the last buy (a deal,
   an activist stake, a strategic review): dates only. Insiders buy within
   the rules, and the timeline is not an accusation.
8. **Optional.** For the next catalyst, call
   `alphai_earnings_calendar(tickers=[...], days_ahead=45)` once.

## Ranking

Order the runs you labelled by:
1. independent buyers (`buyers`), more first;
2. then a CEO or CFO among them;
3. then `total_usd`;
4. at an exact tie on all three, "buying into bad news" first.

## Output

- **Header**: date · "open-market insider buying, filings that reached
  EDGAR in the last 30 days (90 on Basic and Pro), 3+ insiders" · how many
  runs are shown and whether more exist · the archive the labels could see
  (for example "news since 7 Nov, Free plan").
- **One block per run**, in ranking order:
  `TICKER · Company` · N insiders (CEO and CFO by name if present; a large
  holder if it dominates) · total $ · trade dates · **label** · one line on
  the news before it, with the date and a link · "during" and "after" lines
  if any · next report date if fetched.
- **Older runs**: the one line from step 3, if any.
- **The pattern**: two or three sentences on what the list has in common.
- **Limits**: "Form 4 filings and news only, no prices; insiders can be
  wrong and often buy early; not investment advice."

## Guardrails

- A screen, not a call. Never say buy, sell, a price target, an entry or a
  position size, and don't repeat analysts' price targets as numbers: say
  "analysts cut their targets".
- Don't quote share-price moves as numbers. Describe what happened: "sold off
  after weak guidance".
- Insider buying can be small next to an insider's pay or holdings, and a
  director buying for the first time can be a formality. Say what the filing
  shows: who, how much, when.
- Clusters start in August 2025 (`meta.coverage_since`).
- Budget: 10 runs take about 8 to 14 calls of the Free 100 a day, most of
  them the step-6 opens.
- An empty list in a quiet week is a real answer.
