---
name: insider-conviction
description: Find recent clusters of open-market insider buying with AlphAI and compare them with news published before, during and after the trades. Use for insider buying after good or bad news, or to investigate a specific company's cluster purchases.
---

# Insider conviction

Find issuers where at least three independent insiders bought shares and
show what was public when buying began. Use the connected AlphAI tools.
If they are unavailable, give the connection instructions at https://alphai.io/mcp.

## Find the buying

1. On Free, or when the tier is unknown, call
   `alphai_insider_clusters(days=30, min_buyers=3, sort="recent", limit=10)`.
   With a known Basic or Pro account, use `days=90, sort="buyers"`.
   For one company, pass `symbol`. A smaller explicit request can use a
   smaller limit. A populated `next_cursor` means more clusters exist.
2. Use the default `open_market` pattern. Read the rows in `buyers_detail`
   with `role="independent"`. Report `buyers`, the sum of `usd` over those
   independent rows (`total_usd` also counts plan-like and other excluded
   buyers), and the CEO or CFO by name if present. Titles are free text:
   an interim, acting or co-CEO or CFO counts. Qualify an incomplete value
   (`value_partial`). Excluded buyers (`pattern_reasons`) need a mention
   only when they change the reading.
   If a fund or holding company accounts for most of the known amount, name
   that holder and its role. Cite the first and last Form 4 from `filings_detail[].sec_url`.
3. Use the earliest `first_date` and latest `last_date` among those independent
   buyers. The date filter on the cluster tool uses `known_at`, when the
   latest filing reached EDGAR. Give the actual **trade dates** in the report.

## Read the timeline

Use the 14 calendar days immediately preceding the **first** independent
purchase for the label. Compare publication timestamps on the
`America/New_York` calendar with Form 4 transaction dates.

| Period | Publication dates | Use in the answer |
|---|---|---|
| Before | From first trade minus 14 days through the day before the first trade | Evidence for the label |
| During | First trade date through last trade date, inclusive | Dated context. Intraday trade order is unknown, so a release after the close on the first trade date stays here; say it came after that day's trades. |
| After | Following the last trade date, through the report's as-of time | Later developments |

Search the cluster tickers together with `alphai_news_search`. Use
`source_type=["gdelt","sec_form8k","sec_form6k"]`, `min_relevance=7`,
`collapse_stories=true`, `detail="compact"` and `page_size=20`. Set `from_date`
to the earliest required window start or the archive floor, whichever is later,
and `to_date` to the as-of time; the archive floor is the as-of time minus
the plan's history. News history is 30/90/180 days on
Free/Basic/Pro. Use Free depth if the tier is unknown and disclose that assumption.

Follow up to five shared pages. If a cursor remains, use a narrower
ticker/date search for missing context when budget permits. Track completeness
for each ticker's **before** window. Mark it **Partial** if the archive clips
that window, a search is truncated, a material lead is unread or a quota
interrupts the check. If the entire before window predates the archive,
report **Outside archive**. Retain dated during/after evidence in either case.
On a minute 429, resume after `Retry-After`. On a daily limit, return what
was checked. Free allows 20 tool calls per minute and 100 per day.

For a batch, a local client can use the optional `scripts/timeline.py`
helper. Give it a JSON object on stdin with a `cluster` from the cluster
tool, `items` from the issuer's verified search hits, an ISO timestamp
`archive_floor` and a boolean `search_complete` for the before window. It
groups news UIDs by the dates above. A chat client can apply the table directly.

Check the issuer and the original publication date. For a material story
with multiple publishers open `alphai_story(story_id)`. For one outlet, a
preparing summary or `not_a_story`, open `alphai_article(uid)`. Cite the
actual filing, publisher or story. A dated recap may describe an older event.

## Label and rank

Use **Buying into bad news** for a material negative disclosure before the
first trade, **Buying after good news** for a positive one, and **Mixed** for
conflicting evidence. Prefer disclosed facts, such as a guidance cut or
contract, to sentiment scores. Use **Quiet** only when the before window was
fully checked and had no qualifying news at the relevance floor used; name
that floor. If coverage is partial, report
the evidence found with the **Partial** qualifier. With no visible evidence
and incomplete coverage, the result is **Partial** alone.

Order the displayed runs by independent buyer count, then CEO or CFO
presence among the buyers, then independent dollars. Break exact ties with
buying into bad news first. On Free, a before window can be checked in full
only when the first purchase falls within about the last 16 days, because
the news archive is 30 days. Say so in the opening line, list the fully
checkable runs first in the order above, then the rest. Give the selection, date window, number shown and presence of further
clusters. For each issuer give the purchase evidence, label and linked dates
for material news before, during and after. On request, add confirmed
earnings dates with one `alphai_earnings_calendar` call. Keep conclusions
descriptive. Trade motives, returns, investment advice, price targets and
share-price moves are outside the scope of this research screen: do not
quote them as numbers.
