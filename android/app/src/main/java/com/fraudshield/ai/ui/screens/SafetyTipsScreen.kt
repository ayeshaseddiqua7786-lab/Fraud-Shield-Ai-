package com.fraudshield.ai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.fraudshield.ai.ui.theme.CardSurface
import com.fraudshield.ai.ui.theme.RiskHigh
import com.fraudshield.ai.ui.theme.TealAccent

@Composable
fun SafetyTipsScreen(onBack: () -> Unit) {
    val tips = listOf(
        "Digital Arrest Is Fake" to "Police, CBI, ED, or courts NEVER conduct arrests on video call and NEVER ask you to transfer money to prove innocence.",
        "Never Share OTP or PIN" to "No bank or customer care needs your OTP, PIN, or CVV to block fraud or issue a refund.",
        "Verify Bank Calls Yourself" to "Hang up and dial the official number printed on the back of your bank card.",
        "Voice Cloning Emergency Trick" to "If someone sounds like a panicked relative asking for UPI money, hang up and call their saved number directly.",
        "Emergency Cyber Crime Helpline" to "If scammed, call 1930 immediately or report at cybercrime.gov.in."
    )

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text("Safety Tips", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text(
            "Legitimate authorities or banks NEVER ask you to pay to prove your innocence.",
            color = RiskHigh,
            fontWeight = FontWeight.SemiBold
        )
        tips.forEach { (title, body) ->
            Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text(title, fontWeight = FontWeight.Bold, color = TealAccent)
                    Text(body, style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
        OutlinedButton(onClick = onBack, modifier = Modifier.fillMaxWidth()) {
            Text("Back")
        }
    }
}
