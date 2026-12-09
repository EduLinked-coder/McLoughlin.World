"""Validate candidate relationships without modifying published ontology."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = root / "releases/ssa-ontology/candidate-relationship-extension"
registry = (root / "concepts/ssa-ontology-v0.1.0/README.md").read_text(encoding="utf-8")
uris = set(re.findall(r"https://www\.mcloughlin\.world/glossaries/ssa-lexicon/term/[^/\s)]+/", registry))
data = json.loads((base / "relationships.json").read_text(encoding="utf-8"))
assert data["baseline"] == "0.1.0" and data["status"] == "candidate"
seen = set()
for row in data["relationships"]:
    assert row["subject"] in uris and row["object"] in uris
    assert row["subject"] != row["object"]
    assert row["predicate"] == "http://www.w3.org/2004/02/skos/core#related"
    assert row["status"] == "proposed" and row["basis"]
    key = frozenset((row["subject"], row["object"]))
    assert key not in seen
    seen.add(key)
examples = json.loads((base / "examples.json").read_text(encoding="utf-8"))
assert examples["status"] == "synthetic_only"
assert len({x["id"] for x in examples["cases"]}) == len(examples["cases"])
assert all(x["scenario"] and x["expected"] for x in examples["cases"])
print(f"Validated {len(seen)} candidate relationships; semantic review remains required.")
