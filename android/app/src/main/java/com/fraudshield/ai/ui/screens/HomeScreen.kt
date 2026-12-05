package com.fraudshield.ai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.fraudshield.ai.data.FraudShieldPrefs
import com.fraudshield.ai.data.LocalRiskEngine
import com.fraudshield.ai.service.NotificationHelper
import com.fraudshield.ai.ui.theme.CardSurface
import com.fraudshield.ai.ui.theme.ElevatedSurface
import com.fraudshield.ai.ui.theme.TealAccent

@Composable
fun HomeScreen(
    onNavigate: (String) -> Unit
) {
    val context = LocalContext.current
    val prefs = remember { FraudShieldPrefs(context) }
    val screeningActive = remember { isCallScreeningRoleHeld(context) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("FRAUD SHIELD AI", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Your Digital Safety Companion", color = TealAccent, style = MaterialTheme.typography.bodyMedium)

        Card(colors = CardDefaults.cardColors(containerColor = ElevatedSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Call Protection Status", fontWeight = FontWeight.SemiBold)
                Text(
                    if (screeningActive) "CallScreeningService Role: ACTIVE"
                    else "CallScreeningService Role: NOT GRANTED (Tap Permissions below on a physical Android 10+ phone)"
                )
                Text(
                    "Auto-Reject High Risk: ${if (prefs.autoRejectConfirmedHighRisk) "Enabled" else "Disabled (Safe default)"}"
                )
            }
        }

        Button(onClick = { onNavigate("scanner") }, modifier = Modifier.fillMaxWidth()) {
            Text("Message & Link Scanner")
        }
        Button(onClick = { onNavigate("warnings") }, modifier = Modifier.fillMaxWidth()) {
            Text("Recent Call Warnings")
        }
        Button(onClick = { onNavigate("call_settings") }, modifier = Modifier.fillMaxWidth()) {
            Text("Call Protection Settings")
        }
        Button(onClick = { onNavigate("permissions") }, modifier = Modifier.fillMaxWidth()) {
            Text("Permission Setup")
        }
        Button(onClick = { onNavigate("tips") }, modifier = Modifier.fillMaxWidth()) {
            Text("Safety Education & Tips")
        }

        // Clearly labelled simulated test trigger for demoing notifications on emulators
        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Simulated Call Alert Demo (Test Fixture)", fontWeight = FontWeight.SemiBold)
                Text(
                    "Simulates how Fraud Shield notifies you if a reported/unverified caller claims to be CBI. Clearly marked SIMULATED.",
                    style = MaterialTheme.typography.bodySmall
                )
                OutlinedButton(
                    onClick = {
                        val sim = LocalRiskEngine.evaluateIncomingCall(
                            rawNumber = "+91 90000 11111",
                            isSavedContact = false,
                            savedContactName = null,
                            localReportedCount = 1,
                            claimedOrganization = "CBI (Simulated Demo)",
                            isSimulated = true
                        )
                        prefs.saveCallWarning(sim)
                        NotificationHelper.showIncomingCallAlert(context, sim)
                        onNavigate("warnings")
                    },
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text("Trigger Simulated Call Alert")
                }
            }
        }
    }
}
