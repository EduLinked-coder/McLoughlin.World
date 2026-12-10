"""Validate candidate contribution structure locally. No network or writeback side effects."""
import hashlib
import ipaddress
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parents[1] / "releases/ssa-ontology/candidate-relationship-extension"
CONTRACT = json.loads((BASE / "reciprocal-contribution.json").read_text(encoding="utf-8"))
REGISTRY = json.loads((BASE / "harm-recognition-un-sdg.json").read_text(encoding="utf-8"))
IDS = {r["id"] for r in REGISTRY["relationships"]}

def validate_public_source_url(value):
    """Syntactic screening only; never resolve DNS or infer public visibility."""
    try:
        u = urlparse(value)
        host = u.hostname
        if u.scheme != "https" or not host or u.username or u.password or u.query or u.fragment or u.port:
            raise ValueError("unsafe")
        if any(ord(c) <= 32 or ord(c) == 127 or c == "\\" for c in value):
            raise ValueError("unsafe")
        host = host.rstrip(".").lower()
        if "." not in host or not re.fullmatch(r"[a-z0-9.-]+", host):
            raise ValueError("unsafe")
        if host.endswith((".local", ".localhost", ".internal", ".invalid", ".test", ".example", ".onion", ".lan", ".home", ".corp", ".arpa")) or host in {"example.com", "example.org", "example.net"}:
            raise ValueError("unsafe")
        if any(not label or label.startswith("-") or label.endswith("-") or len(label) > 63 for label in host.split(".")):
            raise ValueError("unsafe")
        try:
            ipaddress.ip_address(host)
        except ValueError:
            if host.split(".")[-1].isdigit():
                raise ValueError("unsafe")
        else:
            raise ValueError("unsafe")
        if re.search(r"%(?:00|0a|0d|5c)", value, re.I):
            raise ValueError("unsafe")
    except (ValueError, TypeError, UnicodeError):
        raise ValueError("Public source URL failed syntactic screening; verify visibility separately") from None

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
        validate_public_source_url(s["url"])
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def validate_directory():
    seen = set()
    directory = BASE / "contributions"
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        raise ValueError("Contribution root must be a real directory")
    for path in sorted(directory.iterdir()) if directory.exists() else ():
        if path.is_symlink() or not path.is_file():
            raise ValueError("Non-regular contribution entry")
        if path.suffix != ".json":
            if path.name in {".gitkeep", "README.md"}:
                continue
            raise ValueError("Unexpected contribution entry")
        digest = validate(json.loads(path.read_text(encoding="utf-8")))
        if digest in seen or path.stem != digest:
            raise ValueError("Duplicate or non-digest filename: " + path.name)
        seen.add(digest)
    return len(seen)

def test_public_source_boundary():
    for value in ("https://doi.org/10.1234/example", "https://github.com/owner/repo", "https://www.mcloughlin.world/"):
        validate_public_source_url(value)
    for value in ("https://localhost/", "https://127.0.0.1/", "https://[::1]/", "https://intranet.internal/", "https://example.com/", "https://host.test/", "https://user:secret@github.com/", "https://github.com/?token=secret", "https://github.com/#fragment", "https://github.com:443/", "https://github.com/%0a", "https://2130706433/", "https://127.1/"):
        try:
            validate_public_source_url(value)
        except ValueError:
            continue
        raise AssertionError("Unsafe synthetic URL accepted")

if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(validate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))))
    elif len(sys.argv) == 1:
        test_public_source_boundary()
        print("Structurally valid candidate contributions:", validate_directory())
    else:
        raise SystemExit("Usage: validate_reciprocal_contribution.py [finding.json]")
