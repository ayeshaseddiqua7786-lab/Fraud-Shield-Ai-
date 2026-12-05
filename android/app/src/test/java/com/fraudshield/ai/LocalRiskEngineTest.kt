package com.fraudshield.ai

import com.fraudshield.ai.data.IdentityStatus
import com.fraudshield.ai.data.LocalRiskEngine
import com.fraudshield.ai.data.RiskLevel
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class LocalRiskEngineTest {

    @Test
    fun unsavedHarmlessNumber_isNotLabelledScam() {
        val result = LocalRiskEngine.evaluateIncomingCall(
            rawNumber = "+91 91234 56789",
            isSavedContact = false,
            savedContactName = null,
            localReportedCount = 0
        )
        assertEquals(RiskLevel.LOW, result.riskLevel)
        assertEquals(IdentityStatus.UNKNOWN, result.identityStatus)
        assertEquals("Unknown", result.verifiedCallerName)
        assertEquals("Not verified", result.verifiedOrganization)
        assertTrue(result.recommendation.contains("does NOT mean it is a scam"))
    }

    @Test
    fun officialHelpline_isVerified() {
        val result = LocalRiskEngine.evaluateIncomingCall(
            rawNumber = "1930",
            isSavedContact = false,
            savedContactName = null
        )
        assertEquals(IdentityStatus.VERIFIED, result.identityStatus)
        assertEquals(RiskLevel.LOW, result.riskLevel)
        assertTrue(result.verifiedOrganization.contains("Cyber Crime"))
    }

    @Test
    fun digitalArrestMessage_isHighRisk() {
        val result = LocalRiskEngine.analyzeMessageLocally(
            "Your Aadhaar is linked to a criminal case. Stay on video call, do not tell your family, and share OTP."
        )
        assertEquals(RiskLevel.HIGH, result.riskLevel)
        assertEquals("digital_arrest", result.category)
    }
}
