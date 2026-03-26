# Onboarding Prompt

This is a first-run setup workflow. The user has never configured this skill before. Walk them through the following steps interactively — ask questions, wait for answers, then proceed. Be conversational but efficient.

Let `SKILL_DIR` = the absolute path to the directory containing this file (already determined by the caller).
Let `USER_DATA` = `{SKILL_DIR}/user-data`

---

## Before You Start

Tell the user:

> **Welcome to Daily Briefing!** This is a one-time setup to customize your briefing. I'll ask you about your company, tools, priorities, and team. This takes about 10 minutes and makes every future briefing personalized to you.
>
> You can re-run this setup anytime by saying "reconfigure" when you invoke the briefing skill.

---

## Step 1: Company & Role

Ask the user:
1. "What company do you work at? What's their website URL?"
2. "What's your role or title?"
3. "What email address should I use for Google Workspace (Gmail, Calendar, Drive)?"

Detect the user's timezone from the system clock (run `date +%Z` and `date +%z` via Bash). Confirm it with them: "It looks like you're in [timezone] — is that right?"

Store answers for later. Move on.

---

## Step 2: Competitors

Ask: "Who are your main competitors? List as many as you know — names and URLs if you have them."

After they respond, offer: "Want me to search the web to find additional competitors in your space? I can look based on your company description."

If yes:
- Use web search to find competitors based on the company name, URL, and any description the user provided
- Search for terms like "[company name] competitors", "[industry] alternatives to [company name]"
- Present any new competitors found that weren't already listed
- Let the user confirm/edit the combined list

If no: proceed with their list as-is.

For each competitor, store: name, URL (if known), and any notes the user provides.

---

## Step 3: Priorities

Ask: "What are the 5 most important things you're working on this year? You can either:"
- "Share a link to a priorities document (Google Doc, Notion page, etc.) and I'll read it"
- "Or just list them here with a brief description of each"

If they share a doc URL:
- Read it using the appropriate tool (Google Workspace for Google Docs, web fetch for others)
- Summarize the priorities you found and confirm with the user
- Store the URL for periodic re-reading

If they list manually:
- Capture each priority with its description

For each priority, ask: "What other names or terms might people use when discussing [priority] in Slack or email? For example, a project called 'Customer Portal' might also be called 'self-service', 'client dashboard', etc."

Store aliases for each priority.

Tell them: "We'll review these priorities regularly to keep them current."

---

## Step 4: Tool Confirmation

Present the supported tools and ask which they use:

> The briefing can pull data from several sources. Which of these do you use?
>
> 1. **Gmail** (via Google Workspace) — email triage and follow-up tracking
> 2. **Google Calendar** (via Google Workspace) — meeting prep and scheduling context
> 3. **Google Drive** (via Google Workspace) — recently modified docs and comments
> 4. **Slack** — channel monitoring, DMs, and thread tracking
> 5. **Granola** — meeting notes and transcripts
> 6. **Clay CRM** — contact notes and relationship tracking
>
> Just tell me which ones you use (e.g., "1, 2, 3, 4" or "all except Granola and Clay").

For each confirmed tool, **test connectivity**:
- Gmail: try `search_gmail_messages` with a simple query (e.g., last 1 day, limit 1)
- Google Calendar: try `get_events` for today
- Google Drive: try `search_drive_files` with a recent date filter
- Slack: try `slack_search_public` with a simple term
- Granola: try `list_meetings` with a small limit
- Clay CRM: try `get_user_information`

If a tool test fails, inform the user: "I couldn't connect to [tool]. Make sure the [tool] MCP server is configured and try the setup again, or I can skip [tool] for now and you can add it later by reconfiguring."

Let the user decide whether to skip or troubleshoot each failing tool.

---

## Step 5: Slack Channels (if Slack is confirmed)

Ask: "Which Slack channels are most important for you to monitor? These are the channels where decisions get made, urgent issues surface, or your team communicates."

Then offer: "Want me to search your Slack workspace to find channels you're most active in? I can suggest channels based on your recent activity."

