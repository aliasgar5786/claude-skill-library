# Evals

## Results in plain English

- **Headline:** the writing standard nearly doubled how often keyword search picked the right skill, from **16 to 29** of 60 requests.
- **What it means:** clear "use when / not for" descriptions make skills findable by people and search tools.
- **Compared with:** Claude already picked the right skill 59 of 60 times from one-line descriptions, so with 10 skills the standard made no measurable difference for Claude.
- **Caveat:** 60 test requests and 10 skills; the Claude runs are a preview.

## Folders

- `routing/`: the routing eval (60 blind-written requests, 30 near-misses, 15 with no right skill). Start with routing/README.md and routing/RESULTS.md.
- `triggers/`: per-skill trigger test cases (should fire / should not fire) that the linter checks exist.
