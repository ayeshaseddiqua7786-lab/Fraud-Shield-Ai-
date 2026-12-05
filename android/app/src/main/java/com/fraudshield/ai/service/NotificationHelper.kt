package com.fraudshield.ai.service

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.fraudshield.ai.MainActivity
import com.fraudshield.ai.R
import com.fraudshield.ai.data.CallerScreeningInfo
import com.fraudshield.ai.data.RiskLevel

object NotificationHelper {
    private const val CHANNEL_ID = "fraud_shield_call_warnings"
    private const val CHANNEL_NAME = "Incoming Call Safety Alerts"

    fun ensureChannel(context: Context) {
        val manager = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (manager.getNotificationChannel(CHANNEL_ID) == null) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                CHANNEL_NAME,
                NotificationManager.IMPORTANCE_HIGH
            ).apply {
                description = "Shows caller identity verification and scam warnings during incoming calls."
            }
            manager.createNotificationChannel(channel)
        }
    }

    fun showIncomingCallAlert(context: Context, info: CallerScreeningInfo) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            val hasPermission = ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.POST_NOTIFICATIONS
            ) == PackageManager.PERMISSION_GRANTED
            if (!hasPermission) return
        }

        ensureChannel(context)

        val openIntent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra("navigate_to", "warnings")
        }
        val pendingIntent = PendingIntent.getActivity(
            context,
            info.id.hashCode(),
            openIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val title = when (info.riskLevel) {
            RiskLevel.HIGH -> "HIGH SCAM RISK: ${info.phoneNumber}"
            RiskLevel.MEDIUM -> "SUSPICIOUS CALLER: ${info.phoneNumber}"
            RiskLevel.LOW -> "Incoming Call (${info.identityStatus.name}): ${info.phoneNumber}"
        }

        val contactLabel = if (info.isSavedContact) "Saved in contacts" else "Not saved in contacts"
        val bigText = buildString {
            appendLine("Caller: ${info.phoneNumber}")
            appendLine("Contact: $contactLabel")
            appendLine("Identity: ${info.verifiedCallerName} | Org: ${info.verifiedOrganization}")
            appendLine("Reputation: ${info.reputation}")
            appendLine("Advice: ${info.recommendation}")
        }

        val notification = NotificationCompat.Builder(context, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_shield_logo)
            .setContentTitle(title)
            .setContentText("${info.verifiedOrganization} • ${info.recommendation}")
            .setStyle(NotificationCompat.BigTextStyle().bigText(bigText))
            .setPriority(NotificationCompat.PRIORITY_HIGH)
            .setCategory(NotificationCompat.CATEGORY_CALL)
            .setAutoCancel(true)
            .setContentIntent(pendingIntent)
            .build()

        NotificationManagerCompat.from(context).notify(info.id.hashCode(), notification)
    }
}
