package com.fraudshield.ai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.fraudshield.ai.data.CallerScreeningInfo
import com.fraudshield.ai.data.FraudShieldPrefs
import com.fraudshield.ai.data.RiskLevel
import com.fraudshield.ai.ui.theme.CardSurface
import com.fraudshield.ai.ui.theme.RiskHigh
import com.fraudshield.ai.ui.theme.RiskLow
import com.fraudshield.ai.ui.theme.RiskMedium

@Composable
fun RecentCallWarningsScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val prefs = remember { FraudShieldPrefs(context) }
    val warnings = remember { prefs.getCallWarnings() }

    Column(
        modifier = Modifier.fillMaxSize().padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("Recent Call Warnings", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)

        if (warnings.isEmpty()) {
            Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
                Text(
                    "No incoming call screening events logged yet. Real calls appear here once CallScreeningService is enabled on a physical Android device.",
                    modifier = Modifier.padding(16.dp)
                )
            }
        } else {
            LazyColumn(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                items(warnings) { item ->
                    CallerWarningCard(item)
                }
            }
        }

        OutlinedButton(onClick = onBack, modifier = Modifier.fillMaxWidth()) {
            Text("Back")
        }
    }
}

@Composable
private fun CallerWarningCard(info: CallerScreeningInfo) {
    val riskColor = when (info.riskLevel) {
        RiskLevel.HIGH -> RiskHigh
        RiskLevel.MEDIUM -> RiskMedium
        RiskLevel.LOW -> RiskLow
    }

    Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(info.phoneNumber, fontWeight = FontWeight.Bold)
                Text("${info.riskLevel.name} (${info.riskScore}/100)", color = riskColor, fontWeight = FontWeight.Bold)
            }
            if (info.isSimulated) {
                Text("SIMULATED DEMO EVENT", color = RiskMedium, style = MaterialTheme.typography.labelSmall)
            }
            Text("Contact status: ${if (info.isSavedContact) "Saved in contacts" else "Not saved in contacts"}")
            Text("Identity: ${info.verifiedCallerName} (${info.identityStatus.name})")
            Text("Organization: ${info.verifiedOrganization}")
            Text("Reputation: ${info.reputation}")
            info.reasons.forEach { reason ->
                Text("• $reason", style = MaterialTheme.typography.bodySmall)
            }
            Text("Recommendation: ${info.recommendation}", fontWeight = FontWeight.Medium)
        }
    }
}
