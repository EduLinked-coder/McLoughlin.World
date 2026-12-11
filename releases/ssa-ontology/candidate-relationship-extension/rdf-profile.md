# SSA candidate RDF profile

The local export reads the existing relationship register, concept registry and
release manifest from a specified Git commit. It produces JSON-LD for the
proposed cross-scheme SKOS associations. Each association is represented as an
RDF statement description. The output does not assert the described triple.
The source snapshot IRI records derivation through PROV-O. Dublin Core preserves
the source's creator, authority and version references. Schema.org Dataset
metadata supports discovery alongside the existing DOKS entry points. The
working profile identifiers are GitHub document fragments and carry no
canonical term or release authority.

## Offline conformance

Use the RDFLib and pySHACL versions in the existing
[Machine-Readable-Ontologies validation toolchain](https://github.com/EduLinked-Systems/Machine-Readable-Ontologies/blob/23dda0c6b5901a19b8bbe670abc956eefdca6351/requirements-validation.txt)
in an isolated Python environment. From the repository root, run:

```sh
python -m pip install 'rdflib==7.1.4' 'pyshacl==0.30.1'
python scripts/validate_candidate_rdf.py --revision "$(git rev-parse HEAD)"
python -m unittest discover -s tests -p test_candidate_rdf.py
```

Pass `--output /path/to/candidate.jsonld` to retain the validated projection.
The existing publication and candidate validators remain the release-side
checks. Run this additional check offline for RDF review. The generated
projection contains the approved input classes for this candidate view only:
baseline metadata and proposal records. It does not ingest contribution
payloads, case files, external queries, or private evidence. The command has no
publication or network write capability.

## Review record constraints

The SHACL review shape distinguishes observation, evidence, interpretation,
structural mechanism, consequence, intent attribution and legal conclusion.
These values identify the kind of record under review. Every record is
proposed. Counterexamples, competing explanations, disagreements, null findings
and adverse findings can be represented without promoting an existing claim.

PROV-O connects a review record to its source, attributed agent and, for a
semantic transformation, an activity with an input and accountable agent.
Lived-experience records require a consent state. Documented consent requires a
scope reference. Withdrawal, withheld consent and unknown consent carry no
scope grant. The optional restitution reference identifies a separately
reviewed record. A link alone establishes neither delivery of a remedy nor an
obligation. Source, consent, review and restitution references stay in the
authorised source system unless cleared for disclosure. Real records require
item-level review through the existing [contribution controls](CONTRIBUTING.md).
Shape conformance checks record structure only. It does not check the truth of
an observation, effective consent, attribution rights or legal effect.

## Formal semantics and usage conditions

The candidate graph uses SKOS for the proposed relation and OWL 2 terms in
constraints that reject equivalence assertions and imports. The validator runs
with inference disabled. Formal domain, range, inverse, transitivity and
disjointness axioms require independent semantic review with counterexamples
and an approved release. Existing Wikidata and UN alignments remain in their
source files with their contextual qualifications.

ODRL can describe a specific asset, action, assignee, constraint and duty in a
separately authorised policy. For a future, separately governed asset, assess
whether purpose, time, attribution, permitted transformations and consequences
of withdrawal can be expressed unambiguously and honoured by the consumer.
Unknown, conflicting or revoked permissions must remain in the authority record.
There is no ODRL policy in this profile. The existing public licence and
voluntary contribution terms remain authoritative for their own scope.

## Independent evaluation

Use the existing research and contribution routes to record a reviewed
definition comparison, disagreements and adjudication. Test whether independent
raters can distinguish the categories, report agreement and disagreement, and
preserve adverse and null results with source and permission controls. Check
consumer interoperability on an exact revision and record any permitted result
through the existing reciprocal contribution route. A syntax or SHACL pass
gives technical evidence. Academic validation requires independent research.
Adoption requires a consumer receipt. Sustainability requires an accountable
owner and observed maintenance over time.
