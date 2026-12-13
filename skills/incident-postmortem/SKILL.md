---
name: incident-postmortem
description: "Writes a blameless incident postmortem: summary, impact with numbers, timeline in UTC, root cause and contributing factors, what went well, and corrective actions with owners. Use after an outage, incident, SEV, service disruption or major support escalation when someone asks for a postmortem, incident review, RCA or after-action report. Not for customer-facing release notes."
license: MIT
metadata:
  version: "1.0.0"
  owner: sre
  category: engineering-ops
  status: approved
---

# Incident postmortem

## Sections
Summary (3 sentences) | Impact (users, duration, revenue or tickets, with numbers) | Timeline (UTC, detection to resolution) | Root cause | Contributing factors | What went well | What went poorly | Corrective actions (action, type prevent/detect/mitigate, owner, due)

## Rules
- Blameless: describe systems and decisions, never "X failed to". Replace names with roles.
- Separate the trigger from the root cause.
- At least one corrective action must improve detection time.
- If the timeline has gaps, say "unknown between 14:02 and 14:40", do not fill them.
