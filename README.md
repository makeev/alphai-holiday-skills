# AlphAI holiday skills

Two [Claude Code](https://docs.anthropic.com/en/docs/claude-code) skills for
the [AlphAI](https://alphai.io) MCP server, plus copy-paste prompts for
ChatGPT and other chat clients. Both run on the Free plan.

> Status: draft for review. Not published yet.

| Skill | Ask it | What you get |
|---|---|---|
| **portfolio-checkup** | "Run a year-end check-up of AAPL, NVDA, CABO…" | For every name, the SEC filings, insider trades and red-flag press of the last 30 days, sorted into *needs a look*, *tailwinds* and *quiet*, then the earnings and macro dates ahead |
| **insider-conviction** | "Where are insiders buying the dip?" | Companies where three or more insiders bought their own stock on the open market, each run labelled by the news before it: buying into bad news, after good news, mixed or quiet |

Both skills read filings and news, not prices. They say what was disclosed
and never what to buy or sell.

## 1. Connect the AlphAI MCP

```bash
claude mcp add --transport http alphai https://mcp.alphai.io/mcp
```

Claude Code opens your browser for OAuth on first use. On a machine without a
browser, use an API key from [alphai.io/account](https://alphai.io/account):

```bash
claude mcp add --transport http alphai https://mcp.alphai.io/mcp \
  --header "Authorization: Bearer ak_live_YOUR_KEY"
```

Other clients (Claude Desktop, Cursor, VS Code, Gemini): see
[alphai.io/mcp](https://alphai.io/mcp).

## 2. Install the skills

```bash
# every project on this machine
cp -r skills/* ~/.claude/skills/

# or one project, checked in for your team
mkdir -p .claude/skills && cp -r skills/* .claude/skills/
```

Then just ask. Claude picks the skill when your request matches its
description.

## 3. ChatGPT and other clients

No skills there. Paste a prompt from [`prompts/chatgpt.md`](prompts/chatgpt.md)
into a chat with the AlphAI connector on.

## What it costs on Free

The Free plan gives 100 MCP calls a day and 30 days of news history.

- **portfolio-checkup**: about 25 to 35 calls for 15 names. For more than 20
  names, run it in two halves.
- **insider-conviction**: about 8 to 14 calls for 10 runs of buying. On Free
  only runs that began in roughly the last two weeks can be labelled in full;
  older ones are listed on one line, because the news before them is outside
  the 30-day archive. Basic and Pro see 90 and 180 days.

## Examples

Answers assembled from live data on 7 December 2026:

- [`examples/portfolio-checkup-2026-12-07.md`](examples/portfolio-checkup-2026-12-07.md)
- [`examples/insider-conviction-2026-12-07.md`](examples/insider-conviction-2026-12-07.md)

## Disclaimer

AlphAI output is AI-generated financial information for research, not
investment advice. Insiders can be wrong, and a filing is not a forecast. See
[alphai.io/terms](https://alphai.io/terms).

## License

MIT
