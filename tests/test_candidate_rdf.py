"""Exercise candidate RDF boundaries with synthetic records only."""

import json
import unittest
from copy import deepcopy

from scripts.validate_candidate_rdf import CANONICAL, PROFILE, project_relationships, validate_graph

try:
    from pyshacl import validate
    from rdflib import Graph, Literal, Namespace, RDF, URIRef
    from rdflib.namespace import OWL, PROV, SKOS
except ImportError:
    if __name__ == "__main__":
        raise
    validate = None


@unittest.skipIf(validate is None, "Install the documented RDF validation toolchain")
class CandidateRdfTests(unittest.TestCase):
    def setUp(self):
        self.profile = Namespace(PROFILE)
        self.subject = URIRef(CANONICAL + "term/first/")
        self.object = URIRef(CANONICAL + "term/second/")
        self.manifest = {"release": "0.1.0", "canonicalOntology": CANONICAL, "creator": "Synthetic source author"}
        self.registry = {
            "status": "candidate", "baseline": "0.1.0", "relationships": [{
                "subject": str(self.subject), "object": str(self.object),
                "predicate": str(SKOS.related), "basis": "Synthetic association", "status": "proposed",
            }],
        }
        self.terms = {str(self.subject), str(self.object)}
        self.revision = "1" * 40

    def graph(self):
        projection = project_relationships(self.registry, self.manifest, self.terms, self.revision)
        return Graph().parse(data=json.dumps(projection), format="json-ld")

    def check(self, graph, expected):
        conforms, _, report = validate_graph(graph)
        self.assertEqual(conforms, expected, report)

    def test_reification_does_not_assert_the_association(self):
        graph = self.graph()
        self.check(graph, True)
        statement = graph.value(predicate=RDF.subject, object=self.subject, any=False)
        self.assertIn((statement, RDF.predicate, SKOS.related), graph)
        self.assertIn((statement, RDF.object, self.object), graph)
        self.assertNotIn((self.subject, SKOS.related, self.object), graph)

    def test_rejects_direct_claims_even_without_proposal_metadata(self):
        for predicate in (
            SKOS.related, SKOS.exactMatch, SKOS.closeMatch, OWL.sameAs,
            OWL.equivalentClass, OWL.equivalentProperty, OWL.imports,
            self.profile.causes, self.profile.empiricallyValidated,
        ):
            with self.subTest(predicate=predicate):
                graph = Graph()
                graph.add((self.subject, predicate, self.object))
                self.check(graph, False)

    def test_rejects_promoted_or_incomplete_proposal(self):
        graph = self.graph()
        statement = graph.value(predicate=RDF.subject, object=self.subject)
        graph.set((statement, self.profile.reviewState, self.profile.Approved))
        self.check(graph, False)
        graph.set((statement, self.profile.reviewState, self.profile.Proposed))
        graph.remove((statement, PROV.wasDerivedFrom, None))
        self.check(graph, False)

    def test_projection_rejects_unknown_terms_and_duplicate_symmetric_pairs(self):
        row = self.registry["relationships"][0]
        reversed_row = deepcopy(row)
        reversed_row["subject"], reversed_row["object"] = row["object"], row["subject"]
        self.registry["relationships"].append(reversed_row)
        with self.assertRaises(ValueError):
            self.graph()
        self.registry["relationships"].pop()
        row["object"] = CANONICAL + "term/unregistered/"
        with self.assertRaises(ValueError):
            self.graph()

    def review_record(self):
        graph = Graph()
        profile = self.profile
        record = URIRef("urn:test:record")
        for path, value in {
            profile.claimKind: profile.Observation,
            profile.findingStatus: profile.Counterexample,
            profile.reviewState: profile.Proposed,
            profile.sourceKind: profile.LivedExperience,
            profile.disclosure: profile.ReviewRequired,
            profile.consentState: profile.Unknown,
            PROV.wasDerivedFrom: URIRef("urn:test:source"),
            PROV.wasAttributedTo: URIRef("urn:test:source-agent"),
            PROV.wasGeneratedBy: URIRef("urn:test:activity"),
            profile.restitutionReview: URIRef("urn:test:restitution-review"),
        }.items():
            graph.add((record, path, value))
        graph.add((record, RDF.type, profile.ReviewRecord))
        graph.add((record, RDF.type, PROV.Entity))
        activity = graph.value(record, PROV.wasGeneratedBy)
        graph.add((activity, RDF.type, PROV.Activity))
        graph.add((activity, PROV.used, URIRef("urn:test:source")))
        graph.add((activity, PROV.wasAssociatedWith, URIRef("urn:test:accountable-agent")))
        return graph, record

    def test_preserves_distinct_claim_kinds_and_negative_result_roles(self):
        profile = self.profile
        graph, record = self.review_record()
        for kind in (
            profile.Observation, profile.Evidence, profile.Interpretation,
            profile.StructuralMechanism, profile.Consequence, profile.IntentAttribution,
            profile.LegalConclusion,
        ):
            graph.set((record, profile.claimKind, kind))
            self.check(graph, True)
        for role in (
            profile.Unresolved, profile.Counterexample, profile.CompetingExplanation,
            profile.Disagreement, profile.NullFinding, profile.AdverseFinding,
        ):
            graph.set((record, profile.findingStatus, role))
            self.check(graph, True)
        graph.add((record, profile.claimKind, profile.Observation))
        self.check(graph, False)

    def test_consent_scope_and_transformation_accountability(self):
        profile = self.profile
        graph, record = self.review_record()
        graph.remove((record, profile.consentState, None))
        self.check(graph, False)
        graph.set((record, profile.consentState, profile.DocumentedForScope))
        self.check(graph, False)
        graph.set((record, profile.consentScope, URIRef("urn:test:scope")))
        self.check(graph, True)
        graph.set((record, profile.consentState, profile.Withdrawn))
        self.check(graph, False)
        graph.remove((record, profile.consentScope, None))
        self.check(graph, True)
        activity = graph.value(record, PROV.wasGeneratedBy)
        graph.remove((activity, PROV.wasAssociatedWith, None))
        self.check(graph, False)

    def test_rejects_synthetic_label_on_real_source_kind_and_unexpected_payload(self):
        profile = self.profile
        graph, record = self.review_record()
        graph.set((record, profile.disclosure, profile.Synthetic))
        self.check(graph, False)
        graph.set((record, profile.disclosure, profile.ReviewRequired))
        graph.add((record, profile.privateCorrespondence, Literal("Synthetic restricted field")))
        self.check(graph, False)
