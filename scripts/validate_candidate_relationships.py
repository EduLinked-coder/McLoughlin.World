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

# Candidate case-study investigation bindings: source and concept membership only.
cases = json.loads((base / "case-study-investigation-bindings.json").read_text(encoding="utf-8"))
assert cases["baseline"] == "0.1.0" and cases["status"] == "candidate"
allowed_files = {"offaly-archival-mappings.json", "offaly-chernobyl-1986.json", "ireland-thyroid-cancer-1994-2019.json"}
case_sources = {name: json.loads((base / name).read_text(encoding="utf-8")) for name in allowed_files}
def check_source(row):
    assert row["caseFile"] in allowed_files
    source = case_sources[row["caseFile"]]
    references = {x["reference"] for x in source.get("records", [])} | {x["ref"] for x in source.get("sources", [])}
    assert row["reference"] in references
    assert row["causalAttribution"] == "not_established"
    assert row["question"] and row["competingExplanations"] and row["requiredEvidence"]
for row in cases["bindings"]:
    check_source(row)
    assert row["concept"] in uris and row["relation"] == "investigation_lens" and row["status"] == "candidate"
for row in cases["caseQuestions"]:
    check_source(row)
    assert row["status"] == "unanswered"
assert len({(r["caseFile"], r["reference"], r["concept"]) for r in cases["bindings"]}) == len(cases["bindings"])
print(f"Validated {len(cases['bindings'])} candidate investigation bindings; no causal findings asserted.")


# Cross-domain candidate relationships and contextual UN target mappings.
harm = json.loads((base / "harm-recognition-un-sdg.json").read_text(encoding="utf-8"))
assert harm["baseline"] == "0.1.0" and harm["status"] == "candidate"
targets = {t["id"]: t for t in harm["targets"]}
assert len(targets) == len(harm["targets"])
for target, item in targets.items():
    assert re.fullmatch(r"\d+\.(?:\d+|[a-z])", target)
    assert item["source"] == "https://sdgs.un.org/goals/goal" + target.split(".")[0]
ids = {r["id"] for r in harm["relationships"]}
assert len(ids) == len(harm["relationships"])
for row in harm["relationships"]:
    assert row["id"].startswith("ssa:") and row["domain"] and row["range"]
    assert row["definition"] and row["requiredEvidence"]
    assert row["status"] == "candidate" and row["inference"] == "investigate_or_assess_only"
    assert row["sdgTargets"] and all(t["target"] in targets and t["relation"] == "potential_relevance_when_context_matches" for t in row["sdgTargets"])
assert harm["decisionBoundary"]["externalShutdownAuthority"] is False
assert harm["decisionBoundary"]["consequentialActionRequiresApplicableAuthority"] is True
assert all(e["predicate"] in ids and e["scenario"] and e["expected"] for e in harm["examples"])
print(f"Validated {len(ids)} harm-recognition candidates and {len(targets)} UN target references; semantic review remains required.")

# Robodebt comparative case and future-check requirements.
rd = json.loads((base / "robodebt-comparative-case.json").read_text(encoding="utf-8"))
assert rd["status"] == "candidate" and rd["baseline"] == harm["baseline"]
source_ids = {s["id"] for s in rd["sources"]}
assert len(source_ids) == len(rd["sources"])
assert all(o["source"] in source_ids and o["mappingStatus"] == "candidate" and o["requiredCheck"] and set(o["predicates"]) <= ids for o in rd["observations"])
assert all(a["source"] in source_ids and set(a["predicates"]) <= ids for a in rd["internationalAlignments"])
assert set(rd["sdgTargets"]) <= set(targets)
assert len({c["id"] for c in rd["futureChecks"]}) == len(rd["futureChecks"])
assert all(c["acceptance"] and c["status"] in {"not_run", "pass", "fail", "unknown"} for c in rd["futureChecks"])
assert rd["decisionBoundary"]["noExternalEnforcementAuthority"] is True
print("Validated Robodebt candidate reference integrity and future-check requirements.")

