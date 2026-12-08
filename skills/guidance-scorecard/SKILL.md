---
name: guidance-scorecard
description: Compare a company's own prior guidance with its subsequently reported results using AlphAI earnings reads and SEC filings. Use when someone asks whether management delivered on an outlook or which guided metrics came in above, within or below range.
---

# Guidance scorecard

Compare what management guided for a fiscal period with what it subsequently
reported. Use the connected AlphAI tools. If unavailable, give the connection
instructions at https://alphai.io/mcp.

1. Resolve the company and fiscal period. Call `alphai_earnings(ticker=...)`
   once per requested company. Choose the specified period, or the latest
   reported period by default. Rows may cover a sibling share class. Identify
   the actual reporting issuer. If `unknown_ticker` is set, resolve the name
   with `alphai_tickers(q=...)`. An empty `reports` list means there is no
   published read to score.
2. Use `reports[].analysis.vs_prior_guidance` as candidates. Each row has
   `metric`, `prior_guidance`, `actual` and `verdict`. Identify the **earlier**
   release that set the outlook and the **later** release that supplied
   the actual. Open both by their `uid` with `alphai_article` and take the
   source links from `filing.exhibit_url` when present, otherwise `url`.
   Read the corresponding company tables or exhibits to establish the
   basis and period. Identify unavailable source evidence in the answer.
3. For every comparison check the outlook's target period, metric definition,
   GAAP or adjusted basis, currency, unit and scale against both releases.
   One release can guide for a quarter and a full year in the same paragraph.
   Verify each metric's own period. A full-year margin outlook and a quarterly
   margin actual are **Not comparable**, even if the returned verdict says
   "above". Treat segment/consolidated and per-share/total mismatches likewise.
4. If the comparison array is empty, the earlier read's `analysis.guidance`
   and the later read's `analysis.key_metrics` may still support a direct
   comparison. Use it only when both figures and their bases are explicit.
   With no earlier read, look for a company outlook inside the news archive
   with `alphai_news_search(tickers=[...], event_type=["guidance_update"])`
   before saying none was given. Missing prior guidance, unavailable
   evidence or unmatched periods get a stated reason. Keep analyst consensus and the newest forward outlook out
   of the scorecard.
5. Report **Above**, **In range** (inclusive endpoints, or met a point target),
   or **Below** only for corroborated comparable figures. An "approximately"
   guide is a point target met when the reported figure rounds to it at the
   guide's precision. For one-sided or qualitative guidance use the
   company's wording and state what can be established. Describe numerical
   direction precisely: a cost below guidance is a lower cost than guided.
6. When the release itself quantifies an item behind a beat or a miss, such
   as an investment gain, a one-off charge or an acquisition's
   contribution, give that amount under the table and say whether the
   assessment holds without it.

Give the issuer, fiscal period and dates of both releases. Use one row per
metric with its basis, earlier guidance, reported figure and assessment.
Link both filings. Put exclusions and their reasons immediately below the
table. If comparisons are unavailable, a short sourced explanation is the
complete answer. Frame the findings as research about the reported period.
Never quote analysts' estimates, price targets or share-price moves as
numbers, and never say buy, sell or hold.
