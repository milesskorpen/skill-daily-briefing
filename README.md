# Daily Briefing Skill for Claude Code

A self-configuring daily briefing skill that synthesizes your email, calendar, Slack, meeting notes, CRM, and competitor landscape into a single actionable document. On first run, it interviews you to learn your tools, priorities, and team. Every run after that produces a personalized briefing.

## What It Does

**First run (onboarding):**
- Asks about your company, role, and competitors (with optional web search to find more)
- Learns your top priorities and how people refer to them in conversation
- Confirms which tools you use and tests connectivity
- Discovers your most important Slack channels and key people across all your tools
- Generates initial to-do items from your email and calibrates a prioritization model based on your ratings

**Every run after that:**
- Produces a synthesized briefing using a 4-phase parallel research pipeline
- Covers: to-dos, priority progress, calendar prep, email triage, sent email follow-ups, Slack highlights, Drive activity, CRM updates, and competitor intel
- Only includes sections for tools you've configured
- Learns from your feedback after each briefing to improve over time

## Supported Tools

The skill adapts to whichever MCP servers you have connected. All are optional except web search (always available):

- **Google Workspace** (Gmail, Calendar, Drive)
- **Slack**
- **Granola** (meeting notes)
- **Clay CRM** (contact management)
- **Web search** (competitor research)

At minimum, you need Gmail and Google Calendar for a useful briefing. The more tools you connect, the richer the output.

## Installation

**1. Clone into your Claude Code skills directory:**

```bash
git clone https://github.com/milesskorpen/skill-daily-briefing.git ~/.claude/skills/daily-briefing-generic
```

**2. Make sure you have at least one MCP server configured.**

The skill works best with Google Workspace and Slack MCP servers. Check your Claude Code MCP settings to confirm they're connected.

**3. Run the skill:**

```
/daily-briefing-generic
```

The first run walks you through a ~10 minute setup. After that, just invoke the skill whenever you want a briefing.

## Usage

**Get a briefing:**
```
/daily-briefing-generic
```

**Re-run setup** (if your tools, priorities, or team change):
```
/daily-briefing-generic reconfigure
```

The skill automatically determines whether to focus on today or tomorrow based on the time of day (configurable during setup).

## How It Works

The briefing runs a 4-wave parallel pipeline:

- **Wave 0** — Reads your local files (to-do list, completed items, briefing context, config)
- **Wave 1** — Launches parallel research agents for each enabled tool (Slack, email, calendar, Drive, competitors, CRM)
- **Wave 2** — Identifies cross-source topics and runs deep-dive agents to connect the dots
- **Wave 3** — A writer agent synthesizes everything into the final briefing document

After the briefing is written, it syncs your to-do list, stars important emails, updates the persistent context file, and asks for your feedback.

## File Structure

```
daily-briefing-generic/
  SKILL.md                    # Skill metadata and routing logic
  onboarding_prompt.md        # First-run interview workflow
  briefing_prompt.md          # Main briefing pipeline
  email_triage_rules.md       # Configurable email triage rules
  extract-tool-result.py      # Helper for parsing large tool results
  parse-calendar-events.py    # Helper for parsing calendar data
  .gitignore                  # Ignores user-data/
  user-data/                  # Created during onboarding (gitignored)
    config.json               # Your configuration
    todo.md                   # Active task list
    completed.md              # Completed tasks
    briefing_context.md       # Persistent memory across runs
    briefing.md               # Latest briefing output
```

## Onboarding Steps

The first-run setup covers:

1. **Company & Role** — name, URL, your title, email, timezone
2. **Competitors** — list yours, optionally search the web for more
3. **Priorities** — link a doc or list your top 5, with aliases for each
4. **Tool Confirmation** — which MCP servers you use, with connectivity tests
5. **Slack Channels** — which channels to monitor, with optional activity-based suggestions
6. **People Discovery** — scans your tools to find who you interact with most, asks you to confirm
7. **Email Task Generation** — pulls candidate tasks from recent email, asks you to rate 1-5, derives a prioritization model
8. **Schedule Preferences** — work hours and blocked time
9. **File Generation** — creates config, to-do, completed, and context files

## Customization

The skill improves over time through two mechanisms:

- **Feedback loop**: After each briefing, you can give feedback on sections, triage accuracy, missing items, or priority changes. Feedback updates both the config and calibration notes.
- **Periodic review**: Every two weeks, the skill prompts you to review your priorities and important people list.

You can also edit `user-data/config.json` directly to add competitors, adjust ranking weights, add email triage rules, or update your priority list.

## Requirements

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) CLI, desktop app, or IDE extension
- At least one MCP server configured (Google Workspace recommended as the baseline)

## License

MIT
