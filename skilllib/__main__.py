"""python -m skilllib lint | catalog | collisions | version-check BASE | package | release VERSION"""
import json
import pathlib
import sys

import yaml

from .core import catalog, collisions, json_dump, lint, load_library, package, plugin_manifests, version_check

ROOT = pathlib.Path.cwd()


def main(argv):
    cfg = yaml.safe_load(open(ROOT / "library.yaml"))
    cmd = argv[0] if argv else "lint"
    if cmd == "lint":
        findings = lint(ROOT, cfg)
        for skill, rule, level, msg in findings:
            print(f"{level.upper():7} {rule} {skill}: {msg}")
        errs = sum(1 for f in findings if f[2] == "error")
        print(f"\n{len(load_library(ROOT))} skills, {errs} errors, {len(findings) - errs} warnings")
        return 1 if errs else 0
    if cmd == "collisions":
        for a, b, s in collisions(load_library(ROOT), float(argv[1]) if len(argv) > 1 else 0.2):
            print(f"{s:.2f}  {a}  <->  {b}")
        return 0
    if cmd == "catalog":
        md, rows = catalog(ROOT)
        (ROOT / "CATALOG.md").write_text(md)
        (ROOT / "catalog.json").write_text(json.dumps(rows, indent=2) + "\n")
        print(f"wrote CATALOG.md and catalog.json ({len(rows)} skills)")
        return 0
    if cmd == "version-check":
        probs = version_check(ROOT, argv[1] if len(argv) > 1 else "origin/main")
        print("\n".join(probs) or "ok: every changed skill has a higher version")
        return 1 if probs else 0
    if cmd == "package":
        for z in package(ROOT, ROOT / "dist"):
            print(z.relative_to(ROOT))
        return 0
    if cmd == "release":
        m = plugin_manifests(ROOT, argv[1])
        d = ROOT / ".claude-plugin"; d.mkdir(exist_ok=True)
        (d / "plugin.json").write_text(json_dump(m["plugin"]))
        (d / "marketplace.json").write_text(json_dump(m["marketplace"]))
        print("wrote .claude-plugin/plugin.json and marketplace.json")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
