"""Central AI Analysis Engine powered by Google Gemini with honest heuristic fallback.

CRITICAL RULES:
- Never fabricate evidence, phone reports, caller identities, or company affiliations.
- Never pretend a heuristic fallback is a Gemini AI response.
- Separate observed evidence from AI inference.
- Explain uncertainty clearly in plain, accessible English.
"""

import json
import logging
from typing import Any, Optional

from google import genai
from google.genai import types

from app.config import Settings
from app.schemas.analysis import AnalysisResponse, ScoringRuleHit
from app.services.scoring import evaluate_text_heuristics, risk_level_from_score
from app.services.url_analyzer import inspect_url

logger = logging.getLogger(__name__)

SYSTEM_INSTRUCTION = """You are FRAUD SHIELD AI, a protective cybersecurity assistant helping ordinary people in India (students, elderly users, first-time smartphone users) recognize scams early.

STRICT TRUTHFULNESS & SAFETY RULES:
1. Never fabricate evidence, caller identities, phone reports, or company affiliations.
2. Only cite phrases that actually appear in the provided input.
3. Separate observed evidence (exact words, URLs, metadata) from your AI assessment.
4. Clearly state what could NOT be verified in the "uncertainty" field.
5. Never guarantee that something is 100% safe.
6. Never claim an audio clip or voice is definitely AI-generated/deepfake without acoustic forensics; distinguish content suspicion from audio authenticity.
7. Never claim a website is safe merely because it uses HTTPS.
8. Use simple, calm, everyday English without confusing jargon.
9. Respond ONLY with a valid JSON object matching the exact schema requested."""

JSON_SCHEMA_PROMPT = """Return a JSON object with these exact keys:
{
  "risk_level": "LOW" | "MEDIUM" | "HIGH",
  "risk_score": <integer 0-100>,
  "category": "<digital_arrest | banking_kyc | courier_parcel | job_investment | phishing_url | phishing_email | voice_impersonation | general_scam | safe_or_low_risk>",
  "summary": "<1-3 simple sentences explaining why this looks risky or safe>",
  "suspicious_phrases": ["<exact short quote from input>"],
  "red_flags": ["<plain English red flag>"],
  "manipulation_tactics": ["<e.g., Fear, Artificial Urgency, Authority Impersonation, Secrecy, Financial Pressure>"],
  "identity_status": "verified" | "unverified" | "unknown",
  "evidence": ["<observed facts only>"],
  "recommended_actions": ["<clear practical safety steps>"],
  "uncertainty": "<what could not be verified>",
  "disclaimer": "AI assessment based on provided content, not a guarantee. Verify independently via official channels."
}"""


def _default_actions(category: str, risk_level: str) -> list[str]:
    if risk_level == "LOW":
        return [
            "No major scam indicators were detected in the provided text, but stay cautious.",
            "Never share OTPs, PINs, CVVs, or passwords with anyone.",
            "If unexpected links or payment requests appear, verify via the official website.",
        ]

    base = [
        "Do NOT share OTPs, banking PINs, CVV, Aadhaar/PAN details, or passwords.",
        "Do NOT click unfamiliar links or install screen-sharing apps (AnyDesk, TeamViewer).",
        "Do NOT transfer money for 'verification', 'clearance', or 'refunds'.",
    ]
    if category == "digital_arrest":
        base.insert(
            0,
            "Legitimate police, CBI, ED, or courts NEVER conduct 'digital arrests' over video calls or demand money to prove innocence.",
        )
        base.append("Speak immediately to a trusted family member and report at 1930 or cybercrime.gov.in.")
    elif category == "banking_kyc":
        base.append("Contact your bank only through its official app, website, or the number on the back of your debit card.")
    elif category == "courier_parcel":
        base.append("Check parcel tracking directly on the official courier website instead of clicking message links.")
    elif category == "job_investment":
        base.append("Legitimate employers do not charge registration fees, and no genuine investment guarantees fixed high returns.")
    elif category == "voice_impersonation":
        base.append("Hang up and call your relative or friend back on their regular known phone number to confirm.")
    return base


