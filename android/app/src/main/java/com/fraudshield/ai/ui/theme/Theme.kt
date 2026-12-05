package com.fraudshield.ai.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val NavyBg = Color(0xFF060B16)
val CardSurface = Color(0xFF0C1527)
val ElevatedSurface = Color(0xFF101C34)
val TealAccent = Color(0xFF2DD4BF)
val SkyAccent = Color(0xFF38BDF8)
val RiskHigh = Color(0xFFF43F5E)
val RiskMedium = Color(0xFFF59E0B)
val RiskLow = Color(0xFF10B981)

private val FraudShieldColorScheme = darkColorScheme(
    primary = TealAccent,
    secondary = SkyAccent,
    background = NavyBg,
    surface = CardSurface,
    surfaceVariant = ElevatedSurface,
    onPrimary = Color(0xFF042F2E),
    onBackground = Color(0xFFF1F5F9),
    onSurface = Color(0xFFE2E8F0)
)

@Composable
fun FraudShieldTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = FraudShieldColorScheme,
        content = content
    )
}
