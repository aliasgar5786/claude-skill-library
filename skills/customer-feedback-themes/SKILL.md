---
name: customer-feedback-themes
description: "Groups a batch of customer feedback (survey comments, NPS verbatims, reviews, support ticket summaries) into themes with counts, example quotes, and severity, and lists the top three for the product team. Use when someone pastes or uploads many pieces of feedback and asks what customers are saying, for themes, pain points or a voice-of-customer summary. Not for replying to one customer."
license: MIT
metadata:
  version: "1.0.0"
  owner: cx-insights
  category: customer-success
  status: approved
---

# Customer feedback themes

## Output
| Theme | Count | Share | Severity | Example quote |
Then **Top three for the product team**, each with the evidence count and one suggested next step.

## Rules
- Count every item into exactly one primary theme; report "other" honestly.
- Quotes are verbatim and stripped of names, emails and account numbers.
- Below 30 items, say the counts are directional only.
- Separate what customers ask for from the problem behind it.
