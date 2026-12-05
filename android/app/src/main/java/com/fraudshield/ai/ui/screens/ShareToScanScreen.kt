package com.fraudshield.ai.ui.screens

import androidx.compose.foundation.layout.*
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

/**
 * Handles text shared from WhatsApp, SMS, or other messaging apps via Android's ACTION_SEND sheet.
 */
@Composable
fun ShareToScanScreen(
    sharedText: String,
    onResultReady: (MessageScanResult) -> Unit,
    onCancel: () -> Unit
) {
    val context = LocalContext.current
    val prefs = remember { FraudShieldPrefs(context) }
    val scope = rememberCoroutineScope()
    var scanning by remember { mutableStateOf(false) }

    Column(
        modifier = Modifier.fillMaxSize().padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Share-to-Scan (WhatsApp / Messaging)", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Text("Review the shared content below before scanning:")

        Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
            Text(sharedText, modifier = Modifier.padding(16.dp))
        }

        Button(
            onClick = {
                scanning = true
                scope.launch {
                    val res = try {
                        BackendApiClient.analyzeMessage(prefs.backendBaseUrl, sharedText, "whatsapp_share")
                    } catch (_: Exception) {
                        LocalRiskEngine.analyzeMessageLocally(sharedText)
                    }
                    scanning = false
                    onResultReady(res)
                }
            },
            enabled = !scanning,
            modifier = Modifier.fillMaxWidth().height(50.dp)
        ) {
            Text(if (scanning) "Analyzing Shared Message..." else "Scan Shared Content")
        }

        OutlinedButton(onClick = onCancel, modifier = Modifier.fillMaxWidth()) {
            Text("Cancel")
        }
    }
}
