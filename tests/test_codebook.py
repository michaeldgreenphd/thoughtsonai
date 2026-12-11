"""config/codebook.yaml and docs/codebook_v1.md must list the same codes.

Run from the repository root: python -m pytest -q
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
YAML_PATH = ROOT / "config" / "codebook.yaml"
MD_PATH = ROOT / "docs" / "codebook_v1.md"

CODED_SECTIONS = ("binary", "ai_role", "outcome", "failure_type")
ROW = re.compile(r"^\|\s*`([a-z_]+)`\s*\|")


def yaml_codes() -> dict[str, str]:
    """code -> section; dimension subcodes use the section 'dimensions/<dimension>'."""
    cb = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    out: dict[str, str] = {}
    for sec in CODED_SECTIONS:
        for code in cb[sec]:
            assert code not in out, f"{code} appears twice in the YAML"
            out[code] = sec
    for dim, body in cb["dimensions"].items():
        for code in body["subcodes"]:
            assert code not in out, f"{code} appears twice in the YAML"
            out[code] = f"dimensions/{dim}"
    for kind in cb["barrier_kind"]:
        out[kind] = "barrier_kind"
    return out


def md_codes() -> dict[str, str]:
    """code -> section, read from the first column of the tables in the markdown copy."""
    heading_to_section = {
        "Binary fields": "binary",
        "AI role": "ai_role",
        "Outcome": "outcome",
        "Failure type": "failure_type",
        "Barrier kind (derived, not coded)": "barrier_kind",
    }
    dim_headings = {
        "Affordability": "affordability",
        "Availability and accommodation": "availability_accommodation",
        "Approachability": "approachability",
        "Acceptability": "acceptability",
        "Appropriateness": "appropriateness",
    }
    out: dict[str, str] = {}
    section = None
    for line in MD_PATH.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = heading_to_section.get(line[3:].strip())
        elif line.startswith("### "):
            name = line[4:].split(" (")[0].strip()
            section = f"dimensions/{dim_headings[name]}" if name in dim_headings else None
        m = ROW.match(line)
        if m and section:
            code = m.group(1)
            assert code not in out, f"{code} appears twice in the markdown"
            out[code] = section
    return out


def test_same_codes_in_same_sections():
    y, m = yaml_codes(), md_codes()
    assert set(y) - set(m) == set(), f"in YAML only: {sorted(set(y) - set(m))}"
    assert set(m) - set(y) == set(), f"in markdown only: {sorted(set(m) - set(y))}"
    moved = {c: (y[c], m[c]) for c in y if y[c] != m[c]}
    assert not moved, f"codes in different sections (yaml, markdown): {moved}"


def test_version_matches():
    cb = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    assert f"`{cb['version']}`" in MD_PATH.read_text(encoding="utf-8")


def test_barrier_kind_members_are_subcodes():
    cb = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    subcodes = {c for body in cb["dimensions"].values() for c in body["subcodes"]}
    for kind, members in cb["barrier_kind"].items():
        assert set(members) <= subcodes, f"{kind} names codes that are not subcodes: {set(members) - subcodes}"


def test_markdown_barrier_kind_lists_match():
    cb = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    text = MD_PATH.read_text(encoding="utf-8")
    for kind, members in cb["barrier_kind"].items():
        row = next(l for l in text.splitlines() if l.startswith(f"| `{kind}` |"))
        listed = re.findall(r"`([a-z_]+)`", row.split("|")[2])
        assert listed == list(members), f"{kind}: markdown {listed} vs YAML {members}"
