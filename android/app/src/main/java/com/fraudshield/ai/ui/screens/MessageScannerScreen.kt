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
import com.fraudshield.ai.data.BackendApiClient
import com.fraudshield.ai.data.FraudShieldPrefs
import com.fraudshield.ai.data.LocalRiskEngine
import com.fraudshield.ai.data.MessageScanResult
import com.fraudshield.ai.ui.theme.CardSurface
import kotlinx.coroutines.launch

@Composable
fun MessageScannerScreen(
    initialText: String = "",
    onScanComplete: (MessageScanResult) -> Unit,
    onBack: () -> Unit
) {
    val context = LocalContext.current
    val prefs = remember { FraudShieldPrefs(context) }
    val scope = rememberCoroutineScope()

    var inputText by remember { mutableStateOf(initialText) }
    var loading by remember { mutableStateOf(false) }
    var statusNote by remember { mutableStateOf("") }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Message & Link Scanner", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text(
            "Paste suspicious SMS, WhatsApp messages, or what a caller said. Never type your real OTP or PIN.",
            style = MaterialTheme.typography.bodySmall
        )

        OutlinedTextField(
            value = inputText,
            onValueChange = { inputText = it },
            label = { Text("Suspicious message text") },
            minLines = 5,
            modifier = Modifier.fillMaxWidth()
        )

        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Column(modifier = Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Quick Test Sample:", fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.labelMedium)
                TextButton(
                    onClick = {
                        inputText = "Your Aadhaar has been linked to a criminal case. A CBI officer will contact you. Do not tell your family. Transfer Rs 50,000 for verification."
                    }
                ) {
                    Text("Load Digital Arrest Sample")
                }
            }
        }

        if (statusNote.isNotBlank()) {
            Text(statusNote, style = MaterialTheme.typography.bodySmall)
        }

        Button(
            onClick = {
                if (inputText.trim().length < 3) {
                    statusNote = "Please enter at least 3 characters."
                    return@Button
                }
                loading = true
                statusNote = ""
                scope.launch {
                    val result = try {
                        BackendApiClient.analyzeMessage(prefs.backendBaseUrl, inputText, "android_scanner")
                    } catch (_: Exception) {
                        statusNote = "Backend unreachable — used on-device deterministic fallback."
                        LocalRiskEngine.analyzeMessageLocally(inputText)
                    }
                    loading = false
                    onScanComplete(result)
                }
            },
            enabled = !loading,
            modifier = Modifier.fillMaxWidth().height(50.dp)
        ) {
            Text(if (loading) "Analyzing..." else "Analyze Now")
        }

        OutlinedButton(onClick = onBack, modifier = Modifier.fillMaxWidth()) {
            Text("Back")
        }
    }
}