# Comparative water cases reuse the existing candidate predicate and SDG register.
water = json.loads((base / "water-comparative-cases.json").read_text(encoding="utf-8"))
assert water["status"] == "candidate" and water["baseline"] == harm["baseline"]
water_sources = {s["id"] for s in water["sources"]}
assert len(water_sources) == len(water["sources"])
water_case_ids = {c["id"] for c in water["cases"]}
assert len(water_case_ids) == len(water["cases"])
observations = [o for c in water["cases"] for o in c["observations"]]
assert len({o["id"] for o in observations}) == len(observations)
for c in water["cases"]:
    assert set(c["sdgTargets"]) <= set(targets)
for o in observations:
    assert o["source"] in water_sources and set(o["predicates"]) <= ids
    assert o["mappingStatus"] == "candidate" and o["causalAttribution"] == "not_established_by_mapping"
    assert o["question"] and o["competingExplanations"] and o["requiredEvidence"]
for link in water["comparisons"]:
    assert {link["from"], link["to"]} <= water_case_ids | {rd["id"]}
    assert link["predicate"] in ids and link["basis"]
assert all((base / c["file"]).is_file() and c["qualification"] for c in water["existingContext"])
assert len({c["id"] for c in water["futureChecks"]}) == len(water["futureChecks"])
assert all(c["acceptance"] and c["status"] in {"not_run", "pass", "fail", "unknown"} for c in water["futureChecks"])
assert water["decisionBoundary"]["noExternalEnforcementAuthority"] is True
assert water["decisionBoundary"]["noInferredIndividualExposure"] is True
print(f"Validated {len(observations)} candidate water observations and {len(water['comparisons'])} comparative links.")

# Public Offaly projection: validation checks structure, not disclosure clearance.
def validate_offaly_public_projection(case):
    assert set(case) == {
        "id", "baseline", "status", "jurisdiction", "sources", "publicProjection",
        "observations", "sdgTargets", "futureChecks", "contributorProtocol",
        "decisionBoundary", "verificationNote",
    }
    allowed_sources = {"national": "COI", "diocese": "MEATH"}
    assert case["publicProjection"] == {
        "institutionLevelAllegationDetail": "withheld",
        "permittedObservationScopes": list(allowed_sources),
        "restrictedEvidenceReview": "authorised_source_system_only",
    }
    source_ids = {source["id"] for source in case["sources"]}
    assert len(source_ids) == len(case["sources"])
    assert source_ids == {"SCOPING", "COI", "MEATH", "UN"}
    assert all(set(source) == {
        "id", "url", "authority", "locator", "scope", "reviewStatus",
    } for source in case["sources"])
    for row in case["observations"]:
        assert set(row) == {
            "id", "source", "scope", "fact", "predicates", "question",
            "competingExplanations", "requiredEvidence", "mappingStatus",
        }
        assert row["source"] == allowed_sources.get(row["scope"])
        assert set(row["predicates"]) <= ids
        assert row["mappingStatus"] == "candidate" and row["requiredEvidence"] and row["competingExplanations"]


safe = json.loads((base / "offaly-safeguarding-case.json").read_text(encoding="utf-8"))
assert safe["baseline"] == harm["baseline"] and safe["status"] == "candidate"
assert set(safe["sdgTargets"]) <= set(targets)
validate_offaly_public_projection(safe)
assert len({c["id"] for c in safe["futureChecks"]}) == len(safe["futureChecks"])
assert all(c["acceptance"] and c["status"] in {"not_run", "pass", "fail", "unknown"} for c in safe["futureChecks"])
assert safe["decisionBoundary"]["noAutomaticVictimOrOffenderDetermination"] is True
assert safe["contributorProtocol"]["safeguards"]
print("Validated Offaly safeguarding candidate references and contributor checks.")

