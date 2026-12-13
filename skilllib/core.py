from __future__ import annotations

import json
import math
import pathlib
import re
import subprocess
import zipfile
from collections import Counter
from dataclasses import dataclass, field

import yaml

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
TRIGGER_RE = re.compile(r"\b(use (it |this )?(when|for|after|if)|trigger(s|ed)? (when|on))\b", re.I)
BOUNDARY_RE = re.compile(r"\bnot for\b", re.I)
XML_RE = re.compile(r"<[^>]+>")
SECRET_RE = re.compile(r"\b(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"]?(?!\$\{)[^\s'\"]{8,}"
                       r"|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|xox[bpa]-[A-Za-z0-9-]{10,}", re.I)
LINK_RE = re.compile(r"\]\(((?!https?://|#|mailto:)[^)\s]+)\)|(?:^|\s)((?:scripts|references|assets)/[\w./-]+)")
SKILL_REF_RE = re.compile(r"\(use ([a-z0-9-]+)\)")
RESERVED = ("anthropic", "claude")


@dataclass
class Skill:
    path: pathlib.Path
    meta: dict
    body: str
    errors: list = field(default_factory=list)

    @property
    def name(self) -> str:
        return self.meta.get("name", "")

    @property
    def description(self) -> str:
        return self.meta.get("description", "") or ""

    @property
    def version(self) -> str:
        return str((self.meta.get("metadata") or {}).get("version", ""))


def parse(skill_md: pathlib.Path) -> Skill:
    text = skill_md.read_text()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        s = Skill(skill_md.parent, {}, text); s.errors.append(("L01", "error", "no YAML frontmatter")); return s
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        s = Skill(skill_md.parent, {}, m.group(2)); s.errors.append(("L01", "error", f"frontmatter is not valid YAML: {e}")); return s
    return Skill(skill_md.parent, meta, m.group(2))


def load_library(root: pathlib.Path) -> list[Skill]:
    return [parse(p) for p in sorted((root / "skills").glob("*/SKILL.md"))]


# ---------- similarity (no dependencies) ----------
STOP = set("a an the and or of to for in on with from when is are be it this that as by use not your you can".split())


def tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z][a-z0-9]+", text.lower()) if w not in STOP and len(w) > 2]


