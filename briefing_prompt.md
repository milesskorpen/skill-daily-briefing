# Briefing Prompt

This is the main briefing workflow. It assumes `config.json` already exists in `{SKILL_DIR}/user-data/`.

Let `SKILL_DIR` = the absolute path to the skill directory (determined by the caller).
Let `USER_DATA` = `{SKILL_DIR}/user-data`
Let `CONFIG` = the parsed contents of `{USER_DATA}/config.json`

---

## Focus Day Determination

Please prepare a briefing document. The scope is based on when it is:
- During the weekend (Saturday or Sunday), focus on Monday
- After the user's `CONFIG.preferences.briefing_time_focus` time in their timezone (`CONFIG.user.timezone`), focus on TOMORROW (the next business day). This is non-negotiable. If it is past the focus time, the briefing title, calendar section, and all content must be for TOMORROW's date. Do NOT write a briefing for today when it is evening.
- Before the focus time on a weekday, focus on today

CRITICAL: Determine the focus day FIRST, before doing any research. State it explicitly at the top of your work: "Focus day: [DAY, DATE]". Every calendar pull, meeting prep section, and "Today's To-Dos" header must reference this focus day.

You will be updating the `{USER_DATA}/briefing.md` file. Always begin the briefing doc with the date/time it was generated.

FIRST TEST ALL KEY TOOLS that are enabled in `CONFIG.tools`. If they are not functioning, stop and alert the user to resolve them before proceeding.

---

## Phase 1: Gather Context (Wave 0 — main thread only)

The main thread reads only small local files. Larger documents are delegated to Wave 1 subagents.

**Build the "completed items filter":**
Read `{USER_DATA}/completed.md` and extract all items completed in the last 7 days into an explicit list. This is the **completed items filter** — it will be used throughout the entire briefing process to prevent surfacing items that are already done. Any action item, email, Slack thread, or task that matches a completed item must be excluded from the briefing (or noted as resolved, not actionable). Pass this filter list to every subagent.

**TO DO list:**
Read `{USER_DATA}/todo.md`. Note the current state — top priorities, waiting-on-others, due dates approaching, FOLLOW UP IN FUTURE items that may need promotion. This summary will be passed to the writer subagent.

**Briefing context (persistent memory):**
Read `{USER_DATA}/briefing_context.md`. Contains: active multi-day threads (don't re-derive what's already tracked), sent email follow-ups being tracked, carryover tracker (items that persist across briefings — escalate if still unresolved), competitor intel snapshot (skip re-researching recent news), and process calibration notes (user preferences for briefing quality). Use this to avoid redundant research and to escalate stale items.

**Configuration:**
Read `{USER_DATA}/config.json`. Load the user's company info, priorities, tools, channels, important people, ranking methodology, and preferences. All subsequent phases reference this config.

**Delegated to Wave 1 subagents (do NOT read in main thread):**
- `{USER_DATA}/briefing.md` → delegated to "previous briefing analyzer" subagent (returns carryover items only)
- Priority docs (if any `CONFIG.priorities[].doc_url` exists) → delegated to "priorities summarizer" subagent (returns bullet summary)

---

## Phase 2: First-Pass Research (Wave 1 — source-based agents)

Run these research streams in parallel. **Only launch agents for tools marked `true` in `CONFIG.tools`.** Each agent does moderately deep research — actually read messages, emails, and documents, not just surface titles. Each agent returns:
1. **Structured findings** — enough detail to be useful on their own
2. **Open questions** — things that need cross-source investigation
3. **Topic tags** — label each finding with a topic so the main thread can route to Phase 3 agents

### Slack (if `CONFIG.tools.slack` is true)

Search Slack for relevant activity in the last 48 hours. This means TWO types of searches:

1. **Mentions of the user and their own messages** — search DMs and key channels for messages where the user is mentioned or that they sent.

2. **Topic-based searches for each priority** — for each item in `CONFIG.priorities`, search using the priority name AND all its aliases. Product priorities often go by different names in conversation, so searching aliases is essential.