# Redcliffe institutional identity and safeguarding: no inferred concealment or liability.
red = json.loads((base / "redcliffe-institutional-identity-case.json").read_text(encoding="utf-8"))
assert red["status"] == "candidate" and red["baseline"] == harm["baseline"]
red_sources = {s["id"] for s in red["sources"]}
assert len(red_sources) == len(red["sources"])
assert set(red["sdgTargets"]) <= set(targets)
for row in red["identityEvents"]:
    assert set(row["sourceIds"]) <= red_sources and row["qualification"]
for row in red["observations"]:
    assert set(row["sourceIds"]) <= red_sources and set(row["predicates"]) <= ids
    assert row["status"] == "candidate" and row["alternatives"] and row["requiredEvidence"]
assert all(r["concept"] in uris and r["relation"] == "investigation_lens" for r in red["conceptLinks"])
assert all((base / r["caseFile"]).is_file() and r["predicate"] in ids for r in red["comparisons"])
assert len({c["id"] for c in red["futureChecks"]}) == len(red["futureChecks"])
assert all(c["acceptance"] and c["status"] in {"not_run","pass","fail","unknown"} for c in red["futureChecks"])
assert red["decisionBoundary"]["noInferredConcealment"] is True
print("Validated Redcliffe candidate identity and safeguarding references.")

# Australian grant access: affiliation is descriptive, not a decision rule.
grant = json.loads((base / "australian-grant-access-case.json").read_text(encoding="utf-8"))
assert grant["baseline"] == harm["baseline"] and grant["status"] == "candidate"
g_sources = {s["id"] for s in grant["sources"]}
g_orgs = {o["id"] for o in grant["organisations"]}
g_opps = {o["id"] for o in grant["opportunities"]}
assert len(g_sources) == len(grant["sources"]) and len(g_orgs) == len(grant["organisations"]) and len(g_opps) == len(grant["opportunities"])
for o in grant["organisations"]:
    assert o["classification"] in grant["classificationPolicy"]["categories"] and set(o["evidence"]) <= g_sources
    assert o["qualification"] and (o["evidence"] or o["classification"] == "unknown")
assert all(o["source"] in g_sources for o in grant["opportunities"])
assert len({a["id"] for a in grant["awards"]}) == len(grant["awards"])
for a in grant["awards"]:
    assert a["organisation"] in g_orgs and a["opportunity"] in g_opps and a["source"] in g_sources and a["approvedAUD"] >= 0
assert all(set(o["predicates"]) <= ids and o["requiredEvidence"] for o in grant["observations"])
assert set(grant["sdgTargets"]) <= set(targets)
assert len({c["id"] for c in grant["futureChecks"]}) == len(grant["futureChecks"])
assert all(c["acceptance"] and c["status"] in {"not_run","pass","fail","unknown"} for c in grant["futureChecks"])
assert grant["decisionBoundary"]["noAffiliationBasedExclusion"] is True
print("Validated Australian grant access candidate references.")

# Wikidata crosswalk: typed candidate references, not owl:sameAs or publication authority.
wd = json.loads((base / "wikidata-crosswalk.json").read_text(encoding="utf-8"))
assert wd["baseline"] == harm["baseline"] and wd["status"] == "candidate"
assert len({b["qid"] for b in wd["bindings"]}) == len(wd["bindings"])
def valid_wikidata_case_reference(binding, case):
    """Resolve a typed local reference, not an external identity assertion."""
    local_ref = binding.get("localRef")
    role = binding.get("localRefRole")
    relation = binding.get("relation")
    if role == "successor_institution":
        return relation == "institution_identity_candidate" and any(
            event.get("id") == local_ref and event.get("successorLabel") == binding.get("label")
            for event in case.get("identityEvents", [])
        )
    if role == "case_subject":
        return relation in {
            "event_identity_candidate", "related_legal_case_not_event",
            "related_report_not_event", "related_article_not_event",
        } and (case.get("id") == local_ref or any(
            row.get("id") == local_ref for row in case.get("cases", [])
        ))
    return False

