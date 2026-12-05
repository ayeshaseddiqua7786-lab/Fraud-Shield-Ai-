package com.fraudshield.ai.data

import java.util.UUID

/**
 * On-device deterministic evaluation engine.
 *
 * STRICT CALL PROTECTION RULES:
 * - An unsaved number is NOT automatically labelled a scam.
 * - Unknown identity is labelled UNKNOWN; never invent caller or company names.
 * - Never invent community scam reports.
 */
object LocalRiskEngine {

    fun evaluateIncomingCall(
        rawNumber: String,
        isSavedContact: Boolean,
        savedContactName: String?,
        localReportedCount: Int = 0,
        claimedOrganization: String? = null,
        isSimulated: Boolean = false
    ): CallerScreeningInfo {
        val displayNumber = rawNumber.ifBlank { "Private / Hidden Number" }
        val official = VerifiedDirectory.lookup(rawNumber)

        val reasons = mutableListOf<String>()
        var score = 0

        if (isSavedContact) {
            reasons.add("Number is saved in your contacts.")
        } else {
            reasons.add("Number is not saved in contacts.")
        }

        val verifiedName: String
        val verifiedOrg: String
        val identityStatus: IdentityStatus

        if (isSavedContact) {
            identityStatus = IdentityStatus.VERIFIED
            verifiedName = savedContactName?.takeIf { it.isNotBlank() } ?: "Saved Contact"
            verifiedOrg = official?.name ?: "Personal Contact"
        } else if (official != null) {
            identityStatus = IdentityStatus.VERIFIED
            verifiedName = official.name
            verifiedOrg = official.name
            reasons.add("Matches public official helpline directory (${official.website}).")
        } else {
            identityStatus = IdentityStatus.UNKNOWN
            verifiedName = "Unknown"
            verifiedOrg = "Not verified"
            reasons.add("Caller identity could not be verified against official directories.")
        }

        val reputationText = if (localReportedCount > 0) {
            score += minOf(55, 35 + (localReportedCount - 1) * 10)
            reasons.add("Number has $localReportedCount confirmed scam report(s) in Fraud Shield records.")
            "$localReportedCount community report(s) recorded"
        } else {
            reasons.add("No community scam reports are recorded for this number.")
            "No scam reports recorded"
        }

        if (!claimedOrganization.isNullOrBlank()) {
            val matchesOfficial = official != null &&
                official.name.contains(claimedOrganization, ignoreCase = true)
            if (!matchesOfficial) {
                score += 40
                reasons.add(
                    "Caller claims to represent '$claimedOrganization', but identity is NOT verified."
                )
            }
        }

        val riskLevel = when {
            score >= 60 -> RiskLevel.HIGH
            score >= 30 -> RiskLevel.MEDIUM
            else -> RiskLevel.LOW
        }

        val recommendation = when (riskLevel) {
            RiskLevel.HIGH ->
                "High risk indicators detected. End the call if suspicious and verify via the organization's official website or call 1930."
            RiskLevel.MEDIUM ->
                "Be cautious. Do not share OTPs, banking information, Aadhaar, or passwords."
            RiskLevel.LOW ->
                if (isSavedContact || official != null) {
                    "Known or official helpline number. Still never share OTPs, PINs, or CVV codes."
                } else {
                    "Unsaved number with unknown identity — being unsaved does NOT mean it is a scam. Stay cautious and do not share OTPs or banking details."
                }
        }

        return CallerScreeningInfo(
            id = UUID.randomUUID().toString(),
            phoneNumber = displayNumber,
            isSavedContact = isSavedContact,
            savedContactName = savedContactName,
            verifiedCallerName = verifiedName,
            verifiedOrganization = verifiedOrg,
            identityStatus = if (!claimedOrganization.isNullOrBlank() && official == null) {
                IdentityStatus.UNVERIFIED
            } else {
                identityStatus
            },
            reputation = reputationText,
            communityReportCount = localReportedCount,
            riskLevel = riskLevel,
            riskScore = minOf(100, score),
            reasons = reasons,
            recommendation = recommendation,
            timestampMillis = System.currentTimeMillis(),
            isSimulated = isSimulated
        )
    }

