# Routing eval: does the authoring standard help skills get picked?

## Results in plain English

- **Headline:** the writing standard nearly doubled how often keyword search picked the right skill, from **16 to 29** of 60 requests.
- **What it means:** clear "use when / not for" descriptions make skills findable by people and search tools, and the linter catches skills that would silently fail to load (8 of the first 10 drafts had that bug).
- **Compared with:** Claude itself already picked the right skill 59 of 60 times from one-line descriptions, so with 10 skills the standard made no measurable difference for Claude.
- **Caveat:** 60 test requests and 10 skills; the Claude runs are a preview.

Detailed tables follow.

---

**Set-up.** 60 user messages written blind by a separate Claude session that saw only one-line skill purposes, never the descriptions: 45 in scope (4 or 5 per skill), 15 where the right answer is no skill, and 30 marked tricky near-misses ([requests.json](requests.json)). Each message is routed under two description sets:

- **v0:** a reasonable one-line description per skill, the way most first drafts look ([descriptions_v0.yaml](descriptions_v0.yaml)).
- **v1:** the lint-compliant descriptions in the SKILL.md files (what, "Use when", "Not for ... (use X)").

Routers: a lexical TF-IDF router (no model, fully reproducible) and Claude. The Claude runs are a **preview**: two fresh Claude Code sessions, each given only one description set (labelled A and B) and the unlabeled messages, with decisions saved in [preds/](preds). There is no API run yet.

| Router, descriptions | All 60 | 95% CI | In scope (45) | Tricky (30) | Correct "none" (15) | Wrong skill loaded |
|---|---|---|---|---|---|---|
| Lexical, v0 | 16/60 | 17% to 39% | 6/45 | 11/30 | 10/15 | 12 |
| Lexical, v1 | 29/60 | 36% to 61% | 17/45 | 13/30 | 12/15 | 7 |
| Claude, v0 (preview) | 59/60 | 91% to 100% | 45/45 | 29/30 | 14/15 | 1 |
| Claude, v1 (preview) | 60/60 | 94% to 100% | 45/45 | 30/30 | 15/15 | 0 |

## What it shows, honestly

1. **For Claude with 10 skills, the standard made no measurable difference.** One-line descriptions already routed 59 of 60 correctly; v1 fixed the single miss (p = 1.0). At this library size the routing model is not the bottleneck. I did not expect this and am reporting it as found.
2. **For a lexical router, it nearly doubled accuracy** (16 to 29 of 60, McNemar p = 0.002) and cut wrong-skill loads from 12 to 7. Keyword-heavy trigger clauses matter wherever skills are found by search: skill directories, catalogs, smaller models, and people browsing CATALOG.md.
3. **The linter's biggest catch was not routing at all.** 8 of the first 10 descriptions I wrote had an unquoted colon, which makes the frontmatter invalid YAML, so those skills would not have loaded anywhere. That failure is silent in most tools.

## Limits and next step
60 messages from one writer; one Claude run per condition; 10 skills. The open question is whether the standard matters for Claude when a library grows to 50 to 100 overlapping skills. Next step: add 40 realistic distractor skills and rerun both conditions through the API with repeated runs.
