"""Validate candidate contribution structure locally. No network or writeback side effects."""
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parents[1] / "releases/ssa-ontology/candidate-relationship-extension"
CONTRACT = json.loads((BASE / "reciprocal-contribution.json").read_text(encoding="utf-8"))
REGISTRY = json.loads((BASE / "harm-recognition-un-sdg.json").read_text(encoding="utf-8"))
IDS = {r["id"] for r in REGISTRY["relationships"]}

def validate(record):
    if not isinstance(record, dict) or set(record) != set(CONTRACT["requiredFields"]):
        raise ValueError("Unexpected or missing fields")
    if record["schemaVersion"] != CONTRACT["version"] or record["status"] != "candidate":
        raise ValueError("Version/status")
    if record["findingType"] not in CONTRACT["findingTypes"] or record["target"] not in IDS:
        raise ValueError("Finding type or target")
    if not isinstance(record["ontologyRevision"], str) or not re.fullmatch(r"[0-9a-f]{40}", record["ontologyRevision"]):
        raise ValueError("Expected exact repository revision")
    for k in ("summary", "uncertainty"):
        if not isinstance(record[k], str) or not record[k].strip() or len(record[k]) > 4000:
            raise ValueError(k)
    if record["disclosure"] != {"publicOnly": True, "rightsChecked": True, "consentWhereApplicable": True, "containsRestrictedData": False}:
        raise ValueError("Disclosure attestation missing or incompatible")
    if not isinstance(record["sources"], list) or not record["sources"] or not isinstance(record["counterevidence"], list):
        raise ValueError("Source/counterevidence shape")
    for s in record["sources"] + record["counterevidence"]:
        if not isinstance(s, dict) or set(s) != {"url", "locator", "qualification"} or not all(isinstance(v, str) and v.strip() for v in s.values()):
            raise ValueError("Source shape")
        u = urlparse(s["url"])
        if u.scheme != "https" or not u.hostname or u.username or u.password or u.query or u.fragment or u.port:
            raise ValueError("Use a public HTTPS source URL without credentials, query or fragment; put locator separately")
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def validate_directory():
    seen = set()
    for path in sorted((BASE / "contributions").glob("*.json")):
        digest = validate(json.loads(path.read_text(encoding="utf-8")))
        if digest in seen or path.stem != digest:
            raise ValueError("Duplicate or non-digest filename: " + path.name)
        seen.add(digest)
    return len(seen)

if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(validate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
    elif len(sys.argv) == 1:
        print("Structurally valid candidate contributions:", validate_directory())
    else:
        raise SystemExit("Usage: validate_reciprocal_contribution.py [finding.json]")
