# Email Triage Rules (Generic)

These rules are parameterized by the user's `config.json`. When this document references "config," it means the values stored in `{SKILL_DIR}/user-data/config.json`.

## Triage Categories

### URGENT (surface immediately in briefing)
- Direct requests from people in `config.important_people` where `priority: "elevated"`
- Emails with explicit deadlines within 48 hours
- Emails about active incidents, outages, or escalations at `config.company.name`
- Time-sensitive items that will expire or become irrelevant if not acted on today
- Replies to threads where the user is actively waiting on a response (cross-reference with `briefing_context.md > Sent Email Follow-Ups`)

### IMPORTANT (surface in briefing with context)
- Direct requests from anyone in `config.important_people`
- Emails clearly related to a priority in `config.priorities` (check name and aliases)
- Emails where the user is the sole or primary recipient (not CC'd on a group thread)
- Calendar-related items that need a response (invites, reschedules, cancellations)
- Emails containing decisions that affect the user's work
- Hiring/recruiting-related emails if "recruiting" or similar is in `config.priorities`

### NOISE (do not surface)
- Automated notifications (CI/CD, monitoring alerts, deploy notifications) unless they indicate a failure that needs human action
- Marketing emails, newsletters, promotional content
- Calendar RSVPs from other attendees (someone accepted/declined)
- Mass-distribution emails where the user is one of many CC recipients and has no specific action
- Vendor and tool update announcements (release notes, feature announcements, webinar invitations)
- Social media notifications
- Shipping/order confirmations
- Automated reports and digests (unless the user has flagged these as important)
- Thread replies where the conversation has moved past the user's involvement

## Scoring with Ranking Methodology

For borderline emails (not clearly urgent, important, or noise), apply the user's `config.ranking_methodology`:

1. **Sender importance** (weight from config): Is the sender in `important_people`? Are they elevated priority?
2. **Time sensitivity** (weight from config): Is there an explicit deadline? Is the request time-bound?
3. **Direct request** (weight from config): Is the user being asked to do something specific? Or is this FYI/informational?
4. **Priority alignment** (weight from config): Does the email relate to any item in `config.priorities` (check names and aliases)?
5. **Financial impact** (weight from config): Does this involve money, contracts, revenue, or business outcomes?

Compute a weighted score (0-5). Threshold:
- Score >= 3.5: Treat as IMPORTANT
- Score >= 4.5: Treat as URGENT
- Score < 3.5: Treat as NOISE

## Ownership Filter

Not everything in the user's inbox is their task. Before adding an item to the briefing or TO DO list:
- Is the user the person who needs to act, or are they just one of many recipients?
- If someone else owns the action (the email was sent to a group, someone else is the DRI), do not surface it as the user's task
- If the user is CC'd for awareness only, do not surface unless it relates to an elevated-priority person or active priority

## User-Specific Rules

Additional triage rules learned from user feedback are stored in `config.email_triage_rules`. Each rule has a pattern (sender, subject keyword, or domain) and a classification (always-noise, always-important, etc.). Apply these rules before the general rules above — they take precedence.

Example rules that may be populated over time:
```json
[
  {"pattern": "from:noreply@example.com", "action": "noise", "reason": "User flagged as irrelevant automated emails"},
  {"pattern": "subject:weekly standup notes", "action": "noise", "reason": "User reads these in Slack instead"},
  {"pattern": "from:ceo@company.com", "action": "urgent", "reason": "User wants all CEO emails flagged immediately"}
]
```

## Email Starring

After triage, star any email classified as urgent or important. Use `modify_gmail_message_labels` to add the `STARRED` label. Do NOT star noise emails. Only star/unstar emails currently in the inbox — don't waste API calls on archived emails.

## Pagination

Always paginate through ALL Gmail results. Never stop at the first page.