for b in wd["bindings"]:
    assert re.fullmatch(r"Q[1-9][0-9]*", b["qid"])
    assert b["source"] == "https://www.wikidata.org/wiki/" + b["qid"]
    assert b["mappingStatus"] == "candidate" and b["retrievalStatus"] == "retrieved"
    assert (base / b["caseFile"]).is_file() and b["localRef"] and b["relation"]
    case = json.loads((base / b["caseFile"]).read_text(encoding="utf-8"))
    assert valid_wikidata_case_reference(b, case), (b["qid"], b["localRef"], b.get("localRefRole"))
assert all(re.fullmatch(r"P[1-9][0-9]*", p["id"]) for p in wd["properties"])
assert wd["discoveryProtocol"]["missingResultMeansNonexistence"] is False
assert wd["discoveryProtocol"]["publicationAuthorityGranted"] is False
assert len({c["id"] for c in wd["futureChecks"]}) == len(wd["futureChecks"])
print("Validated Wikidata candidate crosswalk structure; no external edits authorised.")

# Advisory protective response fixtures.
from assess_candidate_protective_response import assess
protect = json.loads((base / "protective-response.json").read_text(encoding="utf-8"))
assert protect["status"] == "candidate"
assert set(protect["relationshipRefs"]) <= ids
assert protect["decisionBoundary"]["advisoryOnly"] is True
assert protect["decisionBoundary"]["externalShutdownAuthority"] is False
for fixture in protect["examples"]:
    assert assess(fixture["input"]) == fixture["expected"], fixture["id"]
assert assess({}) == "review_incomplete_evidence"
print("Validated candidate protective response advisory fixtures; no runtime enforcement.")

# Realised legal protection: denominators, references and advisory fixtures.
from assess_candidate_protective_response import assess_realised_access
legal = json.loads((base / "legal-aid-realised-access-case.json").read_text(encoding="utf-8"))
assert legal["status"] == "candidate" and legal["baseline"] == harm["baseline"]
legal_sources = {s["id"] for s in legal["sources"]}
assert len(legal_sources) == len(legal["sources"])
assert all(c["source"] in legal_sources and set(c["predicates"]) <= ids and c["qualification"] and c["requiredEvidence"] for c in legal["cases"])
assert set(legal["sdgTargets"]) <= set(targets)
m = legal["metrics"]["newApplications"]
assert m["received"] == m["approved"] + m["refused"]
assert sum(r["received"] for r in m["byLaw"]) == m["received"]
assert sum(r["approved"] for r in m["byLaw"]) == m["approved"]
review = legal["metrics"]["reconsiderations"]
assert abs(review["overturnedWithoutNewInformation"] / review["requests"] - review["shareReported"]) < 0.001
assert len({c["id"] for c in legal["futureChecks"]}) == len(legal["futureChecks"])
assert all(c["acceptance"] and c["status"] in {"not_run","pass","fail","unknown"} for c in legal["futureChecks"])
assert all((base / c["file"]).is_file() for c in legal["comparisons"])
for fixture in protect["realisedAccess"]["examples"]:
    assert assess_realised_access(fixture["input"]) == fixture["expected"], fixture["id"]
assert assess_realised_access({}) == "retain_unresolved_verify_access"
print("Validated legal aid case references, denominators and realised-access advisory fixtures.")

