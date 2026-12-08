# AlphAI holiday skills

Four [Agent Skills](https://agentskills.io) for researching financial news and SEC filings with the AlphAI MCP server. Each workflow fits the Free plan. The same skill files work throughout the year.

| Skill | Try asking | Example answer |
|---|---|---|
| **Portfolio check-up** | “Check CABO, SFNC and LLY for red flags and upcoming deadlines.” | [Three-company check-up](examples/portfolio-checkup-2026-12-07.md) |
| **Insider conviction** | “Where have three or more insiders bought, and what was public before the first purchase?” | [Three clusters on Free settings](examples/insider-conviction-2026-12-08.md) |
| **Back from break** | “What did I miss on my watchlist since Friday's close?” | [Two names after a weekend](examples/back-from-break-2026-12-08.md) |
| **Guidance scorecard** | “Did Salesforce deliver on its own Q3 revenue and EPS guidance?” | [Salesforce scorecard](examples/guidance-scorecard-2026-12-08.md) |

## Install in your agent

From the project where you want to use the skills, run the following command with Node.js 22.20 or newer. Keep the agent names you use. Add `-g` to install for your user account across projects. Installation from a private GitHub repository requires access to it. [Skills CLI](https://github.com/vercel-labs/skills)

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

## Contributing

Edit the canonical instructions in `skills/<name>/SKILL.md`. Refresh the chat prompts and run the offline checks from this checkout. The tests use the Agent Skills reference validator, fixed publication and trading dates, sample search headlines and a directory-package fixture.

```bash
python3 scripts/render_prompts.py
python3 scripts/render_prompts.py --check
uv run --no-project --with skills-ref==0.1.1 python -m unittest discover -s tests -v
```

To build a ChatGPT directory update, pass the existing AlphAI plugin source directory containing its release manifest, MCP configuration and assets. The command writes a versioned ZIP under `dist/`. The directory's upload and review are separate release steps. [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins)

```bash
python3 scripts/build_plugin.py --base /path/to/alphai-plugin-source
```

[MIT license](LICENSE)
