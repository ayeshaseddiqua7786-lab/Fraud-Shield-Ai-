package com.fraudshield.ai.service

import android.os.Build
import android.telecom.Call
import android.telecom.CallScreeningService
import com.fraudshield.ai.data.BackendApiClient
import com.fraudshield.ai.data.FraudShieldPrefs
import com.fraudshield.ai.data.LocalRiskEngine
import com.fraudshield.ai.data.RiskLevel
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

/**
 * Supported Android CallScreeningService implementation.
 *
 * - Runs only when the user grants the Default Call Screening role (API 29+).
 * - Never auto-rejects calls unless the user explicitly enables consent in settings.
 * - Never labels an unsaved number as a scam automatically.
 * - Never invents caller names or company affiliations.
 */
class FraudCallScreeningService : CallScreeningService() {

    private val serviceScope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    override fun onScreenCall(callDetails: Call.Details) {
        // Only screen incoming calls
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q &&
            callDetails.callDirection != Call.Details.DIRECTION_INCOMING
        ) {
            respondToCall(callDetails, CallResponse.Builder().build())
            return
        }

        val incomingNumber = callDetails.handle?.schemeSpecificPart.orEmpty()
        val prefs = FraudShieldPrefs(applicationContext)
        val contactMatch = ContactLookupHelper.lookupLocalContact(applicationContext, incomingNumber)
        val localReports = prefs.getReportCount(incomingNumber)

        val immediateAssessment = LocalRiskEngine.evaluateIncomingCall(
            rawNumber = incomingNumber,
            isSavedContact = contactMatch.isSaved,
            savedContactName = contactMatch.displayName,
            localReportedCount = localReports
        )

        // Do not reject or block without explicit user consent
        val responseBuilder = CallResponse.Builder()
            .setDisallowCall(false)
            .setRejectCall(false)
            .setSilenceCall(false)
            .setSkipCallLog(false)
            .setSkipNotification(false)

        if (prefs.autoRejectConfirmedHighRisk &&
            immediateAssessment.riskLevel == RiskLevel.HIGH &&
            immediateAssessment.communityReportCount > 0
        ) {
            responseBuilder
                .setDisallowCall(true)
                .setRejectCall(true)
        }

        // Respond immediately so incoming call ring is never delayed
        respondToCall(callDetails, responseBuilder.build())

        // Persist screening log and display supported warning notification asynchronously
        serviceScope.launch {
            val remoteReports = BackendApiClient.lookupPhoneReports(
                baseUrl = prefs.backendBaseUrl,
                phoneNumber = incomingNumber,
                isSaved = contactMatch.isSaved
            )
            val totalReports = maxOf(localReports, remoteReports ?: 0)
            val finalAssessment = if (totalReports != localReports) {
                LocalRiskEngine.evaluateIncomingCall(
                    rawNumber = incomingNumber,
                    isSavedContact = contactMatch.isSaved,
                    savedContactName = contactMatch.displayName,
                    localReportedCount = totalReports
                )
            } else {
                immediateAssessment
            }

            prefs.saveCallWarning(finalAssessment)

            val shouldNotify = finalAssessment.riskLevel != RiskLevel.LOW ||
                (!finalAssessment.isSavedContact && prefs.notifyOnUnknownCallers)
            if (shouldNotify) {
                NotificationHelper.showIncomingCallAlert(applicationContext, finalAssessment)
            }
        }
    }
}
