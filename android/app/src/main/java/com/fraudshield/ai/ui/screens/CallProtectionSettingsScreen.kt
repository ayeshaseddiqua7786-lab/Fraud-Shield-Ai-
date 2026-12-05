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
import com.fraudshield.ai.ui.theme.CardSurface

@Composable
fun CallProtectionSettingsScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val prefs = remember { FraudShieldPrefs(context) }

    var backendUrl by remember { mutableStateOf(prefs.backendBaseUrl) }
    var notifyUnknown by remember { mutableStateOf(prefs.notifyOnUnknownCallers) }
    var autoReject by remember { mutableStateOf(prefs.autoRejectConfirmedHighRisk) }
    var savedBanner by remember { mutableStateOf(false) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Call Protection Settings", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)

        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("FastAPI Backend URL", fontWeight = FontWeight.SemiBold)
                OutlinedTextField(
                    value = backendUrl,
                    onValueChange = { backendUrl = it },
                    label = { Text("Backend Base URL (e.g. http://10.0.2.2:8000)") },
                    modifier = Modifier.fillMaxWidth()
                )
            }
        }

        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text("Show Caution Alert for Unsaved Numbers", fontWeight = FontWeight.Medium)
                        Text(
                            "Labels unknown callers honestly as 'Unknown' (never as a scam without evidence).",
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                    Switch(checked = notifyUnknown, onCheckedChange = { notifyUnknown = it })
                }

                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text("Auto-Reject Confirmed Reported Scam Numbers", fontWeight = FontWeight.Medium)
                        Text(
                            "OFF by default. Only rejects calls if confirmed scam reports exist and you consent.",
                            style = MaterialTheme.typography.bodySmall
                        )
                    }
                    Switch(checked = autoReject, onCheckedChange = { autoReject = it })
                }
            }
        }

        Button(
            onClick = {
                prefs.backendBaseUrl = backendUrl
                prefs.notifyOnUnknownCallers = notifyUnknown
                prefs.autoRejectConfirmedHighRisk = autoReject
                savedBanner = true
            },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Save Settings")
        }

        if (savedBanner) {
            Text("Settings saved locally.")
        }

        OutlinedButton(onClick = onBack, modifier = Modifier.fillMaxWidth()) {
            Text("Back")
        }
    }
}
