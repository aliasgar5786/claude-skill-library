# Authoring standard

Every skill in this library follows these rules. `python -m skilllib lint` enforces the ones a machine can check (rule ids in brackets); reviewers check the rest.

## 1. Folder and name
- One folder per skill under `skills/`, named exactly like the `name` field [L02].
- Names: lowercase letters, digits and single hyphens, at most 64 characters, verb or noun phrase that says the job (`incident-postmortem`, not `helper-3`) [L02].
- No vendor or model names in skill names [L02].

## 2. The description is the router
The model sees only `name` and `description` until it decides to load a skill, so the description decides whether the skill is ever used.
- Say **what** it produces, in concrete nouns (sections, tables, formats).
- Say **when**: a trigger clause starting "Use when ..." listing the words real people type [L05].
- Say **what it is not for**, and point to the sibling skill: "Not for weekly status (use weekly-status-report)" [L06, L07]. Overlapping skills without a pointer are flagged [L14].
- 120 to 1,024 characters, no HTML or XML tags [L03, L04].
- **Quote it.** An unquoted description containing a colon is invalid YAML and the skill silently fails to load. The linter caught this in 8 of the first 10 skills written for this library [L01].

## 3. Metadata (all values are strings)
```yaml
metadata:
  version: "1.2.0"     # semver, see below [L08]
  owner: analytics     # a team, not a person [L08]
  category: data       # one of library.yaml categories [L08]
  status: approved     # draft | approved | deprecated [L08]
  replaced_by: new-skill   # required when deprecated [L12]
```

## 4. Body
- Under 300 lines, never over 500; move long reference material to `references/` [L09].
- Every file the body mentions must exist [L10]. No secrets, ever, including in examples; use values marked FAKE [L11].
- Structure: Output (exact format), then Rules (what it must never do). Rules that prevent the expensive mistake come first.

## 5. Tests
- Add `evals/triggers/<name>.yaml` with at least 4 messages that should load the skill and 3 near-misses that should not [L13].

## 6. Versioning
| Change | Bump |
|---|---|
| Typo, wording that does not change output | patch (1.0.0 to 1.0.1) |
| New rule, new section, changed trigger wording | minor (1.0.0 to 1.1.0) |
| Output format changes in a way downstream users or scripts rely on | major (1.0.0 to 2.0.0) |

CI runs `python -m skilllib version-check origin/main` on every pull request: a changed skill without a higher version fails.

## 7. Review checklist (for the owner team)
- [ ] Would a new hire know from the description alone when to use this and when not to?
- [ ] Ran the skill on the 4 trigger cases; output matches the format in the body
- [ ] No customer data, names or internal URLs in examples
- [ ] Version bumped per the table above, CHANGELOG line added