# Centrelink: review rights are not realised protection.
centre = json.loads((base / "centrelink-realised-protection-case.json").read_text(encoding="utf-8"))
assert centre["status"] == "candidate" and centre["baseline"] == harm["baseline"]
centre_sources = {s["id"] for s in centre["sources"]}
assert len(centre_sources) == len(centre["sources"])
assert len({o["id"] for o in centre["observations"]}) == len(centre["observations"])
assert all(o["source"] in centre_sources and set(o["predicates"]) <= ids and o["qualification"] and o["requiredEvidence"] for o in centre["observations"])
assert set(centre["sdgTargets"]) <= set(targets)
assert all((base / r["file"]).is_file() for r in centre["comparisons"])
assert len({r["id"] for r in centre["futureChecks"]}) == len(centre["futureChecks"])
assert centre["decisionBoundary"]["noAutomaticEligibilityDetermination"] is True
print("Validated Centrelink candidate case references.")

# Procedural accessibility: separate stage completion, comprehension and support.
from assess_candidate_protective_response import assess_procedural_access, assess_pathway_outcome
proc = json.loads((base / "procedural-access.json").read_text(encoding="utf-8"))
assert proc["status"] == "candidate" and proc["baseline"] == harm["baseline"]
assert set(proc["relationshipRefs"]) <= ids
assert len({s["id"] for s in proc["stages"]}) == len(proc["stages"])
assert all(set(s["requiredDimensions"]) == set(proc["dimensions"]) for s in proc["stages"])
for binding in proc["caseBindings"]:
    case = json.loads((base / binding["file"]).read_text(encoding="utf-8"))
    assert set(binding["observations"]) <= {o["id"] for o in case.get("observations", case.get("cases", []))}
for fixture in proc["examples"]:
    assert assess_procedural_access(fixture["input"]) == fixture["expected"], fixture["id"]
assert assess_procedural_access({}) == "retain_unresolved_verify_stage"
assert assess_pathway_outcome({"procedure": proc["examples"][0]["input"], "outcome": {"deliveryVerified": True, "timely": True, "accessible": True, "outcomeVerified": True}}) == "retain_unresolved_assess_support"
assert assess_pathway_outcome({"procedure": proc["examples"][3]["input"], "outcome": {"deliveryVerified": True, "timely": True, "accessible": True, "outcomeVerified": True}}) == "record_verified_scoped_outcome"
print("Validated procedural access references and advisory fixtures.")

# Charter and public intervention mappings are candidate, not authority or outcome claims.
align = json.loads((base / "charter-intervention-alignment.json").read_text(encoding="utf-8"))
assert align["baseline"] == harm["baseline"] and align["status"] == "candidate"
assert set(align["relationshipRefs"]) <= ids
assert len({r["id"] for r in align["resources"]}) == len(align["resources"])
assert all(set(r["predicates"]) <= ids and set(r["stages"]) <= {s["id"] for s in proc["stages"]} and r["qualification"] for r in align["resources"])
assert all((base / r["file"]).is_file() for r in align["caseBindings"])
assert (base / align["charter"]["licensing"]["sourceFile"]).is_file()
assert len({r["id"] for r in align["futureChecks"]}) == len(align["futureChecks"])
assert align["decisionBoundary"]["noExternalEnforcementAuthority"] is True
assert align["decisionBoundary"]["noAffiliationBasedExclusion"] is True
print("Validated candidate Charter and intervention references.")

# Reciprocal contribution shape and exact duplicate validation.
from validate_reciprocal_contribution import validate, validate_directory, test_public_source_boundary
test_public_source_boundary()
reciprocal = json.loads((base / "reciprocal-contribution.json").read_text(encoding="utf-8"))
assert reciprocal["status"] == "candidate" and set(reciprocal["relationshipRefs"]) <= ids
assert reciprocal["destination"]["automaticCanonicalPromotion"] is False
sample = json.loads((base / "example-finding.json").read_text(encoding="utf-8"))
assert len(validate(sample)) == 64
bad = dict(sample, disclosure={})
try:
    validate(bad)
except ValueError:
    pass
else:
    raise AssertionError("Invalid disclosure attestation accepted")
print("Structurally valid reciprocal contributions:", validate_directory())