If yes:
- Search Slack for the user's recent messages across channels (last 30 days if possible)
- Identify channels where the user posts most frequently
- Present the top 10-15 channels ranked by activity
- Let the user confirm which ones matter and add any missing ones

For each confirmed channel, ask whether it's **high priority** (check every briefing, decisions happen here) or **medium priority** (check periodically, good to know about activity).

---

## Step 6: People Discovery

Tell the user: "Let me scan your recent communications to identify the people you interact with most. This helps me prioritize emails, meetings, and Slack messages in your briefing."

Run discovery in parallel across all confirmed tools:

- **Gmail** (if enabled): Search sent mail from the last 30 days. Extract frequent recipients. Count emails per recipient.
- **Google Calendar** (if enabled): Search meetings from the last 30 days. Extract frequent attendees. Count meetings per person.
- **Slack** (if enabled): Search for the user's recent DM conversations. Identify frequent DM partners.
- **Granola** (if enabled): Search recent meeting notes. Extract names that appear frequently.
- **Clay CRM** (if enabled): Get recent/important contacts.

After all discovery agents return:
- Deduplicate people across sources (match by email or name)
- Rank by total interaction frequency across all sources
- Present the top 15-20 people with context: "Name — appears in X emails, Y meetings, Z Slack DMs"

Ask the user to:
1. Confirm which people are important to them
2. For each important person, note their role and relationship (e.g., "my manager", "direct report", "key customer contact", "board member")
3. Flag any who should get **elevated priority** (their emails/messages always surface in the briefing)
4. Add anyone missing from the list

---

## Step 7: Email Task Generation & Ranking Calibration

Tell the user: "Now I'll scan your recent email to generate some initial to-do items and learn how you prioritize."

Search Gmail inbox and sent mail from the last 72 hours. Identify 5-10 items that look like tasks:
- Requests directed at the user (someone asking them to do something)
- Promises the user made in sent emails (committed to sending something, following up, scheduling)
- Emails with explicit deadlines or time-sensitive requests
- Action items from meeting follow-up emails
- Items from important people (identified in Step 6)

For each candidate task, present it with context:
> **Task [N]:** [Brief description of what needs to happen]
> - From: [sender/thread]
> - Context: [1-2 sentences about what was discussed]
> - Deadline: [if any mentioned]
>
> **How important is this? (1-5)**
> 1 = Not important / can ignore
> 2 = Low priority / nice to do eventually
> 3 = Medium priority / should do this week
> 4 = Important / should do in the next day or two
> 5 = Critical / needs attention today

After the user rates all items, analyze the ratings to derive a ranking methodology:

Look at which factors correlate with high vs low ratings:
- **Sender importance**: Did tasks from elevated-priority people get higher ratings?
- **Time sensitivity**: Did tasks with explicit deadlines get higher ratings?
- **Direct request**: Did direct asks ("Can you...") rate higher than FYI/informational items?
- **Priority alignment**: Did tasks related to their stated priorities (Step 3) rate higher?
- **Financial impact**: Did tasks involving money, contracts, or business outcomes rate higher?

Generate a weighted scoring rubric with factor weights that sum to 1.0. Present it:

> "Based on your ratings, here's how I'll prioritize future items:
> - [Factor]: [weight]% weight
> - [Factor]: [weight]% weight
> - ...
>
> For example, you rated [specific example] as a 5, which scores high because [explanation].
> You rated [specific example] as a 2, which makes sense because [explanation].
>
> Does this feel right? Want to adjust any weights?"

Let the user adjust. Store the final rubric.

---

## Step 8: Schedule Preferences

Ask the user about their work schedule:

1. "What time do you typically start work?" (default: 9:00 AM)
2. "What time do you typically stop?" (default: 5:00 PM)
3. "Any time blocks I should always respect as off-limits? For example: lunch hour, family time, gym, etc."

Store their responses. These are used to:
- Skip calendar events outside work hours in the briefing
- Understand when to focus the briefing (morning vs evening)
- Know what "after hours" means for this user

---

## Step 9: Generate Files

Now create all the user-data files.

### config.json

