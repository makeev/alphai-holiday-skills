# AlphAI holiday skills

Four [Agent Skills](https://agentskills.io) for researching financial news and SEC filings with the AlphAI MCP server. Each workflow fits the Free plan. The same skill files work throughout the year.

| Skill | Try asking | Example answer |
|---|---|---|
| **Portfolio check-up** | “Check CABO, SFNC and LLY for red flags and upcoming deadlines.” | [Three-company check-up](examples/portfolio-checkup-2026-12-07.md) |
| **Insider conviction** | “Where have three or more insiders bought, and what was public before the first purchase?” | [Three clusters on Free settings](examples/insider-conviction-2026-12-08.md) · [Upbound timeline](examples/insider-conviction-2026-12-07.md) |
| **Back from break** | “What did I miss on my watchlist since Friday's close?” | [Two names after a weekend](examples/back-from-break-2026-12-08.md) |
| **Guidance scorecard** | “Did Salesforce deliver on its own Q3 revenue and EPS guidance?” | [Salesforce scorecard](examples/guidance-scorecard-2026-12-08.md) |

## Year-end 2026 calendar

Seasonal requests for the 2026/27 holiday break. The requests in the table above work in any week.

- **Before you sign off in December.** Portfolio check-up: “Check my names before I sign off for the holidays: December filings, insider trades, red flags and what is confirmed for January.” The skill reads your saved AlphAI watchlist. With none saved, add your tickers. On Free, December to date is inside the 30-day news archive.
- **Between Christmas and New Year.** Insider conviction: “Where have three or more insiders bought as the year closes?” On Free the screen looks back 30 days. The news before a purchase can be checked in full only when the buying began in about the last 16 days.
- **Monday, 4 January 2027.** Back from break: “What did I miss on my watchlist since Christmas Eve?” On Free, the 30-day news archive reaches back to Christmas Eve through 22 January 2027.
- **After a company reports its fourth quarter.** Guidance scorecard: “Did [company] deliver on its own guidance for the quarter it just reported?”

## Install in your agent

From the project where you want to use the skills, run the following command with Node.js 22.20 or newer. Keep the agent names you use. Add `-g` to install for your user account across projects. [Skills CLI](https://github.com/vercel-labs/skills)

```bash
npx skills add makeev/alphai-holiday-skills \
  --agent codex claude-code cursor github-copilot gemini-cli --skill '*'
```

You can also pass the absolute path to a local checkout in place of `makeev/alphai-holiday-skills`. For a manual project install, copy the individual folders under `skills/` into `.agents/skills/` for Codex or `.claude/skills/` for Claude Code. Create the destination directory first. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Claude Code skills](https://code.claude.com/docs/en/skills)

### Connect AlphAI

An installed workflow needs access to the AlphAI data tools. If your client already exposes `alphai_news_search`, try a request from the table. Otherwise connect the remote server over Streamable HTTP and sign in to your AlphAI account.

**Codex CLI**

```bash
codex mcp add alphai --url https://mcp.alphai.io/mcp
```

If Codex still needs authorization, run `codex mcp login alphai`. Open the project in Codex and try `$portfolio-checkup CABO SFNC LLY`. [Codex MCP setup](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)

**Claude Code**

```bash
claude mcp add --transport http alphai https://mcp.alphai.io/mcp
```

Open `/mcp` to authenticate, then try `/back-from-break` with your tickers and dates. For Cursor, VS Code, Gemini CLI and API-key authentication, use the client-specific connection instructions. [AlphAI MCP setup](https://alphai.io/mcp)

### ChatGPT and other chat clients

Connect the [AlphAI plugin in ChatGPT](https://chatgpt.com/plugins/plugin_asdk_app_6ac9df3f46e88191914f16c4af63ce64). You can use any workflow immediately by pasting its block and adding your question. These prompts are generated from the same files installed by the CLI. They also work in other chats with the AlphAI tools connected. [Copy-paste prompts](prompts/chatgpt.md)

## Coverage and limits

Free includes 20 MCP tool calls per minute, 100 per day and 30 days of news history. Basic and Pro provide 90 and 180 days of news, respectively. A busy ticker can fill several pages. The workflows report partial coverage when an archive boundary, unread evidence or a quota affects a result. A saved-watchlist catch-up of up to a week can often be answered with one brief and a few source reads. [AlphAI limits and coverage](https://alphai.io/mcp)

The examples use dated disclosures and link to their sources. The research describes what was filed or reported. It provides no trading recommendations. [Terms](https://alphai.io/terms)

## More AlphAI skills

A stock brief, an insider radar, a peer read-across, a market pulse and alert management for Claude Code are in [alphai-claude-skills](https://github.com/makeev/alphai-claude-skills).

## Contributing

Edit the canonical instructions in `skills/<name>/SKILL.md`. The “Try first” lines in the chat prompts are set per skill in `scripts/render_prompts.py`. Refresh the chat prompts and run the offline checks from this checkout. The tests use the Agent Skills reference validator, fixed publication and trading dates and sample search headlines.

```bash
python3 scripts/render_prompts.py
python3 scripts/render_prompts.py --check
uv run --no-project --with skills-ref==0.1.1 python -m unittest discover -s tests -v
```

[MIT license](LICENSE)
