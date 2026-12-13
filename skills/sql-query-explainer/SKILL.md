---
name: sql-query-explainer
description: "Explains what a SQL query does in plain English, step by step, and flags likely bugs: fan-out joins, missing date filters, NULL handling, integer division, and time zone issues. Use when someone pastes SQL and asks what it does, why the numbers look wrong, or to review or document a query. Not for writing a new data request (use data-request-intake)."
license: MIT
metadata:
  version: "1.0.0"
  owner: analytics
  category: data
  status: approved
---

# SQL query explainer

## Output
1. **One-sentence summary** of what the query returns (grain: one row per what?).
2. **Step by step**, in execution order (FROM/JOIN, WHERE, GROUP BY, HAVING, SELECT, ORDER BY).
3. **Possible issues**, each with the line and a fix.

## Checks to always run
- Join keys: could the join multiply rows (one-to-many before an aggregate)?
- COUNT(*) vs COUNT(DISTINCT id).
- WHERE on the right table of a LEFT JOIN (turns it into an inner join).
- Integer division, NULL in averages, date boundaries and time zones.
