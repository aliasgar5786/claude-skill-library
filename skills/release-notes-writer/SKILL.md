---
name: release-notes-writer
description: "Writes customer-facing release notes from merged pull requests, ticket titles or a changelog: grouped into New, Improved and Fixed, in plain language with the user benefit first. Use when asked for release notes, a changelog, a what's-new post or an update announcement. Not for internal incident reports (use incident-postmortem) or PRDs."
license: MIT
metadata:
  version: "1.0.0"
  owner: product-ops
  category: product
  status: approved
---

# Release notes writer

## Format
## New
## Improved
## Fixed
Each item: **benefit-first sentence**, then one line on how to use it.

## Rules
- Drop internal-only changes (refactors, CI, dependency bumps) unless they change behavior.
- No ticket numbers or engineer names in customer copy.
- Call out anything that requires customer action at the top under **Action needed**.
- Never describe a fix for a security issue in detail.
