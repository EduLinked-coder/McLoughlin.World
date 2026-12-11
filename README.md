# McLoughlin.World

[![Validate publication state](https://github.com/EduLinked-coder/McLoughlin.World/actions/workflows/validate-publication-state.yml/badge.svg)](https://github.com/EduLinked-coder/McLoughlin.World/actions/workflows/validate-publication-state.yml)
[![Check live publication](https://github.com/EduLinked-coder/McLoughlin.World/actions/workflows/check-live-publication.yml/badge.svg)](https://github.com/EduLinked-coder/McLoughlin.World/actions/workflows/check-live-publication.yml)

McLoughlin.World is an **open-source public knowledge infrastructure** and publishing workspace for controlled vocabularies, semantic artefacts, datasets, concepts, research, workflows, and documentation created by **Sarah Ailish McLoughlin** and associated with McLoughlin.world and the broader **EduLinked-Systems** ecosystem.

The repository is intended to make important human-readable knowledge and machine-operable public-interest infrastructure openly inspectable, reusable, interoperable, and improvable while preserving clear provenance, attribution, versioning, governance boundaries, and human accountability.

**Live website:** https://www.mcloughlin.world/

**Citation:** [CITATION.cff](CITATION.cff)  
**Licensing boundary:** [docs/LICENSING.md](docs/LICENSING.md)  
**Machine-readable authority map:** [docs/ECOSYSTEM-AUTHORITY.json](docs/ECOSYSTEM-AUTHORITY.json)  
**Verification state:** [docs/website/verification-status.json](docs/website/verification-status.json)

## Current public website state

The live McLoughlin.world homepage currently reports:

- **93 published concepts**;
- **17 glossaries and concept schemes**;
- **6 open data formats**;
- **CC BY 4.0** knowledge licensing.

These figures are time-sensitive publication metadata and may change as the public knowledge base grows.

The live site is organised around the following public infrastructure layers:

- **Publications**;
- **Glossaries**;
- **Concepts**;
- **Datasets**;
- **Releases**;
- **About**;
- **Contact**.

Repository documentation for the current public architecture is maintained under:

- [docs/website/OVERVIEW.md](docs/website/OVERVIEW.md)
- [docs/website/GLOSSARIES.md](docs/website/GLOSSARIES.md)
- [docs/website/DATASETS.md](docs/website/DATASETS.md)
- [docs/website/PUBLICATION-MODEL.md](docs/website/PUBLICATION-MODEL.md)
- [docs/website/SSA-ONTOLOGY.md](docs/website/SSA-ONTOLOGY.md)
- [docs/website/RELEASES.md](docs/website/RELEASES.md)
- [docs/website/ONLINE-VERIFICATION-2026-08-17.md](docs/website/ONLINE-VERIFICATION-2026-08-17.md)
- [docs/ECOSYSTEM-AUTHORITY.md](docs/ECOSYSTEM-AUTHORITY.md)

## Publication rule

McLoughlin.world follows a dual-publication model:

> **Everything important should exist as a permanent, citable webpage. Every webpage should also have a machine-readable representation.**

Human-readable pages are paired, where appropriate, with standards-based semantic and structured representations such as JSON-LD, RDF, Turtle, JSON, CSV and validation artefacts.

Definitions, identifiers, provenance and changes should be published through explicit releases rather than silently overwritten.

## SSA Ontology and SSA Lexicon

The live site currently features **SSA Ontology v0.1.0**, a versioned semantic dataset for inclusion that publishes lived-experience-derived concepts as permanent webpages and interoperable semantic data.

**Canonical ontology:** https://www.mcloughlin.world/glossaries/ssa-lexicon/

Repository resources:

- [SSA Ontology releases](releases/ssa-ontology/README.md)
- [SSA Ontology v0.1.0 release record](releases/ssa-ontology/v0.1.0/README.md)
- [93-concept v0.1.0 registry](concepts/ssa-ontology-v0.1.0/README.md)
- [Glossary and concept-scheme index](glossaries/README.md)

### Release-number boundary

The root [`release-manifest.json`](release-manifest.json) and [`CHANGELOG.md`](CHANGELOG.md) describe the historical `v0.2.0` site-export package. They do not supersede the canonical SSA Ontology `v0.1.0` release record under [`releases/ssa-ontology/v0.1.0/`](releases/ssa-ontology/v0.1.0/).

The root [`ssa-lexicon.jsonld`](ssa-lexicon.jsonld) and [`ssa-concepts.csv`](ssa-concepts.csv) are working semantic representations derived from that site export. Their embedded `0.2.0` values record the source export version; they are not canonical `v0.1.0` release files and must not be silently relabelled as such. The root manifest records this classification explicitly.

The root manifest preserves packaging-time byte counts and hashes; because root working files have since changed, those values must not be treated as integrity claims for the current working tree.

The legacy repository route `/ssa/` is retained for compatibility only and must not be treated as the canonical ontology root.

McLoughlin.world publishes human-readable and machine-readable controlled vocabularies through the **SSA Lexicon**. These glossaries are designed so people, AI systems, software, researchers, safeguarding systems, and data pipelines can refer to the same concepts using stable identifiers, explicit provenance, versioned definitions, and clear decision boundaries.

The public homepage currently features SSA Lexicon glossaries covering:

- Accessibility Abuse;
- Coercive Collaboration;
- Digital Sovereignty;
- Institutional Mimicry;
- Structural Disappearance.

The broader public Glossaries layer also exposes the SSA Lexicon / Ontology, Taxonomy for Recognising Extraction, Glossary of Autistic Communication, Splaining Glossary and Lived Experience Glossary.

See [docs/website/GLOSSARIES.md](docs/website/GLOSSARIES.md) for the current public glossary architecture and canonical links.

## Safeguarding vocabularies

The architecture separates observable information from consequential conclusions. Machine-readable safeguarding vocabularies should support recognition, evidence handling, counterevidence, pattern analysis, uncertainty, provenance, and referral while preserving human review for consequential decisions.

### Glossary of Human Trafficking

Canonical public URL:

https://www.mcloughlin.world/glossaries/ssa-lexicon/glossary-of-human-trafficking/

Repository overview:

[glossaries/glossary-of-human-trafficking/OVERVIEW.md](glossaries/glossary-of-human-trafficking/OVERVIEW.md)

The glossary defines machine-readable concepts for observable trafficking and exploitation indicators, observations, evidence, counterevidence, patterns, risk assessment, safeguarding actions, source authorities, jurisdiction rules, and machine-policy boundaries.

Its canonical reasoning model is:

`Observation -> Evidence -> Indicator -> Pattern -> Risk Assessment -> Safeguarding Action -> Authorised Human Decision`

Automated systems may recognise and correlate indicators, but the vocabulary does not authorise automated victim determination, trafficker determination, punitive action, or unnecessary identity disclosure.

### Glossary of Coercive Control

Canonical public URL:

https://www.mcloughlin.world/glossaries/ssa-lexicon/glossary-of-coercive-control/

Repository overview:

[glossaries/glossary-of-coercive-control/OVERVIEW.md](glossaries/glossary-of-coercive-control/OVERVIEW.md)

**Version:** `1.0.0`  
**Primary namespace:** `CCI-*`  
**Pattern namespace:** `CCP-*`

The glossary provides a controlled human-readable and machine-readable vocabulary for recognising, describing, and reasoning about observable behaviours, effects, and patterns associated with coercive control.

Its canonical reasoning model is:

`Observation -> Evidence -> Indicator -> Pattern -> Risk Assessment -> Safeguarding Action -> Authorised Human Decision`

The model is intentionally pattern-sensitive. Individual behaviours are not independently conclusive. Systems using the vocabulary should consider context, repetition, fear, autonomy, dependency, consequences for resistance, escalation, counterevidence, alternative explanations, and jurisdiction-specific legal requirements.

The coercive-control package is designed to support multiple representations, including:

- human-readable HTML;
- JSON;
- JSON-LD;
- CSV;
- Turtle / RDF;
- RDF/XML;
- JSON Schema validation;
- machine-readable examples;
- source and provenance registries;
- distribution and integrity manifests.

Legal status is represented separately from semantic recognition. A match against a `CCI-*` indicator does not establish that any Australian criminal, civil, family-law, or other jurisdiction-specific legal test has been satisfied.

## Machine-governance principle

> **People describe experiences. Machines identify candidate concepts. Evidence establishes context. Patterns support assessment. Jurisdiction rules determine legal relevance. Authorised humans make consequential decisions.**

## Repository governance

This repository is open source and supports public inspection, collaboration, interoperability, and reuse subject to the repository's applicable licence terms.

The **live website is the source of truth for what is currently published publicly**. This repository is the open-source development, documentation, semantic interoperability and release-support surface. Where the two drift, the repository should be reconciled against verified public state without inventing unpublished content.

The [ecosystem authority map](docs/ECOSYSTEM-AUTHORITY.md) defines how conflicts between the live site, releases, this repository, exports, research repositories and legacy/archive repositories are resolved. The current ecosystem review found no evidence-backed need for a separate SSA Ontology repository; this repository can absorb the public release, registry and interoperability gaps without creating another source of truth.

Repository automation currently performs two complementary checks:

- **publication-state validation** verifies repository-side canonical URLs, release identity, concept/scheme counts, provenance, citation and licensing boundaries;
- **live-publication checking** performs read-only checks against the public McLoughlin.world surfaces and fails when expected publication markers drift.

Open publication does not remove the safeguards attached to the vocabularies themselves. Publication of a controlled vocabulary does not convert a machine-generated assessment into a legal, clinical, safeguarding, or enforcement determination.

Machine-readable artefacts should preserve, where applicable:

- stable canonical identifiers;
- semantic versioning;
- source authority and provenance;
- evidence and counterevidence;
- confidence and uncertainty;
- jurisdiction and commencement status;
- explicit prohibited automated actions;
- human review requirements for consequential action.

## Repository-wide semantic recovery and interoperability

`BULK_RECOVER_WIKIDATA` and `INSPECT_WIKIDATA` resolve to concept-first recursive discovery across every glossary, concept scheme, ontology, dataset, research publication and candidate extension in this repository. Reuse the [existing machine-readable crosswalk](releases/ssa-ontology/candidate-relationship-extension/wikidata-crosswalk.json) and authority-to-concept discovery index rather than create parallel registries.

Before proposing new concepts or relationships, inventory existing canonical identifiers and definitions; resolve external QIDs and PIDs; traverse incoming and outgoing statements, inverse links, subclass and instance hierarchies, aliases, multilingual labels and external vocabulary identifiers. Use bounded recursive traversal with visited identifiers and explicit residual queues. Try alternative read-only routes (entity JSON/RDF, SPARQL, search, sitelinks and revision history) when a route fails. Preserve statement GUIDs, qualifiers, ranks, reference URLs, source locators, revisions and original authorship where available; record missing evidence explicitly. A missing result is not evidence of nonexistence.

Reconcile recovered concepts against local definitions and distinguish exact, close, broad, narrow and related mappings only where justified. Preserve original definitions and historical releases. Do not infer equivalence, causation or liability from labels, affiliations or graph proximity. Separate observed external statements from independently supported claims. Require authoritative record-level reference URLs for public claims; unresolved contributor identity does not block independently verified mappings. Exclude private identifying evidence and preserve case-specific disclosure restrictions.

Discover, recover, reconcile, reuse and bind before extending verified gaps. Consolidate candidate changes through existing review and release controls. External Wikidata mutations and public release require separate authority. This policy applies repository-wide; it does not assert that a complete inventory or graph traversal has already been executed.

## Open-source status and attribution

McLoughlin.World is published as an **open-source project**.

Original authorship and provenance remain attributed to **Sarah Ailish McLoughlin**. Open-source availability is intended to enable transparent inspection, responsible reuse, contribution, adaptation, and interoperability while maintaining source attribution and the governance and safeguarding boundaries documented in this repository.

The live website currently identifies **CC BY 4.0** as its knowledge licence. Repository-level software, code, third-party materials and other artefacts may require separate explicit licence terms; those terms should not be inferred solely from the website knowledge-licence statement. See [docs/LICENSING.md](docs/LICENSING.md).

Two boundaries remain intentionally unresolved until verified or explicitly decided:

- hosted SSA v0.1.0 release files must not be claimed byte-identical to repository representations until SHA-256 comparison succeeds (issue #3);
- the repository/software/tooling licence must not be inferred from the CC BY 4.0 knowledge licence (issue #4).

© 2025-2026 Sarah Ailish McLoughlin.
## Candidate reciprocal knowledge contributions

For voluntary, authorised contributors: [contribution instructions](releases/ssa-ontology/candidate-relationship-extension/CONTRIBUTING.md) and [machine-readable contract](releases/ssa-ontology/candidate-relationship-extension/reciprocal-contribution.json). Submit permitted material evidence, corrections and counterevidence through a fork pull request. Do not disclose private material or make human assistance conditional on contribution. These proposed participation rules do not change existing licences or impose duties on non-adopting systems.

## Distributed public knowledge discovery (candidate)

[Source-side DOKS v0.3 discovery binding](releases/ssa-ontology/candidate-relationship-extension/doks-discovery-binding.jsonld) preserves the existing DOKS website and ontology identities and points to existing authority, verification, identity-resolution and contribution resources. This is a discovery lead, not independent unauthenticated admission, live-site publication or a licence grant. The restricted DOKS working package is not published here.

## Contribute a public source

[Prepare a DOI, URL or QID contribution](contribute/index.html) using the [identifier-first intake contract](releases/ssa-ontology/candidate-relationship-extension/public-evidence-intake.json). This candidate page prepares text locally for manual submission through the existing contact page. No automatic submission, crawling or execution access is enabled. The website publication and contact delivery must be verified separately.

## Authority-to-concept discovery

[Candidate DOKS concept discovery index](releases/ssa-ontology/candidate-relationship-extension/doks-concept-discovery.json) supports traversal from UN authority references and identified Wikidata items to the 93 registered SSA concept URLs. Contextual mappings are not equivalence or endorsement. Live concept URLs remain individually unverified; the index does not modify Wikidata or the canonical release.