def _build_heuristic_summary(category: str, risk_level: str, red_flags: list[str]) -> str:
    if risk_level == "LOW":
        return (
            "No strong scam keywords or high-risk links were matched by rule-based checks. "
            "Still verify unfamiliar senders independently before sharing personal information."
        )
    cat_labels = {
        "digital_arrest": "a Digital Arrest or Fake Law Enforcement scam",
        "banking_kyc": "a Fake Bank KYC or Credential Phishing scam",
        "courier_parcel": "a Fake Courier or Customs Fee scam",
        "job_investment": "a Fraudulent Job Offer or Investment scheme",
        "phishing_url": "a Phishing or Lookalike Website attempt",
        "phishing_email": "a Phishing Email attempt",
        "voice_impersonation": "an Emergency / Voice Impersonation scam",
        "general_scam": "a suspicious scam or social engineering attempt",
    }
    label = cat_labels.get(category, "a suspicious scam attempt")
    prefix = "High risk detected:" if risk_level == "HIGH" else "Moderate risk detected:"
    detail = f" Primary warning: {red_flags[0]}." if red_flags else ""
    return f"{prefix} This content resembles {label}.{detail}"


class CentralAnalysisEngine:
    """Orchestrates deterministic scoring + Google Gemini structured analysis."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def _get_client(self) -> Optional[genai.Client]:
        if not self.settings.gemini_configured:
            return None
        return genai.Client(api_key=self.settings.gemini_api_key.strip())

    def _parse_gemini_json(self, raw_text: str) -> dict[str, Any]:
        cleaned = raw_text.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.startswith("json"):
                cleaned = cleaned[4:].strip()
        return json.loads(cleaned)

    def _merge_gemini_with_evidence(
        self,
        gemini_data: dict[str, Any],
        scan_type: str,
        baseline_hits: list[ScoringRuleHit],
        baseline_score: int,
        baseline_evidence: list[str],
        extra_metadata: dict[str, Any],
    ) -> AnalysisResponse:
        raw_score = gemini_data.get("risk_score", baseline_score)
        try:
            ai_score = max(0, min(100, int(raw_score)))
        except (TypeError, ValueError):
            ai_score = baseline_score

        # Ground final score using both deterministic rule hits and AI assessment
        final_score = max(ai_score, baseline_score) if baseline_hits else ai_score
        risk_level = risk_level_from_score(final_score)
        category = str(gemini_data.get("category") or "general_scam")

        merged_evidence = list(baseline_evidence)
        for item in gemini_data.get("evidence") or []:
            s = str(item).strip()
            if s and s not in merged_evidence:
                merged_evidence.append(s)

        identity_status = str(gemini_data.get("identity_status") or "unknown").lower()
        if identity_status not in {"verified", "unverified", "unknown"}:
            identity_status = "unknown"

        return AnalysisResponse(
            scan_type=scan_type,
            risk_level=risk_level,
            risk_score=final_score,
            category=category,
            summary=str(gemini_data.get("summary") or "AI assessment completed."),
            suspicious_phrases=[str(x) for x in (gemini_data.get("suspicious_phrases") or [])],
            red_flags=[str(x) for x in (gemini_data.get("red_flags") or [])],
            manipulation_tactics=[str(x) for x in (gemini_data.get("manipulation_tactics") or [])],
            identity_status=identity_status,  # type: ignore[arg-type]
            evidence=merged_evidence,
            recommended_actions=[
                str(x) for x in (gemini_data.get("recommended_actions") or _default_actions(category, risk_level))
            ],
            uncertainty=str(
                gemini_data.get("uncertainty")
                or "Sender identity and off-platform context cannot be independently verified from message content alone."
            ),
            disclaimer=str(
                gemini_data.get("disclaimer")
                or "AI assessment powered by Gemini, not a guarantee. Verify independently via official channels."
            ),
            analysis_mode="gemini_ai",
            ai_available=True,
            scoring_breakdown=baseline_hits,
            metadata=extra_metadata,
        )

    def analyze_message(
        self,
        text: str,
        source: str = "other",
        sender_number: Optional[str] = None,
        claimed_organization: Optional[str] = None,
    ) -> AnalysisResponse:
        """Analyze SMS, WhatsApp, or call transcript text."""
        heuristics = evaluate_text_heuristics(text)
        extra_meta: dict[str, Any] = {
            "source": source,
            "sender_number": sender_number,
            "claimed_organization": claimed_organization,
            "extracted_urls": [u.raw_url for u in heuristics.url_findings],
        }

        identity_status: str = "unverified" if claimed_organization else "unknown"
        if claimed_organization:
            heuristics.evidence.append(
                f"Message claims affiliation with '{claimed_organization}', which is unverified."
            )

        client = self._get_client()
        if client is not None:
            try:
                prompt = (
                    f"Analyze this {source} message for scam indicators.\n"
                    f"Sender number provided: {sender_number or 'Not provided'}\n"
                    f"Claimed organization: {claimed_organization or 'None stated'}\n"
                    f"Pre-extracted URL observations: {[u.indicators for u in heuristics.url_findings]}\n\n"
                    f"MESSAGE TEXT:\n\"\"\"\n{text}\n\"\"\"\n\n"
                    f"{JSON_SCHEMA_PROMPT}"
                )
                resp = client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        response_mime_type="application/json",
                        temperature=0.1,
                    ),
                )
                if resp.text:
                    parsed = self._parse_gemini_json(resp.text)
                    return self._merge_gemini_with_evidence(
                        parsed,
                        scan_type="message",
                        baseline_hits=heuristics.scoring_breakdown,
                        baseline_score=heuristics.risk_score,
                        baseline_evidence=heuristics.evidence,
                        extra_metadata=extra_meta,
                    )
            except Exception as exc:
                logger.warning("Gemini message analysis failed, falling back honestly: %s", exc)
                extra_meta["gemini_error"] = str(exc)

        return AnalysisResponse(
            scan_type="message",
            risk_level=heuristics.risk_level,
            risk_score=heuristics.risk_score,
            category=heuristics.category,
            summary=_build_heuristic_summary(
                heuristics.category, heuristics.risk_level, heuristics.red_flags
            ),
            suspicious_phrases=heuristics.suspicious_phrases,
            red_flags=heuristics.red_flags,
            manipulation_tactics=heuristics.manipulation_tactics,
            identity_status=identity_status,  # type: ignore[arg-type]
            evidence=heuristics.evidence or ["No scam rule patterns matched in submitted text."],
            recommended_actions=_default_actions(heuristics.category, heuristics.risk_level),
            uncertainty=(
                "Gemini AI analysis is unavailable (GEMINI_API_KEY not configured or unreachable). "
                "Result is based strictly on deterministic pattern and URL rules; subtle novel scams may not be caught."
            ),
            disclaimer="Deterministic rule-based fallback assessment (not Gemini AI), not a guarantee.",
            analysis_mode="heuristic_fallback",
            ai_available=False,
            scoring_breakdown=heuristics.scoring_breakdown,
            metadata=extra_meta,
        )

    def analyze_url(self, url: str, context: Optional[str] = None) -> AnalysisResponse:
        """Analyze URL safely using static inspection + optional Gemini assessment."""
        uf = inspect_url(url)
        hits: list[ScoringRuleHit] = []
        if uf.points > 0:
            hits.append(
                ScoringRuleHit(
                    rule_id="STATIC_URL_INSPECTION",
                    label="Static Domain & Phishing Indicator Score",
                    points=min(100, uf.points),
                    evidence_excerpt=uf.domain or uf.raw_url,
                )
            )
        if context:
            ctx_eval = evaluate_text_heuristics(context)
            hits.extend(ctx_eval.scoring_breakdown)

        score = min(100, sum(h.points for h in hits))
        risk_level = risk_level_from_score(score)
        category = "phishing_url" if score >= 30 else "safe_or_low_risk"

        red_flags = [ind for ind in uf.indicators if "HTTPS, which only encrypts" not in ind]
        if uf.impersonated_brand:
            red_flags.insert(0, f"Possible brand impersonation of {uf.impersonated_brand}")

        extra_meta = {
            "domain": uf.domain,
            "scheme": uf.scheme,
            "uses_https": uf.uses_https,
            "is_ip_address": uf.is_ip_address,
            "is_shortener": uf.is_shortener,
            "has_punycode": uf.has_punycode,
            "impersonated_brand": uf.impersonated_brand,
            "is_official_match": uf.is_official_match,
            "safety_note": "URL was analyzed statically and was NOT visited or fetched.",
        }

        client = self._get_client()
        if client is not None:
            try:
                prompt = (
                    f"Analyze this URL statically (do NOT assume it was visited) for phishing/scam risk.\n"
                    f"URL: {uf.raw_url}\nDomain: {uf.domain}\nHTTPS: {uf.uses_https}\n"
                    f"Official brand match: {uf.is_official_match}\n"
                    f"Suspected impersonated brand: {uf.impersonated_brand or 'None'}\n"
                    f"Static indicators: {uf.indicators}\n"
                    f"User context: {context or 'None'}\n\n"
                    f"{JSON_SCHEMA_PROMPT}"
                )
                resp = client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        response_mime_type="application/json",
                        temperature=0.1,
                    ),
                )
                if resp.text:
                    parsed = self._parse_gemini_json(resp.text)
                    return self._merge_gemini_with_evidence(
                        parsed,
                        scan_type="url",
                        baseline_hits=hits,
                        baseline_score=score,
                        baseline_evidence=uf.indicators,
                        extra_metadata=extra_meta,
                    )
            except Exception as exc:
                logger.warning("Gemini URL analysis failed, falling back honestly: %s", exc)
                extra_meta["gemini_error"] = str(exc)

        if uf.is_official_match:
            summary = f"The domain '{uf.domain}' matches an official organization domain in our reference list."
            identity_status = "verified"
        elif score >= 60:
            summary = f"High-risk phishing indicators detected in '{uf.domain or url}'. Do not open or enter any details."
            identity_status = "unverified"
        elif score >= 30:
            summary = f"Suspicious characteristics found in '{uf.domain or url}'. Verify the destination before opening."
            identity_status = "unverified"
        else:
            summary = (
                f"No obvious static phishing indicators matched '{uf.domain or url}', "
                "though safety cannot be guaranteed without verifying the sender."
            )
            identity_status = "unknown"

        actions = (
            [
                "Do NOT open the link or enter OTPs, passwords, or bank details.",
                f"If expecting an official service ({uf.impersonated_brand or 'bank/courier'}), type its official website manually.",
            ]
            if risk_level != "LOW"
            else [
                "Even if a link looks clean or uses HTTPS, verify who sent it before entering credentials.",
            ]
        )

        return AnalysisResponse(
            scan_type="url",
            risk_level=risk_level,
            risk_score=score,
            category=category,
            summary=summary,
            suspicious_phrases=[uf.domain] if score >= 30 and uf.domain else [],
            red_flags=red_flags,
            manipulation_tactics=["Brand Lookalike / Link Deception"] if uf.impersonated_brand else [],
            identity_status=identity_status,  # type: ignore[arg-type]
            evidence=uf.indicators,
            recommended_actions=actions,
            uncertainty=(
                "Live webpage contents were NOT fetched for your safety. "
                "Domain registration age and external reputation feeds were not queried."
            ),
            disclaimer="Static URL assessment (not a live sandbox crawl), not a guarantee.",
            analysis_mode="heuristic_fallback",
            ai_available=False,
            scoring_breakdown=hits,
            metadata=extra_meta,
        )

    def analyze_email(
        self,
        subject: str,
        sender_email: str,
        body: str,
        has_attachments: bool = False,
        attachment_names: list[str] | None = None,
    ) -> AnalysisResponse:
        """Analyze pasted email content for phishing and impersonation."""
        combined_text = f"Subject: {subject}\nFrom: {sender_email}\n\n{body}"
        risky_exts = (".exe", ".zip", ".html", ".htm", ".js", ".scr", ".apk", ".xlsm", ".docm")
        names = attachment_names or []
        flagged_att = has_attachments or any(n.lower().endswith(risky_exts) for n in names)

        heuristics = evaluate_text_heuristics(
            combined_text, has_suspicious_attachment=flagged_att
        )
        # Check free webmail claiming official bank/gov
        sender_lower = (sender_email or "").lower()
        free_domains = ("@gmail.com", "@yahoo.com", "@outlook.com", "@hotmail.com", "@proton.me")
        if any(d in sender_lower for d in free_domains) and any(
            kw in combined_text.lower()
            for kw in ("bank", "sbi", "hdfc", "icici", "rbi", "cbi", "police", "income tax", "kyc")
        ):
            heuristics.scoring_breakdown.append(
                ScoringRuleHit(
                    rule_id="FREE_EMAIL_OFFICIAL_CLAIM",
                    label="Official/Bank Claim Sent from Free Personal Webmail Domain",
                    points=30,
                    evidence_excerpt=sender_email,
                )
            )
            heuristics.red_flags.append(
                f"Sender uses a free email provider ({sender_email}) while mentioning official/banking matters."
            )
            heuristics.evidence.append(f"Free webmail sender address: {sender_email}")

        score = min(100, sum(h.points for h in heuristics.scoring_breakdown))
        risk_level = risk_level_from_score(score)
        category = "phishing_email" if score >= 30 and heuristics.category == "general_scam" else heuristics.category

        extra_meta = {
            "subject": subject,
            "sender_email": sender_email,
            "has_attachments": has_attachments,
            "attachment_names": names,
            "note": "Manual email scan only. Gmail/inbox is NOT automatically monitored.",
        }

        client = self._get_client()
        if client is not None:
            try:
                prompt = (
                    f"Analyze this email for phishing, fake invoices, fake job offers, or impersonation.\n"
                    f"Subject: {subject or 'None'}\nSender: {sender_email or 'Not provided'}\n"
                    f"Attachments: {names if names else ('Yes' if has_attachments else 'None')}\n\n"
                    f"EMAIL BODY:\n\"\"\"\n{body}\n\"\"\"\n\n"
                    f"{JSON_SCHEMA_PROMPT}"
                )
                resp = client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        response_mime_type="application/json",
                        temperature=0.1,
                    ),
                )
                if resp.text:
                    parsed = self._parse_gemini_json(resp.text)
                    return self._merge_gemini_with_evidence(
                        parsed,
                        scan_type="email",
                        baseline_hits=heuristics.scoring_breakdown,
                        baseline_score=score,
                        baseline_evidence=heuristics.evidence,
                        extra_metadata=extra_meta,
                    )
            except Exception as exc:
                logger.warning("Gemini email analysis failed, falling back honestly: %s", exc)
                extra_meta["gemini_error"] = str(exc)

        return AnalysisResponse(
            scan_type="email",
            risk_level=risk_level,
            risk_score=score,
            category=category,
            summary=_build_heuristic_summary(category, risk_level, heuristics.red_flags),
            suspicious_phrases=heuristics.suspicious_phrases,
            red_flags=heuristics.red_flags,
            manipulation_tactics=heuristics.manipulation_tactics,
            identity_status="unverified" if sender_email else "unknown",
            evidence=heuristics.evidence or ["No known phishing keywords matched in email text."],
            recommended_actions=_default_actions(category, risk_level),
            uncertainty=(
                "Email DKIM/SPF headers were not inspected and Gemini AI is unavailable. "
                "Manual verification via the sender's official portal is recommended."
            ),
            disclaimer="Deterministic rule-based email assessment (not Gemini AI), not a guarantee.",
            analysis_mode="heuristic_fallback",
            ai_available=False,
            scoring_breakdown=heuristics.scoring_breakdown,
            metadata=extra_meta,
        )

    def analyze_image(
        self, image_bytes: bytes, mime_type: str, filename: str, context: str = ""
    ) -> AnalysisResponse:
        """Analyze a user-uploaded screenshot using Gemini Vision. Requires GEMINI_API_KEY."""
        client = self._get_client()
        if client is None:
            raise RuntimeError(
                "Gemini API key is not configured. Screenshot vision analysis requires GEMINI_API_KEY in backend/.env. "
                "You can copy text from the screenshot into Scan Message to run rule-based detection offline."
            )

        prompt = (
            "Inspect this screenshot (WhatsApp, SMS, email, payment request, or fake notice) for scam indicators.\n"
            f"User context: {context or 'None provided'}\n"
            "Extract exact visible text phrases that appear suspicious, inspect any visible URLs or sender info, "
            "and explain clearly whether it shows signs of digital arrest, KYC phishing, courier scam, job scam, or payment fraud.\n\n"
            f"{JSON_SCHEMA_PROMPT}"
        )
        resp = client.models.generate_content(
            model=self.settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
        if not resp.text:
            raise RuntimeError("Gemini returned an empty response for screenshot analysis.")

        parsed = self._parse_gemini_json(resp.text)
        return self._merge_gemini_with_evidence(
            parsed,
            scan_type="image",
            baseline_hits=[],
            baseline_score=int(parsed.get("risk_score", 0) or 0),
            baseline_evidence=[f"Analyzed uploaded screenshot: {filename} ({mime_type})"],
            extra_metadata={"filename": filename, "mime_type": mime_type},
        )

    def analyze_audio(
        self,
        audio_bytes: Optional[bytes] = None,
        mime_type: Optional[str] = None,
        filename: Optional[str] = None,
        transcript: Optional[str] = None,
        context: Optional[str] = None,
    ) -> AnalysisResponse:
        """Analyze call/voice recording or transcript with explicit deepfake uncertainty boundaries."""
        authenticity_note = (
            "IMPORTANT BOUNDARY: Voice authenticity / AI deepfake generation CANNOT be verified by this tool. "
            "Content-based scam suspicion evaluates WHAT is being asked (money, secrecy, OTPs), NOT acoustic deepfake forensics."
        )

        if audio_bytes and self._get_client() is None and not transcript:
            raise RuntimeError(
                "Gemini API key is not configured. Audio file transcription/analysis requires GEMINI_API_KEY in backend/.env. "
                "If you have a transcript of what the caller said, paste it in the transcript field for rule-based content analysis."
            )

        client = self._get_client()
        if client is not None and (audio_bytes or transcript):
            try:
                parts: list[Any] = []
                if audio_bytes and mime_type:
                    parts.append(types.Part.from_bytes(data=audio_bytes, mime_type=mime_type))
                prompt = (
                    "Analyze this audio recording and/or transcript for scam manipulation, impersonation, "
                    "emergency money requests, OTP requests, or digital arrest threats.\n"
                    f"Provided transcript: {transcript or 'Listen to audio'}\n"
                    f"Context: {context or 'None'}\n\n"
                    "CRITICAL: NEVER claim the voice is definitely AI-generated or cloned. "
                    "Always explain in 'uncertainty' that voice authenticity / acoustic deepfake verification is NOT possible here.\n\n"
                    f"{JSON_SCHEMA_PROMPT}"
                )
                parts.append(prompt)
                resp = client.models.generate_content(
                    model=self.settings.gemini_model,
                    contents=parts,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        response_mime_type="application/json",
                        temperature=0.1,
                    ),
                )
                if resp.text:
                    parsed = self._parse_gemini_json(resp.text)
                    base_ev = [authenticity_note]
                    if filename:
                        base_ev.append(f"Analyzed audio file: {filename}")
                    heur_hits = evaluate_text_heuristics(transcript).scoring_breakdown if transcript else []
                    base_score = min(100, sum(h.points for h in heur_hits))
                    res = self._merge_gemini_with_evidence(
                        parsed,
                        scan_type="audio",
                        baseline_hits=heur_hits,
                        baseline_score=base_score,
                        baseline_evidence=base_ev,
                        extra_metadata={
                            "filename": filename,
                            "has_audio_file": bool(audio_bytes),
                            "has_transcript": bool(transcript),
                            "voice_authenticity_verified": False,
                            "deepfake_detection_available": False,
                        },
                    )
                    if "voice authenticity" not in res.uncertainty.lower():
                        res.uncertainty = f"{res.uncertainty} {authenticity_note}"
                    return res
            except Exception as exc:
                logger.warning("Gemini audio analysis failed: %s", exc)
                if not transcript:
                    raise RuntimeError(f"Audio analysis failed: {exc}") from exc

        # Transcript-only heuristic fallback
        assert transcript is not None
        heuristics = evaluate_text_heuristics(transcript)
        category = (
            "voice_impersonation"
            if heuristics.category == "safe_or_low_risk" and heuristics.risk_score >= 30
            else heuristics.category
        )
        actions = _default_actions(category, heuristics.risk_level)
        if "known number" not in " ".join(actions).lower():
            actions.append("Independently call the person back using their previously saved known number.")

        return AnalysisResponse(
            scan_type="audio",
            risk_level=heuristics.risk_level,
            risk_score=heuristics.risk_score,
            category=category,
            summary=_build_heuristic_summary(category, heuristics.risk_level, heuristics.red_flags),
            suspicious_phrases=heuristics.suspicious_phrases,
            red_flags=heuristics.red_flags,
            manipulation_tactics=heuristics.manipulation_tactics,
            identity_status="unknown",
            evidence=[authenticity_note] + heuristics.evidence,
            recommended_actions=actions,
            uncertainty=(
                "Voice authenticity / AI voice cloning CANNOT be verified from a transcript or without a dedicated acoustic deepfake forensics model. "
                "This result reflects content-based scam indicators only."
            ),
            disclaimer="Content-based transcript assessment only (not deepfake audio forensics), not a guarantee.",
            analysis_mode="heuristic_fallback",
            ai_available=False,
            scoring_breakdown=heuristics.scoring_breakdown,
            metadata={
                "filename": filename,
                "has_audio_file": bool(audio_bytes),
                "has_transcript": True,
                "voice_authenticity_verified": False,
                "deepfake_detection_available": False,
            },
        )
