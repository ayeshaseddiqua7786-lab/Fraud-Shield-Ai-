package com.fraudshield.ai.ui.screens

import android.Manifest
import android.app.role.RoleManager
import android.content.Context
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.fraudshield.ai.ui.theme.CardSurface
import com.fraudshield.ai.ui.theme.TealAccent

@Composable
fun PermissionSetupScreen(onContinueHome: () -> Unit) {
    val context = LocalContext.current
    var contactsGranted by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.READ_CONTACTS) ==
                PackageManager.PERMISSION_GRANTED
        )
    }
    var notificationsGranted by remember {
        mutableStateOf(
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) ==
                    PackageManager.PERMISSION_GRANTED
            } else true
        )
    }
    var callScreeningHeld by remember { mutableStateOf(isCallScreeningRoleHeld(context)) }

    val contactsLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted -> contactsGranted = granted }

    val notifLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted -> notificationsGranted = granted }

    val roleLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) {
        callScreeningHeld = isCallScreeningRoleHeld(context)
    }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text(
            "Permission Setup",
            style = MaterialTheme.typography.headlineSmall,
            fontWeight = FontWeight.Bold
        )
        Text(
            "Fraud Shield only asks for minimum permissions with clear explanations.",
            style = MaterialTheme.typography.bodyMedium
        )

        PermissionCard(
            title = "1. Default Call Screening Role (Android 10+)",
            description = "Allows Android to pass incoming caller numbers to Fraud Shield for safety alerts. Requires API 29+ physical device.",
            statusText = if (callScreeningHeld) "Enabled" else "Not Enabled",
            buttonText = if (callScreeningHeld) "Role Active" else "Enable Call Screening",
            enabled = !callScreeningHeld && Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q,
            onClick = {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    val rm = context.getSystemService(RoleManager::class.java)
                    if (rm != null && rm.isRoleAvailable(RoleManager.ROLE_CALL_SCREENING)) {
                        roleLauncher.launch(rm.createRequestRoleIntent(RoleManager.ROLE_CALL_SCREENING))
                    }
                }
            }
        )

        PermissionCard(
            title = "2. Read Contacts (Optional, Local Only)",
            description = "Checks locally if an incoming caller is already saved in your contacts. Your contacts are NEVER uploaded.",
            statusText = if (contactsGranted) "Granted" else "Not Granted",
            buttonText = if (contactsGranted) "Granted" else "Allow Contacts Check",
            enabled = !contactsGranted,
            onClick = { contactsLauncher.launch(Manifest.permission.READ_CONTACTS) }
        )

        PermissionCard(
            title = "3. Post Notifications (Android 13+)",
            description = "Displays real-time incoming call warning alerts on your screen.",
            statusText = if (notificationsGranted) "Granted" else "Not Granted",
            buttonText = if (notificationsGranted) "Granted" else "Allow Notifications",
            enabled = !notificationsGranted && Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU,
            onClick = {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                    notifLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                }
            }
        )

        Spacer(modifier = Modifier.height(6.dp))
        Button(
            onClick = onContinueHome,
            modifier = Modifier.fillMaxWidth().height(50.dp)
        ) {
            Text("Go to Protection Home")
        }
    }
}

@Composable
private fun PermissionCard(
    title: String,
    description: String,
    statusText: String,
    buttonText: String,
    enabled: Boolean,
    onClick: () -> Unit
) {
    Card(colors = CardDefaults.cardColors(containerColor = CardSurface)) {
        Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(title, fontWeight = FontWeight.SemiBold)
            Text(description, style = MaterialTheme.typography.bodySmall)
            Text("Status: $statusText", color = TealAccent, style = MaterialTheme.typography.labelMedium)
            Button(onClick = onClick, enabled = enabled) {
                Text(buttonText)
            }
        }
    }
}

fun isCallScreeningRoleHeld(context: Context): Boolean {
    if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) return false
    val rm = context.getSystemService(RoleManager::class.java) ?: return false
    return rm.isRoleHeld(RoleManager.ROLE_CALL_SCREENING)
}
