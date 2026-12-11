"""Pure advisory assessment; no network, actuator or enforcement."""
def assess(record):
    if not isinstance(record, dict):
        return "review_incomplete_evidence"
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


def assess_realised_access(record):
    """Advisory only: never equate referral or approval with effective protection."""
    if not isinstance(record, dict):
        return "retain_unresolved_verify_access"
    keys = ("deliveryVerified", "timely", "accessible", "outcomeVerified")
    if any(k not in record or (record[k] is not None and type(record[k]) is not bool) for k in keys):
        return "retain_unresolved_verify_access"
    if any(record[k] is False for k in keys):
        return "retain_unresolved_assess_alternatives"
    if any(record[k] is None for k in keys[:3]):
        return "retain_unresolved_verify_access"
    if record["outcomeVerified"] is None:
        return "retain_unresolved_verify_outcome"
    return "record_verified_scoped_outcome"


def assess_procedural_access(record):
    """Pure advisory stage assessment; no diagnosis, eligibility or enforcement."""
    if not isinstance(record, dict):
        return "retain_unresolved_verify_stage"
    keys = ("informationAccessible", "understandingSupported", "completionFeasible", "supportEffective", "timely")
    required = record.get("requiredStages")
    stages = record.get("stages")
    unknown = "retain_unresolved_verify_stage"
    if not isinstance(required, list) or not required or not all(isinstance(x, str) and x for x in required) or len(set(required)) != len(required) or not isinstance(stages, list):
        return unknown
    if any(not isinstance(s, dict) or not isinstance(s.get("id"), str) for s in stages):
        return unknown
    indexed = {s["id"]: s for s in stages}
    if len(indexed) != len(stages):
        return unknown
    values = []
    for sid in required:
        stage = indexed.get(sid, {})
        for key in keys:
            value = stage.get(key)
            if value is not None and type(value) is not bool:
                return unknown
            values.append(value)
    if any(v is False for v in values):
        return "retain_unresolved_assess_support"
    if any(v is None for v in values):
        return unknown
    return "record_verified_scoped_procedural_access"


def assess_pathway_outcome(record):
    """A verified service outcome cannot silently close an inaccessible procedure."""
    if not isinstance(record, dict):
        return "retain_unresolved_verify_stage"
    stage_result = assess_procedural_access(record.get("procedure", {}))
    if stage_result != "record_verified_scoped_procedural_access":
        return stage_result
    return assess_realised_access(record.get("outcome", {}))


def assess_composed_access(record):
    """Compose existing advisory results without inferring predicate truth.

    Inputs must refer to the same scoped pathway and evidence revision.
    Scope matching and factual verification are supplied, not performed here.
    A protective concern remains visible even if access was achieved.
    """
    if not isinstance(record, dict) or record.get("scopeMatched") is not True:
        return {"status": "retain_unresolved_verify_scope", "pathway": None,
                "protection": None, "predicateAssertions": [], "externalActionAuthority": False}
    pathway = assess_pathway_outcome(record.get("access"))
    protection = assess(record.get("protection"))
    status = "retain_unresolved"
    if pathway == "record_verified_scoped_outcome":
        if protection == "recommend_controlled_restoration_review":
            status = "recommend_scoped_closure_review"
        else:
            status = "retain_protective_review"
    return {"status": status, "pathway": pathway, "protection": protection,
            "predicateAssertions": [], "externalActionAuthority": False}


def assess_institutional_exchange(record):
    """Advisory reasoning over supplied, scoped evidence flags, not raw text.
    Unknown is distinct from false; no predicate, intent or legal finding.
    """
    result = {"findings": [], "recommendations": [], "closure": "retain_unresolved",
              "predicateAssertions": [], "externalActionAuthority": False}
    keys = ("assignment", "backgroundProtected", "necessityVerified",
            "compensationVerified", "lessRestrictiveAlternative",
            "cumulativeBurdenVerified", "evaluationBarrierVerified",
            "answerComplete", "answerAccessible", "answerVerified",
            "contradictionUnresolved", "referralUnresolved", "reasonedLimitation",
            "accountableDelay", "continuingObligations", "releaseVerified",
            "remedyDelivered", "remedyIndependentlyVerified", "residualNeedResolved")
    if not isinstance(record, dict) or record.get("scopeMatched") is not True or any(
        k in record and record[k] is not None and type(record[k]) is not bool for k in keys
    ):
        result["findings"].append("verify_scope_and_evidence")
        return result
    def add(finding, recommendation):
        result["findings"].append(finding)
        result["recommendations"].append(recommendation)
    g = record.get
    if g("assignment") is True:
        if g("backgroundProtected") is not True:
            add("background_scope_unresolved", "clarify_background_rights")
        if g("necessityVerified") is not True or g("compensationVerified") is not True or g("lessRestrictiveAlternative") is True:
            add("rights_proportionality_review", "compare_purpose_limited_licence_and_fair_payment")
    if g("cumulativeBurdenVerified") is True:
        add("documented_cumulative_burden", "assess_full_cost_and_fund_compliance")
    if g("evaluationBarrierVerified") is True:
        add("documented_evaluation_barrier", "offer_accessible_proportionate_alternative")
    if g("answerComplete") is False:
        if g("reasonedLimitation") is True or g("accountableDelay") is True:
            add("reasoned_limitation_or_pending_answer", "verify_review_route_or_follow_up")
        else:
            add("substantive_nonresponse", "retain_question_and_request_direct_answer")
    if g("answerAccessible") is False:
        add("communication_barrier", "provide_accessible_explanation")
    if g("contradictionUnresolved") is True:
        add("unreconciled_contradiction", "reconcile_source_statements")
    if g("referralUnresolved") is True:
        add("unresolved_referral", "identify_accountable_owner")
    if g("continuingObligations") is True and g("releaseVerified") is not True:
        add("exit_scope_unresolved", "clarify_release_and_surviving_obligations")
    if g("remedyDelivered") is True and g("remedyIndependentlyVerified") is True:
        result["findings"].append("verified_scoped_remedy")
    if (not result["recommendations"] and all(g(k) is True for k in
        ("answerComplete", "answerAccessible", "answerVerified", "residualNeedResolved"))
        and g("contradictionUnresolved") is False and g("referralUnresolved") is False
        and g("evaluationBarrierVerified") is False and g("cumulativeBurdenVerified") is False
        and (g("assignment") is False or (g("assignment") is True and
             all(g(k) is True for k in ("backgroundProtected", "necessityVerified", "compensationVerified"))
             and g("lessRestrictiveAlternative") is False))
        and (g("continuingObligations") is False or g("releaseVerified") is True)
        and g("remedyDelivered") is True and g("remedyIndependentlyVerified") is True):
        result["closure"] = "recommend_scoped_closure_review"
    return result
