package com.fraudshield.ai.ui.screens

import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.fraudshield.ai.ui.theme.CardSurface
import com.fraudshield.ai.ui.theme.TealAccent

@Composable
fun WelcomeScreen(onGetStarted: () -> Unit) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.Start
    ) {
        Icon(
            imageVector = Icons.Default.Shield,
            contentDescription = "Fraud Shield Logo",
            tint = TealAccent,
            modifier = Modifier.size(64.dp)
        )
        Spacer(modifier = Modifier.height(16.dp))
        Text(
            text = "FRAUD SHIELD AI",
            style = MaterialTheme.typography.headlineMedium,
            fontWeight = FontWeight.Bold
        )
        Text(
            text = "Spot It. Stop It. Before It Costs Anything.",
            style = MaterialTheme.typography.titleMedium,
            color = TealAccent
        )
        Spacer(modifier = Modifier.height(16.dp))
        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("How Fraud Shield Protects You:", fontWeight = FontWeight.SemiBold)
                Text("• Screens incoming calls via Android's official CallScreeningService.")
                Text("• Distinguishes saved contacts, official helplines, and unknown numbers honestly.")
                Text("• Detects fake police/CBI digital arrest threats, KYC phishing, and scam links.")
                Text("• Never secretly records calls or uploads your private contacts.")
            }
        }
        Spacer(modifier = Modifier.height(24.dp))
        Button(
            onClick = onGetStarted,
            modifier = Modifier.fillMaxWidth().height(52.dp)
        ) {
            Text("Continue to Permission Setup", fontWeight = FontWeight.SemiBold)
        }
    }
}