# Source-side DOKS discovery binding: no independent admission claim.
doks = json.loads((base / "doks-discovery-binding.jsonld").read_text(encoding="utf-8"))
assert doks["status"] == "candidate_source_side_binding"
doks_nodes = {r["id"] for r in doks["@graph"]}
assert len(doks_nodes) == len(doks["@graph"])
assert all(r["liveVerified"] is False and r["admission"] == "unverified" for r in doks["@graph"])
assert all(r["subject"] in doks_nodes and r["object"] in doks_nodes for r in doks["@graph"] if r["type"] == "doks:Relationship")
assert all((root / r["path"]).is_file() for r in doks["entryPoints"])
assert doks["admission"]["publicExportAdmitted"] is False
assert doks["boundaries"]["sourceAuthorityTransfers"] is False
assert doks["boundaries"]["privatePackageDisclosure"] is False
print("Validated candidate DOKS source-side discovery references.")

# Identifier-first public evidence preparation; no external automation.
intake = json.loads((base / "public-evidence-intake.json").read_text(encoding="utf-8"))
assert intake["status"] == "candidate"
assert set(intake["input"]["required"]) == {"identifier", "publicDisclosureConfirmed"}
assert intake["input"]["conceptRequired"] is False
assert intake["input"]["ontologyRevisionRequired"] is False
assert intake["submissionRoute"]["method"] == "manual_copy_and_submit"
assert all(intake["boundaries"][k] is False for k in ("externalExecution", "automaticNetworkSubmission", "automaticCrawling", "automaticCanonicalPromotion", "privateDataAllowed"))
assert (root / intake["entryPage"]).is_file()
assert reciprocal["publicIntake"]["existingCanonicalCandidateValidationRetained"] is True
print("Validated candidate identifier-first intake references.")

# DOKS concept discovery index: registry integrity, not live link verification.
concept_index = json.loads((base / "doks-concept-discovery.json").read_text(encoding="utf-8"))
assert concept_index["status"] == "candidate"
concept_urls = {r["url"] for r in concept_index["concepts"]}
assert concept_urls == uris and len(concept_index["concepts"]) == len(uris)
source_keys = {r["id"] for r in concept_index["sources"]}
assert len(source_keys) == len(concept_index["sources"])
assert all(r["concept"] in concept_urls and r["source"] in source_keys and r["equivalence"] is False and r["endorsement"] is False for r in concept_index["links"])
assert len({(r["concept"],r["source"],r["locator"]) for r in concept_index["links"]}) == len(concept_index["links"])
assert all(r["linkStatus"] == "registry_verified_live_unverified" for r in concept_index["concepts"])
assert concept_index["reverseDiscovery"]["externalWikidataEdits"] is False
print("Validated DOKS concept discovery registry and candidate references.")

# Residual concept coverage and public example reference integrity.
assert {r["concept"] for r in concept_index["links"]} == concept_urls
assert all(set(r["concepts"]) <= concept_urls and r["relation"] == "candidate_intervention_example" for r in concept_index["publicExamples"])
assert concept_index["wikidataProposalReview"]["externalEdits"] is False
print("Validated full candidate authority coverage and public intervention references.")

# Publication references preserve DOI resolution uncertainty.
assert len({r["id"] for r in concept_index["originalPublications"]}) == len(concept_index["originalPublications"])
assert all(set(r["concepts"]) <= concept_urls and r["basis"] for r in concept_index["originalPublications"])
assert all(r.get("doiResolution") == "attempted_unavailable" for r in concept_index["originalPublications"] if r.get("reportedDOIs"))
assert all(r["status"] == "indexed_reference_only_doi_resolution_failed" for r in concept_index["pendingPublicationDiscovery"])

