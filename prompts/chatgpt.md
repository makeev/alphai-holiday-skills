# Copy-paste versions for ChatGPT, Grok and other MCP clients

ChatGPT and most other chat clients have no skills. These prompts carry the
same steps as the two skills in a form you paste into a chat with the AlphAI
connector on. Replace `<TICKERS>` with your list.

## Portfolio check-up

```
Use the AlphAI connector to run a check-up of these stocks: <TICKERS>.
Window: the last 30 days.

1. List every SEC 8-K and 6-K for all of them in one alphai_news_search call
   (tickers=[...], source_type=["sec_form8k","sec_form6k"], min_relevance=1,
   detail="compact"); page through next_cursor. Then run the same search with
   event_type=["offering","bankruptcy","restructuring","exec_change",
   "guidance_update","listing_notice"] and once with
   event_type=["buyback","dividend","m_and_a","contract_award",
   "clinical_regulatory"].
   Open the hits with alphai_article to read filing.items and event facts.
2. Red flags: items 4.02, 4.01, 3.01, 2.04, 2.06, 1.03, 1.05; missed
   payments; offerings; guidance cuts; a CEO or CFO leaving. Tailwinds:
   buybacks, dividend raises, guidance raised, the company being acquired.
   Do not filter by relevance score.
   Also open any filing with actionability "high" or score 8+ that is not
   plainly routine. Exchange listing notices are red flags.
3. Press red flags by text search over all names (collapse_stories=true,
   min_relevance=6): query="investigation subpoena probe lawsuit", then
   "delayed filing material weakness restatement going concern auditor",
   then "recall guidance cut downgrade default". Read search_match.context;
   check each lead is about the same company.
4. Insiders: alphai_news_search with source_type=["sec_form4"],
   min_relevance=4. For names with purchases, alphai_insider_clusters(
   symbol=..., days=30). For the five largest sellers, count only
   alphai_insider_news(decision="discretionary").
5. Ahead: alphai_earnings_calendar(tickers=[...], days_ahead=45,
   detail="full") and alphai_calendar(days_ahead=21, importance="high").

Answer with: Needs a look (per name, the filing, date, key fact, link),
Tailwinds, Quiet names on one line, and Ahead. No buy/sell calls, no price
targets, no price moves as numbers.
```

## Insider conviction

```
Use the AlphAI connector. Call alphai_insider_clusters(days=30,
min_buyers=3, sort="recent", limit=10) on a Free plan (sort="buyers",
days=90 on Basic or Pro). For each run, take the median of the buyers'
first_date as its anchor. Skip runs anchored before the plan's news archive
(30 days back on Free) and list them on one line. In one alphai_news_search
call over the rest (source_type=["gdelt","sec_form8k","sec_form6k"],
min_relevance=7, collapse_stories=true, detail="compact", from_date 14 days
before the earliest anchor), read what came before each run, then open the
main story or article for each to get its tone. Drop stories about an
unrelated company that shares the ticker.

Label each run: buying into bad news, buying after good news, mixed, or
quiet. Rank by number of insiders, then a CEO or CFO among them, then
dollars. For each: ticker, company, insiders, total, dates, label, one line
on the news before (date and link) and anything material after.
Finish with the pattern across the list. No buy/sell calls, no price
targets, no price moves as numbers; say it is a research screen.
```
