---
name: okr-check-in
description: "Scores quarterly OKRs and writes a check-in: each key result's current value against target, a 0.0 to 1.0 score, confidence for end of quarter, and what will change. Use when asked for an OKR update, OKR scoring, quarterly goals review or key results check-in. Not for weekly project status (use weekly-status-report)."
license: MIT
metadata:
  version: "1.0.0"
  owner: pmo
  category: strategy
  status: approved
---

# OKR check-in

## Output
| Objective | Key result | Start | Current | Target | Score | Confidence (end of quarter) |
Then per objective: what moved, what is stuck, one change for the next 4 weeks.

## Rules
- Score = (current - start) / (target - start), clipped to 0..1, two decimals. Show the arithmetic.
- A key result with no current value is "not measured", never scored as 0 or 1.
- Flag key results that are outputs ("launch X") rather than outcomes and suggest an outcome version.