    fun analyzeMessageLocally(text: String): MessageScanResult {
        val lower = text.lowercase()
        var score = 0
        val flags = mutableListOf<String>()
        val evidence = mutableListOf<String>()
        var category = "safe_or_low_risk"

        fun matchRule(points: Int, cat: String, label: String, regex: Regex) {
            val m = regex.find(lower)
            if (m != null) {
                score += points
                flags.add(label)
                evidence.add("Matched phrase: \"${m.value}\"")
                if (category == "safe_or_low_risk") category = cat
            }
        }

        matchRule(
            30, "digital_arrest", "Fake Police / CBI / Digital Arrest Threat",
            Regex("""\b(cbi|ncb|digital arrest|arrest warrant|linked to a criminal case|illegal parcel|money laundering)\b""")
        )
        matchRule(
            25, "digital_arrest", "Demand for Secrecy or Video Call Isolation",
            Regex("""(do not tell|don't tell|keep.*secret|stay on.*video call|cooperate immediately)""")
        )
        matchRule(
            30, "banking_kyc", "Fake Bank KYC or Account Suspension Threat",
            Regex("""(update.*kyc|kyc.*expired|account.*(blocked|suspended|frozen))""")
        )
        matchRule(
            35, "banking_kyc", "Request for OTP, PIN, CVV, or Screen Sharing",
            Regex("""\b(share|send|enter|confirm)\b.{0,20}\b(otp|pin|cvv|password|anydesk|teamviewer)\b""")
        )
        matchRule(
            28, "courier_parcel", "Fake Courier Customs or Seized Parcel Claim",
            Regex("""(parcel|courier).{0,30}(customs|seized|detained|duty|fee)""")
        )
        matchRule(
            28, "job_investment", "Suspicious Job / Guaranteed Return Scheme",
            Regex("""(registration fee|guaranteed.*(profit|return)|double your money|like youtube videos)""")
        )
        matchRule(
            25, "phishing_url", "Suspicious External Link or High-Risk Domain",
            Regex("""https?://[^\s]*\.(xyz|top|click|tk|vip)|bit\.ly|tinyurl\.com""")
        )

        val cappedScore = minOf(100, score)
        val riskLevel = when {
            cappedScore >= 60 -> RiskLevel.HIGH
            cappedScore >= 30 -> RiskLevel.MEDIUM
            else -> RiskLevel.LOW
        }

        val summary = when (riskLevel) {
            RiskLevel.HIGH -> "High scam risk detected ($category). Do not act on threats, click links, or transfer money."
            RiskLevel.MEDIUM -> "Moderate scam indicators found. Verify independently through official channels."
            RiskLevel.LOW -> "No strong scam patterns matched by on-device rules. Still stay cautious with unfamiliar senders."
        }

        val actions = if (riskLevel == RiskLevel.LOW) {
            listOf("Remain cautious with unfamiliar links and never share OTPs or PINs.")
        } else {
            listOf(
                "Do NOT share OTP, PIN, CVV, Aadhaar, or bank details.",
                "Do NOT transfer money for verification, clearance, or job fees.",
                "Report cyber fraud at 1930 or cybercrime.gov.in."
            )
        }

        return MessageScanResult(
            riskLevel = riskLevel,
            riskScore = cappedScore,
            category = category,
            summary = summary,
            redFlags = flags,
            evidence = if (evidence.isEmpty()) listOf("No known scam phrases matched.") else evidence,
            recommendedActions = actions,
            uncertainty = "Analyzed with on-device deterministic rules (backend Gemini AI was offline or not reached).",
            analysisMode = "on_device_fallback"
        )
    }
}
