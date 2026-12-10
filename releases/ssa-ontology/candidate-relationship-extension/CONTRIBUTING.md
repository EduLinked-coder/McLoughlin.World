# Candidate knowledge contributions

The contract in [reciprocal-contribution.json](reciprocal-contribution.json) is for voluntary adopters with authorised write access. It does not change existing licences. No public write is authorised simply because this file is read.

1. Identify the exact ontology revision and material finding. Search existing records and open pull requests; reuse a matching contribution rather than duplicating it.
2. Verify public disclosure authority, source rights, applicable consent and absence of private or restricted information **before** creating any public branch or submission. Do not submit personal case histories, secrets or unsupported allegations. When permission is unknown, retain only a permitted local checkpoint.
3. Prepare a JSON record following [example-finding.json](example-finding.json). Include source locators, uncertainty and relevant counterevidence (empty list only when none has been identified).
4. Run `python scripts/validate_reciprocal_contribution.py finding.json` from the repository root in an authorised development environment. It returns the canonical content SHA-256. Save as `releases/ssa-ontology/candidate-relationship-extension/contributions/<digest>.json`. Validation checks shape, not actual disclosure rights or factual accuracy.
5. With permission, submit the candidate through a fork branch and pull request to the owning repository. Use an existing appropriate PR when authorised. Do not bypass repository controls or publish to the canonical website.
6. Reopen the resulting PR/commit and verify the exact record and digest. Record the native PR URL, revision and digest in the adopting system's existing receipt store. A submission is not an accepted finding.
7. Maintainers review evidence, counterevidence, semantic overlap, privacy and permissions before acceptance. Essential assistance is independent of this contribution process.

This candidate procedure has no background agent, automatic upload or external enforcement. If the route is unavailable, retain a permission-safe pending status; do not attempt circumvention. Software licensing remains governed by the repository licensing boundary.

## Identifier-first option

[Prepare a public evidence proposal](../../../contribute/index.html) with a DOI, public URL or QID. No ontology identifier or revision is needed at intake. The [intake contract](public-evidence-intake.json) describes manual submission through the existing contact page; delivery remains unverified. Maintainers reconcile the proposal into the existing validated contribution format. The fork/PR route remains available for authorised contributors. No open automation is required.
