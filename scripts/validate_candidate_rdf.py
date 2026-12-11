"""Build and validate an offline RDF projection of the SSA relationship proposals."""

import argparse
import json
import re
from pathlib import Path
from subprocess import check_output

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "releases/ssa-ontology/candidate-relationship-extension"
BASE = ROOT / PACKAGE
PROFILE = (
    "https://github.com/EduLinked-coder/McLoughlin.World/blob/main/"
    + PACKAGE + "/rdf-profile.md#"
)
CANONICAL = "https://www.mcloughlin.world/glossaries/ssa-lexicon/"
CONTEXT = {
    "ssa": PROFILE,
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "skos": "http://www.w3.org/2004/02/skos/core#",
    "prov": "http://www.w3.org/ns/prov#",
    "dct": "http://purl.org/dc/terms/",
    "schema": "https://schema.org/",
}


def project_relationships(registry, manifest, canonical_terms, revision):
    """Use only approved input paths and the existing candidate relationship register."""
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Use the full Git commit SHA of the source snapshot.")
    if registry["status"] != "candidate" or registry["baseline"] != manifest["release"]:
        raise ValueError("The proposal registry and release baseline disagree.")
    if manifest["canonicalOntology"] != CANONICAL:
        raise ValueError("Unexpected canonical ontology identifier.")

    snapshot = f"https://github.com/EduLinked-coder/McLoughlin.World/blob/{revision}/"
    source = {"@id": snapshot + PACKAGE + "/relationships.json"}
    description = {
        "@id": source["@id"] + "#candidate-rdf",
        "@type": ["schema:Dataset", "prov:Entity"],
        "schema:name": "SSA candidate relationship proposals",
        "dct:source": {
            "@id": manifest["canonicalOntology"],
            "dct:creator": manifest["creator"],
        },
        "prov:wasDerivedFrom": source,
        "ssa:baseline": manifest["release"],
        "ssa:reviewState": {"@id": "ssa:Proposed"},
    }
    statements = []
    pairs = set()
    for row in registry["relationships"]:
        if row["status"] != "proposed" or row["predicate"] != CONTEXT["skos"] + "related":
            raise ValueError("Only proposed SKOS associations can be projected.")
        pair = frozenset((row["subject"], row["object"]))
        if len(pair) != 2 or not pair <= canonical_terms or pair in pairs:
            raise ValueError("Expected a distinct, unique pair of canonical SSA terms.")
        pairs.add(pair)
        statements.append({
            "@type": ["rdf:Statement", "prov:Entity", "ssa:RelationshipProposal"],
            "rdf:subject": {"@id": row["subject"]},
            "rdf:predicate": {"@id": row["predicate"]},
            "rdf:object": {"@id": row["object"]},
            "dct:description": row["basis"],
            "prov:wasDerivedFrom": source,
            "ssa:reviewState": {"@id": "ssa:Proposed"},
        })
    return {"@context": CONTEXT, "@graph": [description, *statements]}


def validate_graph(graph):
    from pyshacl import validate

    return validate(
        graph,
        shacl_graph=str(BASE / "rdf-profile.shacl.ttl"),
        inference="none",
        do_owl_imports=False,
    )


def main():
    from rdflib import Graph, RDF, URIRef

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True, help="Exact clean source Git revision")
    parser.add_argument("--output", type=Path, help="Write validated candidate JSON-LD")
    args = parser.parse_args()

    # Read the source snapshot from Git so a working-tree edit cannot inherit
    # provenance from an unrelated commit. Never fetch or interpret remote data.
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("--revision requires a full Git commit SHA")

    def read_snapshot(path):
        return check_output(["git", "show", f"{args.revision}:{path}"], cwd=ROOT, text=True)

    registry = json.loads(read_snapshot(PACKAGE + "/relationships.json"))
    manifest = json.loads(read_snapshot("releases/ssa-ontology/v0.1.0/release-manifest.json"))
    canonical_terms = set(re.findall(
        re.escape(CANONICAL) + r"term/[a-z0-9-]+/",
        read_snapshot("concepts/ssa-ontology-v0.1.0/README.md"),
    ))
    candidate = project_relationships(registry, manifest, canonical_terms, args.revision)
    serialized = json.dumps(candidate, ensure_ascii=False, indent=2) + "\n"
    graph = Graph().parse(data=serialized, format="json-ld")
    conforms, _, report = validate_graph(graph)
    if not conforms:
        parser.exit(1, report)
    statement_count = len(set(graph.subjects(RDF.type, URIRef(PROFILE + "RelationshipProposal"))))
    if statement_count != len(registry["relationships"]):
        parser.exit(1, "Candidate statement count does not match the source registry.\n")
    if args.output:
        args.output.write_text(serialized, encoding="utf-8")
    print(f"SHACL passed for {statement_count} reified proposals. Source revision {args.revision}.")


if __name__ == "__main__":
    main()
