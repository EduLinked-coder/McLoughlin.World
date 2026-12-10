"""Pure advisory assessment; no network, actuator or enforcement."""
def assess(record):
    required = ("ongoing", "serious", "safeScopedRestriction", "applicableAuthority", "essentialServicesPreserved", "independentRemediation", "restorationAuthority")
    if any(type(record.get(k)) is not bool for k in required):
        return "review_incomplete_evidence"
    state = record.get("evidenceState")
    if state not in ("credible_signal", "substantiated_risk", "established_contribution"):
        return "review_incomplete_evidence"
    if state == "credible_signal":
        return "investigate"
    if not record["ongoing"]:
        if all(record[k] for k in ("independentRemediation", "restorationAuthority", "applicableAuthority", "essentialServicesPreserved")):
            return "recommend_controlled_restoration_review"
        return "retain_restriction_pending_review"
    if not all(record[k] for k in ("safeScopedRestriction", "applicableAuthority", "essentialServicesPreserved")):
        return "escalate_safe_containment"
    if state == "established_contribution" and record["serious"]:
        return "recommend_cease_implicated_operation"
    return "recommend_scoped_restriction"