# Retained ORCID catalogue: preserve DOI identity and evidence limitations.
works = concept_index["authoredWorkDiscovery"]["works"]
assert len(works) == 42 and len({w["doi"] for w in works}) == 42
assert all(w["doiUrl"].lower() == "https://doi.org/" + w["doi"] and set(w["concepts"]) <= concept_urls for w in works)
assert all(w["verification"] == "source_export_identifier_match_resolver_unverified" and w["relation"] == "candidate_title_based_discovery_lens" for w in works)
assert all(w.get("pairedDOI") in {x["doi"] for x in works} for w in works if "pairedDOI" in w)


# Semantic maturation: closed local vocabulary, explicit non-entailment and advisory boundaries.
policy = harm["executionAssessmentPolicy"]
types = policy["typePolicy"]
catalog = types["catalog"]
type_ids = {t["id"] for t in catalog}
assert len(type_ids) == len(catalog)
assert type_ids == {r[k] for r in harm["relationships"] for k in ("domain", "range")}
assert all(t["definition"].strip() and t["family"] and t["status"] == "candidate"
           and t["formalEntailment"] is False for t in catalog)
assert all(types[k] is False for k in ("automaticSubclassInference", "automaticUnionInference", "automaticEquivalence"))
distinctions = harm["semanticDistinctions"]
assert distinctions["status"] == "candidate" and distinctions["automaticEntailment"] is False
pairs = distinctions["pairs"]
assert len({frozenset((p["left"], p["right"])) for p in pairs}) == len(pairs)
assert all(p["left"] != p["right"] and {p["left"], p["right"]} <= ids and p["reason"].strip() for p in pairs)
assert policy["unknownIsNotFalse"] is True
assert all(policy[k] is False for k in ("automaticPredicateAssertion", "automaticEnforcement", "canonicalReleasePromotion"))
import assess_candidate_protective_response as advisory
for row in harm["relationships"]:
    e = row["executionAssessment"]
    assert e["predicateTruthEstablished"] is False and e["externalActionAuthority"] is False
    assert e["classification"] in ("descriptive_candidate", "advisory_binding_partial")
    if e["classification"] == "advisory_binding_partial":
        assert e["function"] in ("assess", "assess_realised_access", "assess_procedural_access")
        assert callable(getattr(advisory, e["function"]))
        assert e["bindingKind"] in ("recommendation", "supplied_evidence_flag", "partial_input_proxy")
    else:
        assert "function" not in e and "bindingKind" not in e
# Negative cases exercise actual existing advisory functions, not factual entailment.
complete = dict(deliveryVerified=True, timely=True, accessible=True, outcomeVerified=True)
for key in complete:
    for value in (None, False):
        assert assess_realised_access(dict(complete, **{key: value})) != "record_verified_scoped_outcome"
assert assess_realised_access({"referral": True, "approved": True}) == "retain_unresolved_verify_access"
assert assess_pathway_outcome({"procedure": {}, "outcome": complete}) == "retain_unresolved_verify_stage"
assert assess_procedural_access({"requiredStages": ["a", "a"], "stages": []}) == "retain_unresolved_verify_stage"
assert assess_procedural_access({"requiredStages": ["a"], "stages": [{"id": "a"}, {"id": "a"}]}) == "retain_unresolved_verify_stage"
print(f"Validated {len(type_ids)} local type definitions, {len(pairs)} non-entailment declarations and negative advisory fixtures; no formal inference authorised.")


# Compositional interoperability: reuse the existing evaluators across case domains.
from assess_candidate_protective_response import assess_composed_access
from copy import deepcopy
heritage = json.loads((base / "heritage-realised-access-case.json").read_text(encoding="utf-8"))
assert heritage["status"] == "candidate" and set(heritage["relationshipRefs"]) <= ids
assert all((base / f).is_file() for f in heritage["inherits"])
assert len(set(heritage["journeyStages"])) == len(heritage["journeyStages"])
assert len({c["id"] for c in heritage["futureChecks"]}) == len(heritage["futureChecks"])
assert all(c["acceptance"] and c["status"] in {"not_run", "pass", "fail", "unknown"} for c in heritage["futureChecks"])

