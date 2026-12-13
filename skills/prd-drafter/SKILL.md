---
name: prd-drafter
description: "Drafts a one-to-three page product requirements document (PRD) from a feature idea, customer problem or Slack thread: problem, users, goals and non-goals, success metrics with baselines, requirements, risks and open questions. Use when asked to write a PRD, spec, product brief or requirements doc. Not for release notes or status updates."
license: MIT
metadata:
  version: "1.0.0"
  owner: product-ops
  category: product
  status: approved
---

# PRD drafter

## Sections (in this order)
Problem | Who has it and how often | Goals / Non-goals | Success metrics (metric, baseline, target, how measured) | Requirements (must / should / later) | Risks and mitigations | Open questions | Rollout and pilot plan

## Rules
- Every success metric needs a baseline. If the input gives none, write `Baseline: to measure before build` and put it in Open questions.
- Separate what the input says from your assumptions; mark assumptions with (assumption).
- No solution in the Problem section.
- For AI features add: evaluation set, pass bar, human review step, fallback when the model is wrong.
