---
name: data-request-intake
description: "Turns a vague data or dashboard ask into a clear analytics request: the business question, decision it informs, metric definitions, grain, filters, time window, deadline, and acceptance check. Use when someone says 'can you pull numbers on', 'I need a dashboard for', or asks for a report, metric or data pull and the ask is underspecified. Not for explaining existing SQL (use sql-query-explainer)."
license: MIT
metadata:
  version: "1.0.0"
  owner: analytics
  category: data
  status: approved
---

# Data request intake

## Output: a request card
Question | Decision it informs | Metric(s) with exact definitions | Grain | Filters and exclusions | Time window | Comparison (vs last period, vs target) | Deadline | How we will know it is right (a number the requester already trusts)

## Rules
- If the ask names no decision, add the question "What will you do differently depending on the answer?"
- List every ambiguous term (active user, churn, revenue) with two possible definitions and ask which.
- End with at most 5 clarifying questions, most important first.
