# Skill lifecycle and distribution

```
idea -> draft -> approved -> (minor/patch releases) -> deprecated -> removed after one release
```

| Stage | Who | Gate |
|---|---|---|
| Draft | Anyone, in a branch | `skilllib lint` passes; status `draft` (not packaged) |
| Approved | Owner team reviews PR | Review checklist in CONTRIBUTING.md; trigger cases run once by a human |
| Released | Library maintainer | `skilllib release X.Y.Z` updates the plugin manifest; CI builds `dist/` zips |
| Deprecated | Owner team | `replaced_by` set; description says "Deprecated: use X" so routing moves |
| Removed | Maintainer | One release after deprecation |

## Distribution
- **Claude Code:** the repo is a plugin marketplace. `/plugin marketplace add <owner>/<repo>`, then install `ops-skill-library`.
- **claude.ai:** upload the per-skill zip from `dist/` (Settings, Capabilities, Skills).
- **Copy:** `cp -r skills/<name> ~/.claude/skills/`.

## What to measure after release
Adoption per skill (users, runs per week), override rate (how often people rewrite the output), and stale skills (no runs in 60 days: deprecate or improve the description). The ai-enablement-kit repo has an adoption tracker for this.