Key channels to always check: everything in `CONFIG.slack_channels`. For channels with `priority: "high"`, do a deeper review (read recent threads, not just search hits). For `priority: "medium"`, search-based review is sufficient.

### Email — Work (if `CONFIG.tools.gmail` is true)

Review the user's work email (`CONFIG.user.email`) using the email triage rules at `{SKILL_DIR}/email_triage_rules.md`.

Key triage inputs:
- `CONFIG.important_people` — people with `priority: "elevated"` get urgent treatment
- `CONFIG.ranking_methodology` — used for scoring borderline emails
- `CONFIG.priorities` — emails related to priorities get elevated
- `CONFIG.email_triage_rules` — user-specific rules from feedback

**Email starring:** After triage, star any email classified as urgent or important. Use `modify_gmail_message_labels` to add the `STARRED` label. Do NOT star noise emails. Only star/unstar emails currently in the inbox. The email subagent should return the list of message IDs to star along with its findings; the main thread applies the stars in Wave 4.

### Sent Email Follow-Up Tracker (if `CONFIG.tools.gmail` is true)

Search sent mail (`from:me`) for the last 48-72 hours. For each sent email, determine:
1. **Did the user ask someone to do something?** (request, question, action item, deliverable, approval)
2. **Did the user promise to do something?** (committed to sending a doc, scheduling a meeting, following up)

For each outbound request or commitment found:
- **Check if it was fulfilled.** Search inbox for replies, check Slack for follow-through (if Slack enabled), check Granola for meeting outcomes (if Granola enabled). Did the person respond? Did the thing happen?
- **Classify each item:**
  - **Resolved** — response received or action completed. Do not surface.
  - **Due now / overdue** — expected response window has passed (use judgment: quick asks = 1-2 days, larger asks = match any stated deadline). Surface as a follow-up action in the briefing.
  - **Not yet due** — reasonable to still be waiting. Add to `briefing_context.md` under `## Sent Email Follow-Ups` with the date sent, recipient, what was asked/promised, and when to check back.

This is a critical part of the briefing — things the user asked for that didn't happen are often more important than new inbound emails. Do not skip this step.

### Calendar + Granola (if `CONFIG.tools.google_calendar` is true)

This agent handles both calendar and meeting notes because they're tightly linked.

**Calendar:** Review calendar invites for a **two-week window** starting from today (FULL day for each day). **Today/focus day** gets full "What you need to know" treatment. **Tomorrow** gets a shorter format — time, title, attendees, and prep notes only for meetings that require real preparation. The rest of the two-week window identifies things to prep for NOW.

- For **past meetings today**: Do not include them in the calendar section, but DO include any action items or outcomes from them.
- For **today's/focus day's upcoming meetings**: Include a **"What you need to know"** section with real context:
  - If Granola is enabled (`CONFIG.tools.granola`): Research previous meetings with these people. What was discussed last time? What were the next steps?
  - Connect the meeting to active priorities from `CONFIG.priorities`
  - If attendees are external, research who they are (Clay if enabled, Granola, email history)
  - Identify specific things to raise, decisions needed, or risks to flag
