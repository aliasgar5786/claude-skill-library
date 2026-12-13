# Five-minute demo script

1. **Frame (30s).** "Once a team has more than a handful of skills, they behave like code: people copy them, edit them, and break them. This repo treats a skill library like a codebase."
2. **Break something (1 min).** Remove the quotes around one description that contains a colon. Run `python -m skilllib lint`: L01, invalid frontmatter. "This exact bug hit 8 of my first 10 skills. Most tools just skip the skill without telling you."
3. **Overlap (1 min).** `python -m skilllib collisions 0.2`: weekly-status-report and okr-check-in are the closest pair. Show how each description points to the other with "Not for ... (use X)", and that L14 only fires when neither does.
4. **Versioning (1 min).** Edit a rule in a skill without bumping the version, run `version-check`: fails. Bump to 1.1.0: passes. Show the CI workflow that runs this on every pull request.
5. **The honest result (1 min).** Routing table: Claude was already at 59/60 with one-liners; the standard nearly doubled keyword search. "So the standard is mostly about loading reliably, being findable, and scaling, and the next experiment is 100 skills."
6. **Ship (30s).** `/plugin marketplace add` and the claude.ai zips.

## Likely interview questions
- **Why lint descriptions instead of just testing?** Descriptions are the only thing the model sees before loading a skill; a lint rule is a cheap, always-on proxy, and the trigger cases are the real test.
- **Why did the standard not help Claude?** Ten distinct skills is an easy routing problem. Overlap grows with library size, so the measurement that matters is at 50 to 100 skills.
- **How would you roll this out?** Start with the 5 most-used prompts as skills, owners per skill, lint in CI from day one, and track runs per skill so stale ones get deprecated.
