---
name: back-from-break
description: Catch up on a saved AlphAI watchlist or named tickers after an absence. Use when someone asks what they missed since Friday, over a holiday, or between two dates and wants the material developments and next confirmed dates.
---

# Back from break

Tell a returning reader what changed, when it became public and what happens
next. Use the connected AlphAI tools. If unavailable, give the connection
instructions at https://alphai.io/mcp.

1. Resolve the requested start and end to timestamps using the user's stated
   timezone. For a bare US market date, use midnight in `America/New_York`;
   include the whole end date up to the present. "Since Friday" starts at
   midnight on the most recent Friday; "since Friday's close" starts at
   16:00 `America/New_York` that day. For a window ending now, omit
   `to_date`. With no dates, use the last seven days. Print the actual
   window and timezone.
2. For the **saved watchlist** and a window ending now of at most 168 hours,
   call `alphai_watchlist_brief(hours=H, limit=20)`. Round H up to a whole
   hour (minimum 1) and discard rows before the requested start. Combine the
   separate `events` and `filings` sections. Attribute a row to its
   `matched_tickers`. Read `events_truncated`, `filings_truncated`,
   `unknown_tickers` and `upcoming_earnings`.
3. For **explicit tickers**, a longer absence or a historical end date, use
   `alphai_news_search(tickers=[...], from_date=..., to_date=..., collapse_stories=true, min_relevance=4, detail="compact", page_size=20)`.
   If the user asked for the saved list, obtain its symbols from
   `alphai_watchlist_brief(hours=1, limit=1)`. An empty saved list needs
   tickers from the user. Resolve ambiguous company names with `alphai_tickers(q=...)`.
   For explicit lists, restrict every search and calendar call to those names.
4. Follow `next_cursor` with the original filters. If one ticker fills the
   pages (a company in the headlines can bury the rest), search the other
   tickers again without it, with the same filters, and finish the busy
   ticker on its own; repeat if another ticker then fills the pages. A
   search with a changed ticker list starts fresh, without the old cursor.
   A raised `min_relevance` for a busy ticker is a coverage limit: say so. If a brief section is
   truncated, fill that section with a date-bounded paginated search
   (press for news, SEC source types for filings), or disclose the remaining
   gap. Respect the plan's news archive of 30/90/180 days. If the plan is
   unknown and the request exceeds 30 days, qualify the coverage. On a
   minute 429 resume after `Retry-After`. On a daily limit report partial
   coverage for the affected window and tickers.
5. Group the same news event across outlets and tickers using `story_id`.
   Keep separately disclosed Form 4 transactions distinct by `uid`.
   Open the strongest evidence with `alphai_story(story_id)` or
   `alphai_article(uid)` for a filing, a single outlet or a story whose
   summary is still `preparing` (open its representative `uid` instead).
   Give each material change one dated line, its significance to the issuer,
   and a source link. Distinguish the date of the event from the publication
   date when a new story revisits earlier news.
6. For a catch-up ending now, use the brief's upcoming earnings or
   `alphai_earnings_calendar(tickers=[...], days_ahead=30)`; it lists the
   names AlphAI follows for earnings, not every company. Include confirmed
   dates and any company deadline in a linked filing. For a historical end
   date, show only forward dates already disclosed by then.

Lead with the two or three developments most worth reading. Name tickers
with no material item in fully checked coverage, and identify any gaps
separately. A missing calendar date means AlphAI has no confirmed date.
Keep the answer to a short research brief with sources. Never quote
analysts' price targets or share-price moves as numbers, and never say buy,
sell or hold: report what was filed or reported and why a reader might look
closer.
