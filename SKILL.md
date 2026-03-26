---
name: daily-briefing-generic
description: Prepares a comprehensive daily briefing by combining email triage, calendar, Slack, competitor intel, and more into a single actionable document. Self-configures on first run by interviewing the user about their tools, priorities, and team. Use this when the user asks for a briefing, morning update, or daily summary.
---

# Daily Briefing (Generic)

## Overview

This skill produces a comprehensive daily briefing tailored to any user. On first run, it interviews the user to learn about their company, tools, priorities, team, and work style. On subsequent runs, it uses that configuration to produce a synthesized briefing from all available data sources.

## How to Run

### Step 0: Determine the skill directory

The skill directory is the folder containing this SKILL.md file. All file references below are relative to this directory. Determine the absolute path to this directory first and use it for all subsequent file operations.

Let `SKILL_DIR` = the absolute path to the directory containing this file.

### Step 1: Check for existing configuration

Check if `{SKILL_DIR}/user-data/config.json` exists.

- **If it does NOT exist** (first run): Read and follow the onboarding workflow at `{SKILL_DIR}/onboarding_prompt.md`
- **If it DOES exist**: Read and follow the briefing workflow at `{SKILL_DIR}/briefing_prompt.md`
- **If the user says "reconfigure", "re-onboard", or "setup"**: Delete `{SKILL_DIR}/user-data/config.json` and follow the onboarding workflow

### Step 2: Read supporting files

Before running either workflow, also read:
- `{SKILL_DIR}/email_triage_rules.md` — generic email triage rules (needed for briefing)

## Key Files

Located in `{SKILL_DIR}/user-data/` (created during onboarding):
- `config.json` — user configuration (company, tools, priorities, people, ranking methodology)
- `todo.md` — active task list (synced with briefing action items)
- `completed.md` — completed tasks (used as filter)
- `briefing_context.md` — persistent memory across briefing runs
- `briefing.md` — output file (overwritten each run)

## Supported Tools

The skill adapts to whichever tools the user has configured. Possible tools:
- **Google Workspace MCP** — Gmail, Calendar, Drive, Docs
- **Slack MCP** — channel and DM search
- **Granola MCP** — meeting notes
- **Clay CRM MCP** — contact research and updates
- **Web search** — competitor research (always available)

## Core Requirements

- **Every invocation MUST update `briefing.md`.** Even if the briefing was recently run, the file must be updated with the current timestamp and any new information.
- **Never use markdown tables** — use lists and bullet points
- **Never include raw message IDs** — use sender/subject or links
- **Never use cached/stale data as fallback** — omit a section rather than present old data as current
- **Skip solo calendar events** (no other attendees)
- **No FYI tier** — only surface items where the user has a clear action
- **Filter completed items** before surfacing anything
- **Always paginate** through all Gmail results
