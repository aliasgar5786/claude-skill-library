import json
import pathlib
import shutil
import subprocess
import zipfile

import pytest
import yaml

from skilllib.core import catalog, collisions, lint, load_library, package, parse, version_check

ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = yaml.safe_load(open(ROOT / "library.yaml"))
GOOD = ROOT / "skills" / "prd-drafter" / "SKILL.md"


@pytest.fixture
def lib(tmp_path):
    shutil.copytree(ROOT / "skills", tmp_path / "skills")
    shutil.copytree(ROOT / "evals" / "triggers", tmp_path / "evals" / "triggers")
    return tmp_path


def write(lib, name, front, body="# x\n"):
    d = lib / "skills" / name; d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text("---\n" + front + "\n---\n" + body)


def rules(findings, skill):
    return {f[1] for f in findings if f[0] == skill}


VALID = ('name: {n}\ndescription: "Does a thing for the ops team with enough detail to route well. Use when someone asks '
         'for the thing in any wording. Not for other things."\nmetadata:\n  version: "1.0.0"\n  owner: ops\n'
         '  category: operations\n  status: approved')


def test_shipped_library_is_clean():
    findings = lint(ROOT, CFG)
    assert [f for f in findings if f[2] == "error"] == []


def test_valid_new_skill_passes(lib):
    write(lib, "new-skill", VALID.format(n="new-skill"))
    assert rules(lint(lib, CFG), "new-skill") <= {"L13"}


def test_unquoted_colon_in_description_is_caught(lib):
    write(lib, "colon-skill", "name: colon-skill\ndescription: Writes reports: weekly ones. Use when asked.")
    assert "L01" in rules(lint(lib, CFG), "colon-skill")


@pytest.mark.parametrize("name,ok", [("good-name", True), ("Bad-Name", False), ("double--hyphen", False),
                                     ("-lead", False), ("claude-helper", False), ("x" * 65, False)])
def test_name_rules(lib, name, ok):
    write(lib, name, VALID.format(n=name))
    assert ("L02" not in rules(lint(lib, CFG), name)) == ok


def test_name_must_match_folder(lib):
    write(lib, "folder-a", VALID.format(n="folder-b"))
    assert "L02" in rules(lint(lib, CFG), "folder-a")


def test_vague_description_fails(lib):
    write(lib, "vague", VALID.format(n="vague").split("\ndescription")[0] + '\ndescription: "Helps with reports."'
          + "\nmetadata:\n  version: \"1.0.0\"\n  owner: ops\n  category: operations\n  status: approved")
    r = rules(lint(lib, CFG), "vague")
    assert {"L04", "L05"} <= r


def test_description_over_1024_and_xml(lib):
    long = "Use when x. " + "a" * 1030
    write(lib, "longd", VALID.format(n="longd").replace('"Does a thing', f'"<b>{long}</b> Does a thing'))
    assert "L03" in rules(lint(lib, CFG), "longd")


def test_unknown_skill_reference(lib):
    write(lib, "refs", VALID.format(n="refs").replace("Not for other things.", "Not for X (use ghost-skill)."))
    assert "L07" in rules(lint(lib, CFG), "refs")


def test_unquoted_version_number_must_be_string(lib):
    write(lib, "numver", VALID.format(n="numver").replace('version: "1.0.0"', "version: 1.0"))
    assert "L08" in rules(lint(lib, CFG), "numver")


def test_missing_referenced_file(lib):
    write(lib, "linky", VALID.format(n="linky"), "# x\nSee [guide](references/GUIDE.md) and run scripts/go.py\n")
    msgs = [f[3] for f in lint(lib, CFG) if f[0] == "linky" and f[1] == "L10"]
    assert len(msgs) == 2


def test_secret_detected(lib):
    write(lib, "leaky", VALID.format(n="leaky"), "# x\napi_key = FAKE_KEY_1234567890\n")
    assert "L11" in rules(lint(lib, CFG), "leaky")


def test_deprecated_needs_replacement(lib):
    write(lib, "old-skill", VALID.format(n="old-skill").replace("status: approved", "status: deprecated"))
    assert "L12" in rules(lint(lib, CFG), "old-skill")


def test_unbounded_overlap_flagged_bounded_overlap_not(lib):
    a = VALID.format(n="status-a").replace("Does a thing for the ops team", "Writes weekly project status reports with risks and milestones for leadership")
    b = VALID.format(n="status-b").replace("Does a thing for the ops team", "Writes weekly project status updates with risks and milestones for leadership")
    write(lib, "status-a", a); write(lib, "status-b", b)
    assert any(f[1] == "L14" for f in lint(lib, CFG))
    write(lib, "status-b", b.replace("Not for other things.", "Not for monthly reviews (use status-a)."))
    assert not any(f[1] == "L14" and "status" in f[0] for f in lint(lib, CFG))


def test_collisions_symmetric_and_sorted():
    c = collisions(load_library(ROOT), 0.0)
    sims = [x[2] for x in c]
    assert sims == sorted(sims, reverse=True) and all(0 <= s <= 1.0001 for s in sims)


def test_catalog_lists_every_skill():
    md, rows = catalog(ROOT)
    assert len(rows) == 10 and all(f"[{r['name']}]" in md for r in rows)


def test_package_is_reproducible_and_rooted(tmp_path):
    a = package(ROOT, tmp_path / "a"); b = package(ROOT, tmp_path / "b")
    assert [p.read_bytes() for p in a] == [p.read_bytes() for p in b]
    names = zipfile.ZipFile(a[0]).namelist()
    assert names[0].split("/")[0] == a[0].name.rsplit("-", 1)[0] and any(n.endswith("SKILL.md") for n in names)


def test_version_check_requires_bump(lib):
    g = lambda *a: subprocess.run(["git", *a], cwd=lib, check=True, capture_output=True)
    g("init", "-q"); g("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "--allow-empty", "-qm", "root")
    g("add", "-A"); g("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "base")
    md = lib / "skills" / "prd-drafter" / "SKILL.md"
    md.write_text(md.read_text() + "\n- extra rule\n")
    assert version_check(lib, "HEAD") != []
    md.write_text(md.read_text().replace('version: "1.0.0"', 'version: "1.1.0"'))
    assert version_check(lib, "HEAD") == []


def test_plugin_manifests_are_valid_json():
    for f in ["plugin.json", "marketplace.json"]:
        json.loads((ROOT / ".claude-plugin" / f).read_text())
    m = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    assert m["plugins"][0]["source"].startswith("./") and {"name", "owner", "plugins"} <= set(m)


def test_every_skill_has_trigger_cases():
    for s in load_library(ROOT):
        t = yaml.safe_load(open(ROOT / "evals" / "triggers" / f"{s.name}.yaml"))
        assert t["should_trigger"]


def test_parse_reads_metadata():
    assert parse(GOOD).version == "1.0.0"
