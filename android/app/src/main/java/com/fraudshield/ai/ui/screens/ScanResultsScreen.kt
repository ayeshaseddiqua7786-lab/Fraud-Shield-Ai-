package com.fraudshield.ai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.fraudshield.ai.data.MessageScanResult
import com.fraudshield.ai.data.RiskLevel
import com.fraudshield.ai.ui.theme.CardSurface
import com.fraudshield.ai.ui.theme.RiskHigh
import com.fraudshield.ai.ui.theme.RiskLow
import com.fraudshield.ai.ui.theme.RiskMedium
import com.fraudshield.ai.ui.theme.TealAccent

@Composable
fun ScanResultsScreen(result: MessageScanResult, onBackHome: () -> Unit) {
    val riskColor = when (result.riskLevel) {
        RiskLevel.HIGH -> RiskHigh
        RiskLevel.MEDIUM -> RiskMedium
        RiskLevel.LOW -> RiskLow
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Scan Results", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)

        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(
                    "${result.riskLevel.name} RISK (${result.riskScore}/100)",
                    color = riskColor,
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold
                )
                Text("Category: ${result.category}")
                Text("Engine: ${result.analysisMode}", color = TealAccent, style = MaterialTheme.typography.labelMedium)
                Text(result.summary)
            }
        }

        if (result.redFlags.isNotEmpty()) {
            Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("Detected Red Flags", fontWeight = FontWeight.SemiBold)
                    result.redFlags.forEach { flag -> Text("• $flag") }
                }
            }
        }

        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Recommended Safety Actions", fontWeight = FontWeight.SemiBold, color = TealAccent)
                result.recommendedActions.forEach { act -> Text("• $act") }
            }
        }

        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Uncertainty & Evidence", fontWeight = FontWeight.SemiBold)
                result.evidence.forEach { ev -> Text("• $ev", style = MaterialTheme.typography.bodySmall) }
                Spacer(modifier = Modifier.height(4.dp))
                Text(result.uncertainty, style = MaterialTheme.typography.bodySmall)
            }
        }

        Button(onClick = onBackHome, modifier = Modifier.fillMaxWidth()) {
            Text("Back to Home")
        }
    }
}