- For **tomorrow's meetings**: Shorter format. Time, title, notable attendees. Only highlight things to prep for.
- **Skip**: Meetings with no other invitees (personal blocks), standups (unless there's something notable)
- **Skip**: Events outside the user's work hours (`CONFIG.preferences.work_start_hour` to `CONFIG.preferences.work_end_hour`) unless they involve other people

**Granola** (if `CONFIG.tools.granola` is true): Review recent meeting notes from the past ~36 hours for action items and progress updates, cross-referenced with priorities and the TO DO list.

### Google Drive (if `CONFIG.tools.google_drive` is true, runs in background)

Search Google Drive for files modified in the lookback period (last 48-72 hours). Use `search_drive_files` with a recency filter. For each recently modified file:
- Check who modified it (skip if only the user modified it with no other activity)
- Read the doc to identify: new comments directed at the user, new content added by collaborators, open questions or action items, and anything tied to upcoming meetings or active priorities
- Pay special attention to: shared strategy docs, product specs, hiring docs, and any doc tied to items in the TO DO list or `CONFIG.priorities`

### Competitors (runs in background)

Research competitors listed in `CONFIG.competitors` for notable activity in the past week. Use web search for each competitor by name and URL. Look for: funding announcements, product launches, major customer wins, executive changes, acquisitions, significant press coverage.

### Clay CRM (if `CONFIG.tools.clay_crm` is true, runs in background)

Review recent meetings (Granola if enabled, past ~48 hours) and recent email/Slack communications to identify people the user has interacted with. For each person:
1. Search Clay for their existing contact record (`searchContacts`)
2. If a contact exists, read their current notes (`getNotes`)
3. Determine if there is **new, meaningful information** to add — e.g., topics discussed in a meeting, a new project, a role change, relationship context. Do NOT add trivial updates.
4. If there's something worth noting, create a note on their contact (`createNote`) with a brief, factual summary. **NEVER set a reminder_date on Clay notes.** Notes are for recording context only. Follow-ups go in `todo.md`.
5. If no contact exists in Clay for someone notable, flag them for the main thread to decide whether to create a new contact.

### Context subagents (parallel with above)

- **Previous briefing analyzer**: Read `{USER_DATA}/briefing.md` and extract ONLY: (a) open action items that weren't completed, (b) unresolved flags or risks, (c) items marked as "watch for updates." Return a short carryover list.
- **Priorities summarizer** (if any `CONFIG.priorities[].doc_url` exists): Read each priority doc URL and return a bullet summary of current priorities with latest status. If no doc URLs exist, skip this agent — use `CONFIG.priorities` directly.

---

## Phase 3: Deep Dives by Topic (Wave 2 — topic-based agents)

After Phase 2 returns, the main thread reviews all findings and identifies **topics** that need deeper, cross-source investigation. Launch one agent per topic. Each topic agent:
- Receives all Phase 2 findings relevant to that topic (from ANY source)
- Receives the open questions about that topic from Phase 2
- Has access to **ALL enabled tools**
- Builds a **complete, cross-referenced picture** of the topic
- Returns a synthesized topic brief

**How topics are selected:**
1. **Standing active threads** from `briefing_context.md` that have new activity
2. **Calendar-driven topics** — one per significant meeting today/tomorrow that needs real prep
3. **New topics** surfaced by Phase 2 that span multiple sources or have unanswered questions
4. **Carryover items** from the previous briefing that are still unresolved
5. **Priority-aligned topics** — anything that touches an item in `CONFIG.priorities`

Not every Phase 2 finding needs a Phase 3 deep dive. Simple, single-source items (e.g., a standalone email that just needs a reply) can pass straight to Phase 4. Phase 3 is for topics where the full picture requires connecting dots across sources.

**Topic agent output format:**
- **Summary**: 2-3 sentence overview
- **Current state**: What's happening right now
- **Action items for the user**: Specific, prioritized
- **Risks or blockers**: What could go wrong
- **Sources**: Which data sources contributed

---

## Phase 4: Consolidate and Write (Wave 3 — writer subagent)

The main thread collects all Phase 3 topic briefs + any Phase 2 findings that didn't need a deep dive, then launches the writer subagent.

### Briefing writer subagent

Receives:
- All Phase 3 topic briefs
- Remaining Phase 2 findings (items that passed through without a deep dive)
- The completed items filter
- A summary of `todo.md` current state
- The briefing structure template (below)
- `CONFIG.priorities` (for the Priority Progress section)
- Process calibration notes from `briefing_context.md` (user preferences for the briefing)

The writer must:
- **Filter completed items FIRST:** Before any synthesis, compare every candidate action item against the completed items filter. If an item appears in `completed.md`, do NOT surface it as an action item.
- **For each priority:** Summarize what progress was found. Flag any priority with zero activity.
- **For action items:** Deduplicate items that appear in multiple sources.
- **For TO DO sync:** Every action item surfaced in Section 1 (Today's Action Items) MUST have a corresponding entry in `todo.md`. Produce an explicit list of additions needed.
- **Only sync items that are the user's responsibility.** Not everything in the inbox is their task. If an item is handled by others, do NOT add to `todo.md`. The test: "Is this user the person who needs to act, or are they just one of many recipients?"
- **Every TO DO item must be self-contained and actionable.** Each item must include: (1) a link or reference to the relevant doc, Slack thread, email, etc., and (2) enough context to know what to do without re-reading the briefing.
- **Apply process calibration notes.** If `briefing_context.md` contains notes like "shorter calendar section" or "skip Drive activity", respect those preferences.

---

## Briefing Structure Template

Structure the briefing in this order. **Sections are conditional** — only include sections for tools that are enabled in `CONFIG.tools`. If a section's required tool is disabled, omit it entirely (don't include it with a "not configured" note).

1. **Today's To-Dos** — Prioritized list of what needs to happen today/focus day. Include carryover items from the previous briefing that are still open. Synthesize the most critical items from ALL other sections so the user can get the full picture from just this section.

2. **Priority Progress** — One section per item in `CONFIG.priorities`, cross-referenced across all data sources. Include progress made, blockers, and what the user can do to push things forward. Flag any priority with zero activity.

3. **Calendar — Today & Tomorrow** (requires `google_calendar`) — Today's/focus day's meetings with full context and prep notes. Skip past meetings, holds, solo blocks (no other attendees), and standups. For each meeting, include a "What you need to know" section with real context from available sources. **Tomorrow** is a shorter preview — time, title, notable attendees. Only highlight things to prep for.

4. **Email Triage** (requires `gmail`) — Urgent and important items only. Apply ranking methodology from config. Include sender, subject context, and what action is needed.

5. **Sent Email Follow-Ups** (requires `gmail`) — Things the user asked for or promised that haven't happened yet. Only include items that are due now or overdue. Items not yet due are tracked silently in `briefing_context.md`.

6. **Slack Highlights** (requires `slack`) — Key threads, decisions, and action items from monitored channels.

7. **Google Drive Activity** (requires `google_drive`) — Recently modified docs where someone else made edits, left comments, or added content needing review. Skip docs the user authored/edited alone.

8. **CRM Updates** (requires `clay_crm`) — Contacts updated with new info, suggested new contacts to create.

9. **Competitor Intel** — Notable moves from `CONFIG.competitors` in the past week. **Only include if there is something particularly notable.** If nothing stands out, omit entirely.

10. **TO DO List Review** — Items to add, complete, or promote. Cross-reference with all sections above.

**Do NOT include a "Resolved since last briefing" section.** Completed items should be silently checked for carryover purposes but not listed. Exception: if an item was resolved by someone else in a way that changes context, note it where relevant.

---

## Wave 4: Main Thread Finishes

Main thread receives the writer subagent's output and:

1. **Writes `{USER_DATA}/briefing.md`** using the writer subagent's output.

2. **Checks background subagent outputs** (competitor intel, Google Drive, Clay CRM) — if they surfaced anything important, append to the briefing.

3. **Stars important emails** (if Gmail enabled). Using the message IDs returned by the email triage subagent, apply the `STARRED` label via `modify_gmail_message_labels` to each email flagged as important/actionable.

4. **Reviews Clay CRM updates** (if Clay enabled). For contacts that were updated, note them briefly. For suggested new contacts, present them to the user for approval before creating.

5. **Syncs `todo.md` with briefing action items.** Compare every item in Section 1 (Today's Action Items) and Section 10 (TO DO List Review) against `todo.md`. Apply additions, completions, and promotions directly. Present the changes made to the user for awareness after the fact. If an item is ambiguous, ask first.

6. **Updates `{USER_DATA}/briefing_context.md`** with: new/updated active threads, refreshed sent email follow-ups, updated carryover tracker (increment count for persisting items, add new ones, remove resolved ones), new competitor intel, and any new data quality or process notes.

7. **Runs the feedback loop** (see below).

---

## Feedback Loop

After the briefing is written and TO DO changes are presented, ask the user:

> **How was this briefing?** Any feedback? For example:
> - Sections that weren't useful or were too long/short
> - Things that were missed or should have been surfaced
> - Sources that should get more or less attention
> - Email triage corrections (something marked noise that was important, or vice versa)
> - Priority changes or new priorities to track
> - People to add or remove from the important list
> - New competitors to track

Process their feedback:
- **Structural changes** (new competitors, channels, people, priorities, triage rules) → update `config.json`
- **Quality/style preferences** (section length, tone, what to emphasize) → add to `briefing_context.md > ## Process Calibration Notes`
- **Triage corrections** → add to `config.email_triage_rules` in config.json as a new rule

If the user has no feedback, that's fine — move on. Don't push for feedback if they're satisfied.

**Periodic review prompt:** Every 2 weeks (track the last review date in `briefing_context.md`), prompt: "It's been a couple weeks — want to review your priorities and important people list to make sure they're still current?"

---

## Rules

- Do NOT use markdown tables — use lists and bullet points.
- **Never include raw message IDs** (e.g., "Message ID: 19cd355c50908be4"). Reference emails by sender/subject.
- **Skip solo calendar events** (no other attendees) — these are personal blocks.
- **Tomorrow's calendar should be shorter than today's.** Time, title, notable attendees only. Don't repeat "You are attending."
- Do NOT include "FYI" tier items — only surface things where the user has a clear action.
- Do NOT include already-resolved items. Check `completed.md` before surfacing any action item.
- Do NOT just list data without adding context. The value is synthesis and actionable insight.
- Every calendar item should have a "What you need to know" section with context from available sources.
- Always paginate through all Gmail results.
- **Never use cached/stale data as fallback.** If a data source is unavailable, omit the section rather than present old data.

---

## Tool Availability

**If any enabled data source is unavailable**, this must be the **#1 thing in the briefing** — not a footnote.

- Put a bold warning block at the very top of the briefing, before any content.
- List which specific tools/sources are unavailable.
- List which briefing sections are degraded.
- For deadline-critical items affected by missing sources, compensate by searching harder in alternate channels.
- Do NOT bury tool availability issues in a small italic note.
- **NEVER use cached or stale data as a fallback.** Better to omit a section entirely than to present stale data.

---

## Context Management

The briefing process is research-intensive and can exhaust context mid-briefing if the main thread holds too much data.

### Main thread role (coordinator only)

The main thread should hold:
- `completed.md` (completed items filter — short list)
- `todo.md` (current task state)
- `briefing_context.md` (persistent memory)
- `config.json` (user configuration)

It should **NOT** hold:
- The full previous briefing (delegate to subagent)
- Priority doc contents (delegate to subagent)
- Raw Slack messages, email threads (delegate to subagents)
- The full briefing text during writing (delegate to writer subagent)

### Wave structure summary

- **Wave 0**: Main thread setup (read local files, test tools)
- **Wave 1**: Source-based agents in parallel (conditional on enabled tools)
- **Wave 2**: Topic-based deep dives (cross-source investigation)
- **Wave 3**: Writer subagent produces complete briefing
- **Wave 4**: Main thread finishes (write file, star emails, sync TO DO, update context, feedback loop)

### Subagent output rules

**Processing large tool results:**
When a tool result is too large and gets persisted to a file, use these helper scripts:

- **General extraction:** `python3 {SKILL_DIR}/extract-tool-result.py <file_path> [--offset N] [--limit N]`
- **Calendar events:** `python3 {SKILL_DIR}/parse-calendar-events.py <file_path> [--detailed] [--limit N]`

If a script doesn't work for a specific case, fall back to Bash — but prefer the scripts.

**Wave 1 (source-based) agents must:**
- Do real research — read messages, emails, and documents, not just surface titles
- Return structured findings grouped by topic (not by source)
- Include **open questions** that need cross-source investigation
- Check every item against the completed items filter
- Keep output under ~1500 words per agent
- Include source references (channel names, email subjects, meeting titles)

**Wave 2 (topic-based) agents must:**
- Use any enabled tool needed to build a complete picture
- Answer the open questions from Wave 1
- Return the structured topic brief format (summary, current state, actions, risks, sources)
- Keep output under ~800 words per agent

**Wave 3 (writer) agent** can return the full briefing text (no word limit).
