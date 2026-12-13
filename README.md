# Skill library starter

## Results in plain English

- **Headline:** the writing standard nearly doubled how often keyword search picked the right skill, from **16 to 29** of 60 requests.
- **What it means:** clear "use when / not for" descriptions make skills findable by people and search tools, and the linter catches skills that would silently fail to load (8 of the first 10 drafts had that bug).
- **Compared with:** Claude itself already picked the right skill 59 of 60 times from one-line descriptions, so with 10 skills the standard made no measurable difference for Claude.
- **Caveat:** 60 test requests and 10 skills; the Claude runs are a preview.

A starter kit for running a **team library of Agent Skills** (the SKILL.md format used by Claude) the way you would run any shared codebase: an authoring standard, a linter that enforces it in CI, semantic versioning with a check that blocks unbumped changes, a generated catalog, and distribution as a Claude Code plugin marketplace and as per-skill zips for claude.ai.

It ships with 10 working skills for ops, product and data teams (meeting actions, PRDs, weekly status, postmortems, SQL review, vendor replies, data request intake, release notes, OKR scoring, feedback themes) and a routing eval.

## Results

**Linter:** 14 rules (frontmatter validity, name rules from the Agent Skills spec, description quality, metadata, body size, missing files, secrets, deprecation, test cases, and overlap between skills). On the first draft of this library it caught **8 of 10 skills with invalid frontmatter** (an unquoted colon in the description), which would have stopped them from loading.

**Routing eval** (60 blind-written messages, 30 of them tricky near-misses, 15 with no right skill; [details](evals/routing/RESULTS.md)):

| Router | One-line descriptions | Standard descriptions |
|---|---|---|
| Lexical search (reproducible) | 16/60 | **29/60** (p = 0.002) |
| Claude (preview, one run each) | 59/60 | 60/60 |

Honest reading: with 10 skills, Claude routes almost perfectly from one-line descriptions, so the standard did not measurably help it. It nearly doubled accuracy for keyword search, which is how people and catalogs find skills. Whether it matters for Claude at 50 to 100 overlapping skills is the next experiment.

## Use it

```bash
pip install pyyaml pytest
python -m skilllib lint                     # 0 errors required; exit 1 otherwise
python -m skilllib collisions 0.2           # most similar description pairs
python -m skilllib catalog                  # writes CATALOG.md and catalog.json
python -m skilllib version-check origin/main
python -m skilllib package                  # dist/<skill>-<version>.zip for claude.ai
python -m skilllib release 1.0.0            # writes .claude-plugin manifests
python evals/routing/run_eval.py
pytest -q                                   # 25 tests
```

Install the skills in Claude Code: `/plugin marketplace add aliasgar5786/claude-skill-library`, then install `ops-skill-library`. Or copy a folder from `skills/` to `~/.claude/skills/`.

## Layout

```
skills/              10 skills (SKILL.md each), see CATALOG.md
skilllib/            linter, collision check, version check, catalog, packager
CONTRIBUTING.md      the authoring standard and review checklist
docs/LIFECYCLE.md    draft -> approved -> deprecated, distribution, what to measure
library.yaml         library rules (categories, thresholds)
evals/triggers/      should / should-not trigger cases per skill
evals/routing/       routing eval, blind request set, saved predictions
.github/workflows/   lint + version check + tests on every PR
.claude-plugin/      plugin and marketplace manifests
```

Companion repos: [ai-enablement-kit](https://github.com/aliasgar5786/ai-enablement-kit) (rolling skills out to a team, with adoption tracking) and [agent-governance-kit](https://github.com/aliasgar5786/agent-governance-kit) (policy checks for agents and skills).

## License

MIT