def synthetic_composition(stage_ids):
    return {"scopeMatched": True, "access": {
        "procedure": {"requiredStages": stage_ids, "stages": [
            dict(id=s, informationAccessible=True, understandingSupported=True,
                 completionFeasible=True, supportEffective=True, timely=True) for s in stage_ids]},
        "outcome": dict(deliveryVerified=True, timely=True, accessible=True, outcomeVerified=True)},
        "protection": dict(evidenceState="established_contribution", ongoing=False, serious=True,
            safeScopedRestriction=True, applicableAuthority=True, essentialServicesPreserved=True,
            independentRemediation=True, restorationAuthority=True)}

# Synthetic adapter consumption, not actual visitor or client outcomes.
for stages in (heritage["journeyStages"], [s["id"] for s in proc["stages"]]):
    record = synthetic_composition(stages)
    result = assess_composed_access(record)
    assert result["status"] == "recommend_scoped_closure_review"
    assert result["predicateAssertions"] == [] and result["externalActionAuthority"] is False
    bad = deepcopy(record)
    bad["access"]["procedure"]["stages"][-1]["completionFeasible"] = False
    assert assess_composed_access(bad)["status"] == "retain_unresolved"
    bad = deepcopy(record)
    bad["protection"]["ongoing"] = True
    result = assess_composed_access(bad)
    assert result["status"] == "retain_protective_review"
    assert result["protection"] == "recommend_cease_implicated_operation"
    bad = deepcopy(record)
    bad["protection"]["independentRemediation"] = False
    assert assess_composed_access(bad)["status"] == "retain_protective_review"
    bad = deepcopy(record)
    bad["scopeMatched"] = None
    assert assess_composed_access(bad)["status"] == "retain_unresolved_verify_scope"
    bad = deepcopy(record)
    bad["access"]["outcome"]["outcomeVerified"] = None
    assert assess_composed_access(bad)["status"] == "retain_unresolved"
    bad = deepcopy(record)
    bad["protection"] = None
    assert assess_composed_access(bad)["status"] == "retain_protective_review"
assert assess_composed_access(None)["status"] == "retain_unresolved_verify_scope"
assert assess(None) == "review_incomplete_evidence"
assert assess_realised_access([]) == "retain_unresolved_verify_access"
assert assess_procedural_access(None) == "retain_unresolved_verify_stage"
assert assess_pathway_outcome(None) == "retain_unresolved_verify_stage"
print("Validated synthetic heritage and procedural composition, malformed inputs and unresolved protective concerns; no actual outcome or adoption claimed.")


# Institutional exchange: evidence-qualified recognition and remedy regression.
from assess_candidate_protective_response import assess_institutional_exchange
exchange = protect["institutionalExchangeRecognition"]
fixture_ids = {c["id"] for c in examples["cases"]}
for fixture in exchange["evaluator"]["examples"]:
    assert fixture["fixtureRef"] in fixture_ids
    result = assess_institutional_exchange(fixture["input"])
    assert result["predicateAssertions"] == [] and result["externalActionAuthority"] is False
    if "finding" in fixture:
        assert fixture["finding"] in result["findings"], fixture
    if "absentFinding" in fixture:
        assert fixture["absentFinding"] not in result["findings"], fixture
    if "closure" in fixture:
        assert result["closure"] == fixture["closure"], fixture
assert assess_institutional_exchange({})["closure"] == "retain_unresolved"
assert assess_institutional_exchange({"scopeMatched": True, "answerComplete": "true"})["closure"] == "retain_unresolved"
assert assess_institutional_exchange({"scopeMatched": True, "remedyDelivered": True})["closure"] == "retain_unresolved"
assert "substantive_nonresponse" not in assess_institutional_exchange({"scopeMatched": True})["findings"]
print("Validated institutional exchange advisory fixtures; no factual or legal inference.")
