"""Caller identity verification and phone number risk assessment.

STRICT CALL PROTECTION RULES:
1. An unsaved number is NOT automatically a scam.
2. Unknown identity must be labelled 'unknown'.
3. Never invent a company or caller name.
4. Never invent community reports.
5. Never claim a number belongs to an organization without reliable evidence.
6. A caller claiming to be police/CBI/RBI/bank is NOT verified merely because they say so.
"""

from app.models.database import Database
from app.schemas.analysis import AnalysisResponse, PhoneAnalyzeRequest, ScoringRuleHit
from app.services.scoring import evaluate_text_heuristics, risk_level_from_score
from app.services.verified_directory import lookup_official_directory, normalize_phone_number


def analyze_phone_number(payload: PhoneAnalyzeRequest, db: Database) -> AnalysisResponse:
    """Evaluate incoming caller number against contacts, official directory, and stored reports."""
    norm = normalize_phone_number(payload.phone_number)
    official = lookup_official_directory(payload.phone_number)
    reports = db.find_reports_by_phone(norm)

    scoring_hits: list[ScoringRuleHit] = []
    evidence: list[str] = []
    red_flags: list[str] = []
    tactics: list[str] = []
    suspicious_phrases: list[str] = []
    actions: list[str] = []

    identity_status = "unknown"
    verified_name: str | None = None
    verified_org: str | None = None
    reputation_status = "No community scam reports on record"

    # 1. Contact check (only if user explicitly shared contact match metadata)
    if payload.is_saved_contact:
        evidence.append("Number is saved in the user's device contacts.")
        if payload.saved_contact_name:
            verified_name = payload.saved_contact_name.strip()
        identity_status = "verified"
    else:
        evidence.append("Number is not saved in contacts.")

    # 2. Verified public official directory check
    if official is not None:
        identity_status = "verified"
        verified_name = official.name
        verified_org = official.name
        evidence.append(
            f"Matches public official directory entry: {official.name} ({official.official_website})."
        )
        evidence.append(
            "Note: Caller ID spoofing is possible on telecom networks; still verify independently before sharing sensitive details."
        )
    else:
        evidence.append("Number does not match any verified official government/bank directory entry.")

    # 3. User-submitted community scam reports check (strictly from real SQLite DB)
    report_count = len(reports)
    if report_count > 0:
        reputation_status = f"{report_count} community scam report(s) recorded in Fraud Shield database"
        pts = min(55, 35 + (report_count - 1) * 10)
        scoring_hits.append(
            ScoringRuleHit(
                rule_id="COMMUNITY_SCAM_REPORTS",
                label=f"Number has {report_count} stored scam report(s)",
                points=pts,
                evidence_excerpt=reports[0]["description"][:100],
            )
        )
        red_flags.append(f"Reported {report_count} time(s) by users for suspicious activity.")
        evidence.append(
            f"Matched {report_count} community report(s) in local database (latest category: {reports[0]['category']})."
        )
        if identity_status == "unknown":
            identity_status = "unverified"
    else:
        evidence.append("No community scam reports found in local Fraud Shield database.")

    # 4. Evaluate caller's claimed organization or call notes
    claimed_org = (payload.claimed_organization or "").strip()
    if claimed_org:
        if official is not None and claimed_org.lower() in official.name.lower():
            evidence.append(f"Claimed organization '{claimed_org}' aligns with official directory entry.")
        else:
            identity_status = "unverified"
            scoring_hits.append(
                ScoringRuleHit(
                    rule_id="UNVERIFIED_AUTHORITY_CLAIM",
                    label=f"Caller claims to represent '{claimed_org}' without verified caller identity",
                    points=35,
                    evidence_excerpt=claimed_org,
                )
            )
            red_flags.append(
                f"Caller claims affiliation with '{claimed_org}', but the phone number is NOT verified for that organization."
            )
            tactics.append("Unverified Authority / Organization Impersonation")
            evidence.append(
                f"Claimed organization '{claimed_org}' could NOT be verified against official directories."
            )

    if payload.call_notes:
        text_assessment = evaluate_text_heuristics(payload.call_notes)
        for hit in text_assessment.scoring_breakdown:
            scoring_hits.append(hit)
        red_flags.extend(x for x in text_assessment.red_flags if x not in red_flags)
        tactics.extend(x for x in text_assessment.manipulation_tactics if x not in tactics)
        suspicious_phrases.extend(text_assessment.suspicious_phrases)
        evidence.extend(x for x in text_assessment.evidence if x not in evidence)

    score = min(100, sum(h.points for h in scoring_hits))
    risk_level = risk_level_from_score(score)

    # Determine category & simple explanation strictly following call protection rules
    if score >= 60:
        category = "impersonation_caller" if claimed_org else "reported_scam_number"
        summary = (
            f"High risk caller indicators detected for {payload.phone_number}. "
            "Caller identity is not verified for any official authority and exhibits strong scam signals."
        )
        actions = [
            "End the call immediately if the caller demands secrecy, money, or OTPs.",
            "Do NOT share Aadhaar, bank details, UPI PIN, OTP, or passwords.",
            "If they claim to be a bank, police, or courier, hang up and call the official number from the organization's verified website.",
            "Report cyber fraud immediately at 1930 or https://cybercrime.gov.in.",
        ]
    elif score >= 30:
        category = "unverified_caller"
        summary = (
            f"Caution advised for {payload.phone_number}. "
            "Caller identity could not be verified and some risk indicators were observed."
        )
        actions = [
            "Do not share OTPs, banking credentials, or personal documents.",
            "Verify the caller's claim independently using an official website or trusted contact.",
        ]
    elif payload.is_saved_contact or official is not None:
        category = "verified_or_saved_caller"
        summary = (
            f"{payload.phone_number} matches a {'saved contact' if payload.is_saved_contact else 'verified public official helpline'}. "
            "No scam reports were found in the local database."
        )
        actions = [
            "Even for known or helpline numbers, never share OTPs, PINs, or CVV codes.",
        ]
    else:
        # CRITICAL RULE: Unsaved number is NOT automatically a scam!
        category = "unknown_caller"
        summary = (
            f"{payload.phone_number} is an unsaved number with an unknown identity. "
            "Being unsaved does NOT mean it is a scam, and no scam reports were found."
        )
        actions = [
            "Treat unknown callers normally but remain cautious before sharing personal or financial details.",
            "Never share OTPs, PINs, or remote screen-sharing access on any incoming call.",
            "If the caller claims to be from a bank, police, or courier, verify independently.",
        ]

    uncertainty = (
        "Telecom caller ID alone cannot guarantee identity because global reputation databases "
        "are external and caller IDs can sometimes be spoofed. Absence of reports does not guarantee safety."
    )

    return AnalysisResponse(
        scan_type="phone",
        risk_level=risk_level,
        risk_score=score,
        category=category,
        summary=summary,
        suspicious_phrases=suspicious_phrases,
        red_flags=red_flags,
        manipulation_tactics=tactics,
        identity_status=identity_status,
        evidence=evidence,
        recommended_actions=actions,
        uncertainty=uncertainty,
        disclaimer="Evidence-based caller assessment, not a guarantee. Never share OTPs or PINs.",
        analysis_mode="heuristic_fallback",
        ai_available=False,
        scoring_breakdown=scoring_hits,
        metadata={
            "phone_number": payload.phone_number,
            "normalized_phone": norm,
            "contact_status": "Saved in contacts" if payload.is_saved_contact else "Not saved in contacts",
            "verified_caller_name": verified_name or "Unknown",
            "verified_organization": verified_org or "Not verified",
            "reputation": reputation_status,
            "community_report_count": report_count,
            "claimed_organization": claimed_org or None,
        },
    )