Write `{USER_DATA}/config.json` with this structure:

```json
{
  "version": 1,
  "created_at": "[current ISO timestamp]",
  "last_updated": "[current ISO timestamp]",

  "user": {
    "name": "[from step 1]",
    "email": "[from step 1]",
    "role": "[from step 1]",
    "timezone": "[from step 1]"
  },

  "company": {
    "name": "[from step 1]",
    "url": "[from step 1]",
    "description": "[brief description if gathered]"
  },

  "competitors": [
    {
      "name": "[name]",
      "url": "[url or null]",
      "notes": "[notes or null]"
    }
  ],

  "priorities": [
    {
      "name": "[priority name]",
      "description": "[brief description]",
      "aliases": ["[alias1]", "[alias2]"],
      "doc_url": "[URL or null]"
    }
  ],

  "tools": {
    "gmail": true/false,
    "google_calendar": true/false,
    "google_drive": true/false,
    "slack": true/false,
    "granola": true/false,
    "clay_crm": true/false
  },

  "slack_channels": [
    {
      "name": "#channel-name",
      "priority": "high" or "medium"
    }
  ],

  "important_people": [
    {
      "name": "[name]",
      "role": "[their role]",
      "email": "[email if known]",
      "relationship": "[relationship to user]",
      "priority": "elevated" or "normal"
    }
  ],

  "ranking_methodology": {
    "factors": {
      "sender_importance": 0.XX,
      "time_sensitivity": 0.XX,
      "direct_request": 0.XX,
      "priority_alignment": 0.XX,
      "financial_impact": 0.XX
    },
    "calibration_examples": [
      {
        "description": "[task description]",
        "user_rating": N,
        "computed_score": N.N
      }
    ],
    "notes": "[any patterns observed from the user's ratings]"
  },

  "preferences": {
    "briefing_time_focus": "3PM",
    "work_start_hour": N,
    "work_end_hour": N,
    "blocked_periods": [
      {
        "label": "[e.g., Lunch]",
        "start": "12:00",
        "end": "13:00"
      }
    ],
    "skip_solo_calendar_events": true,
    "no_fyi_tier": true
  },

  "email_triage_rules": []
}
```

### todo.md

Write `{USER_DATA}/todo.md` with the tasks from Step 7 that the user rated 3 or higher, organized by priority:

```markdown
# TO DO

Generated: [date]

## HIGH PRIORITY
[Tasks rated 4-5, one per line with context]

## MEDIUM PRIORITY
[Tasks rated 3, one per line with context]

## FOLLOW UP IN FUTURE
[Empty for now — items will be added here as they accumulate]
```

### completed.md

Write `{USER_DATA}/completed.md`:

```markdown
# COMPLETED

Items completed are moved here from TO DO with the completion date.
```

### briefing_context.md

Write `{USER_DATA}/briefing_context.md`:

```markdown
# Briefing Context

Persistent memory across briefing runs. Updated automatically after each briefing.

## Active Threads
[Multi-day topics being tracked across briefings]

## Sent Email Follow-Ups
[Outbound requests/promises being tracked for responses]

## Carryover Tracker
[Items that persist across briefings — escalate if still unresolved after 3+ runs]

## Competitor Intel Snapshot
[Recent notable competitor activity — avoids redundant research]

## Process Calibration Notes
[User feedback on briefing quality, preferences, and adjustments]

## Data Quality Notes
[Notes about tool reliability, data gaps, or workarounds]
```

---

## Wrap Up

Tell the user:

> **Setup complete!** Here's what I configured:
>
> - Company: [name]
> - Tools: [list of confirmed tools]
> - Priorities: [count] priorities tracked
> - Key people: [count] important contacts identified
> - Slack channels: [count] channels monitored
> - Initial to-dos: [count] tasks generated
>
> Run this skill anytime for your daily briefing. I'll learn and improve from your feedback after each run.
>
> To reconfigure, just say "reconfigure" when you invoke the briefing skill.

Then immediately proceed to run the first briefing by reading and following `{SKILL_DIR}/briefing_prompt.md`.
