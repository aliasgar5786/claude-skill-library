---
name: meeting-notes-to-actions
description: "Turns raw meeting notes or a transcript into a decision log and an action list with owners and due dates. Use when someone pastes notes, a transcript or bullet scraps from a meeting and asks for actions, follow-ups, decisions or a recap. Not for weekly status reports across many meetings (use weekly-status-report)."
license: MIT
metadata:
  version: "1.0.0"
  owner: ops-enablement
  category: operations
  status: approved
---

# Meeting notes to actions

## Output
1. **Decisions** (numbered). Only what the group actually agreed, quoted closely.
2. **Actions** table: Action | Owner | Due | Source line. Owner must be a person named in the notes. If none was named, write `UNASSIGNED`, never guess.
3. **Open questions** that nobody owned.

## Rules
- Dates: convert relative dates ("next Friday") to absolute dates only if the meeting date is given. Otherwise keep the words and flag them.
- Do not invent deadlines. "Soon" stays "no date given".
- Keep it under one screen. Drop small talk.