def tfidf(docs: list[str]) -> list[dict]:
    toks = [Counter(tokens(d)) for d in docs]
    df = Counter(w for t in toks for w in t)
    n = len(docs)
    vecs = []
    for t in toks:
        v = {w: c * (math.log((1 + n) / (1 + df[w])) + 1) for w, c in t.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        vecs.append({w: x / norm for w, x in v.items()})
    return vecs


def cosine(a: dict, b: dict) -> float:
    return sum(x * b.get(w, 0) for w, x in a.items())


# ---------- lint ----------
def lint(root: pathlib.Path, cfg: dict) -> list[tuple]:
    """Return (skill, rule, level, message) for every finding."""
    skills = load_library(root)
    names = {s.path.name for s in skills}
    out = []
    for s in skills:
        f = list(s.errors)
        if s.errors:
            out += [(s.path.name, *e) for e in f]; continue
        d, meta, md = s.description, s.meta.get("metadata") or {}, s.meta
        # L02 name
        if not s.name:
            f.append(("L02", "error", "missing name"))
        else:
            if not NAME_RE.match(s.name) or len(s.name) > 64:
                f.append(("L02", "error", "name must be 1-64 chars of a-z, 0-9 and single hyphens"))
            if s.name != s.path.name:
                f.append(("L02", "error", f"name '{s.name}' does not match folder '{s.path.name}'"))
            if any(r in s.name for r in RESERVED):
                f.append(("L02", "error", "name contains a reserved word (anthropic, claude)"))
        # L03 description basics
        if not d.strip():
            f.append(("L03", "error", "missing description"))
        else:
            if len(d) > 1024:
                f.append(("L03", "error", f"description is {len(d)} chars (max 1024)"))
            if XML_RE.search(d):
                f.append(("L03", "error", "description contains XML/HTML tags"))
            if len(d) < cfg["min_description_chars"]:
                f.append(("L04", "error", f"description is {len(d)} chars; under {cfg['min_description_chars']} it rarely says what AND when"))
            if not TRIGGER_RE.search(d):
                f.append(("L05", "error", "description has no trigger clause ('Use when ...')"))
            if not BOUNDARY_RE.search(d):
                f.append(("L06", "warning", "description has no 'Not for ...' boundary"))
            for ref in SKILL_REF_RE.findall(d):
                if ref not in names:
                    f.append(("L07", "error", f"description points to unknown skill '{ref}'"))
        # L08 metadata
        if not SEMVER_RE.match(str(meta.get("version", ""))):
            f.append(("L08", "error", "metadata.version must be semver like 1.2.0"))
        if not meta.get("owner"):
            f.append(("L08", "error", "metadata.owner is required (a team, not a person)"))
        if meta.get("category") not in cfg["categories"]:
            f.append(("L08", "error", f"metadata.category must be one of {cfg['categories']}"))
        if meta.get("status") not in cfg["statuses"]:
            f.append(("L08", "error", f"metadata.status must be one of {cfg['statuses']}"))
        for k, v in meta.items():
            if not isinstance(v, str):
                f.append(("L08", "error", f"metadata.{k} must be a string (Agent Skills spec); quote it"))
        # L09 body size
        lines = s.body.count("\n") + 1
        if lines > cfg["max_body_lines"]:
            f.append(("L09", "error", f"body is {lines} lines (max {cfg['max_body_lines']}); move detail to references/"))
        elif lines > cfg["warn_body_lines"]:
            f.append(("L09", "warning", f"body is {lines} lines; consider references/"))
        # L10 referenced files exist
        for a, b in LINK_RE.findall(s.body):
            ref = (a or b).rstrip(".,)")
            if ref and not (s.path / ref).exists():
                f.append(("L10", "error", f"references missing file {ref}"))
        # L11 secrets
        for p in s.path.rglob("*"):
            if p.is_file() and p.suffix in {".md", ".py", ".sh", ".yaml", ".yml", ".json", ".txt"}:
                if SECRET_RE.search(p.read_text(errors="ignore")):
                    f.append(("L11", "error", f"possible secret in {p.relative_to(s.path)}"))
        # L12 deprecated skills must name a replacement
        if meta.get("status") == "deprecated" and not meta.get("replaced_by"):
            f.append(("L12", "error", "deprecated skill must set metadata.replaced_by"))
        # L13 eval cases
        if not (root / "evals" / "triggers" / f"{s.path.name}.yaml").exists():
            f.append(("L13", "warning", "no trigger test cases in evals/triggers/"))
        out += [(s.path.name, *x) for x in f]
    # L14 collisions across the library
    by_name = {s.name: s for s in skills}
    for a, b, sim in collisions(skills, cfg["collision_threshold"]):
        bounded = f"(use {b})" in by_name[a].description or f"(use {a})" in by_name[b].description
        if not bounded:
            out.append((f"{a}+{b}", "L14", "warning",
                        f"descriptions overlap (cosine {sim:.2f}) and neither points to the other; add 'Not for ... (use X)'"))
    return out


def collisions(skills: list[Skill], threshold: float) -> list[tuple[str, str, float]]:
    good = [s for s in skills if s.description]
    vecs = tfidf([s.description for s in good])
    res = []
    for i in range(len(good)):
        for j in range(i + 1, len(good)):
            sim = cosine(vecs[i], vecs[j])
            if sim >= threshold:
                res.append((good[i].name, good[j].name, sim))
    return sorted(res, key=lambda r: -r[2])


# ---------- version check ----------
def _git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def version_check(root: pathlib.Path, base: str) -> list[str]:
    """Every skill folder changed since `base` must raise metadata.version. Returns problems."""
    diff = _git(root, "diff", "--name-only", base, "--", "skills/")
    if diff.returncode:
        return [f"git diff failed: {diff.stderr.strip()}"]
    changed = sorted({p.split("/")[1] for p in diff.stdout.split() if p.count("/") >= 2})
    problems = []
    for name in changed:
        new_md = root / "skills" / name / "SKILL.md"
        if not new_md.exists():
            continue  # removal is handled by review, not versioning
        old = _git(root, "show", f"{base}:skills/{name}/SKILL.md")
        if old.returncode:
            continue  # new skill
        m = re.match(r"^---\n(.*?)\n---\n", old.stdout, re.S)
        old_v = str(((yaml.safe_load(m.group(1)) or {}).get("metadata") or {}).get("version", "0.0.0")) if m else "0.0.0"
        new_v = parse(new_md).version
        if not _gt(new_v, old_v):
            problems.append(f"{name}: changed since {base} but version {new_v} is not greater than {old_v}")
    return problems


def _gt(a: str, b: str) -> bool:
    ma, mb = SEMVER_RE.match(a), SEMVER_RE.match(b)
    return bool(ma and mb) and tuple(map(int, ma.groups())) > tuple(map(int, mb.groups()))


# ---------- catalog and packaging ----------
def catalog(root: pathlib.Path) -> tuple[str, list[dict]]:
    rows = []
    for s in load_library(root):
        m = s.meta.get("metadata") or {}
        rows.append({"name": s.name, "version": s.version, "category": m.get("category"), "owner": m.get("owner"),
                     "status": m.get("status"), "description": s.description})
    md = ["# Skill catalog", "", f"{len(rows)} skills. Generated by `python -m skilllib catalog`; do not edit by hand.", ""]
    for cat in sorted({r["category"] for r in rows}):
        md += [f"## {cat}", "", "| Skill | Version | Owner | Status | When to use |", "|---|---|---|---|---|"]
        for r in [r for r in rows if r["category"] == cat]:
            md.append(f"| [{r['name']}](skills/{r['name']}/SKILL.md) | {r['version']} | {r['owner']} | {r['status']} | {r['description']} |")
        md.append("")
    return "\n".join(md), rows


def package(root: pathlib.Path, out: pathlib.Path) -> list[pathlib.Path]:
    """One zip per approved skill (for claude.ai upload) named <skill>-<version>.zip."""
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for s in load_library(root):
        if (s.meta.get("metadata") or {}).get("status") != "approved":
            continue
        z = out / f"{s.name}-{s.version}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(s.path.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    zi = zipfile.ZipInfo(str(pathlib.Path(s.name) / p.relative_to(s.path)), (2026, 1, 1, 0, 0, 0))
                    zf.writestr(zi, p.read_bytes())
        made.append(z)
    return made


def plugin_manifests(root: pathlib.Path, version: str) -> dict:
    return {
        "plugin": {"name": "ops-skill-library", "description": "Ops, product and data skills with a linted authoring standard.",
                   "version": version, "author": {"name": "Aliasgar Ahmedali"}, "license": "MIT"},
        "marketplace": {"name": "aliasgar-skills", "owner": {"name": "Aliasgar Ahmedali"},
                        "description": "A linted, versioned library of Agent Skills for ops, product and data teams.",
                        "plugins": [{"name": "ops-skill-library", "source": "./",
                                     "description": "Ops, product and data skills with a linted authoring standard."}]},
    }


def json_dump(obj) -> str:
    return json.dumps(obj, indent=2) + "\n"
