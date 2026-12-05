package com.fraudshield.ai.data

enum class RiskLevel {
    LOW, MEDIUM, HIGH
}

enum class IdentityStatus {
    VERIFIED, UNVERIFIED, UNKNOWN
}

data class CallerScreeningInfo(
    val id: String,
    val phoneNumber: String,
    val isSavedContact: Boolean,
    val savedContactName: String?,
    val verifiedCallerName: String,
    val verifiedOrganization: String,
    val identityStatus: IdentityStatus,
    val reputation: String,
    val communityReportCount: Int,
    val riskLevel: RiskLevel,
    val riskScore: Int,
    val reasons: List<String>,
    val recommendation: String,
    val timestampMillis: Long,
    val isSimulated: Boolean = false
)

data class MessageScanResult(
    val riskLevel: RiskLevel,
    val riskScore: Int,
    val category: String,
    val summary: String,
    val redFlags: List<String>,
    val evidence: List<String>,
    val recommendedActions: List<String>,
    val uncertainty: String,
    val analysisMode: String
)
