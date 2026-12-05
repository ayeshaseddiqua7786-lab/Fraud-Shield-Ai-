package com.fraudshield.ai

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.material3.Surface
import androidx.compose.runtime.*
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.fraudshield.ai.data.MessageScanResult
import com.fraudshield.ai.ui.screens.*
import com.fraudshield.ai.ui.theme.FraudShieldTheme
import com.fraudshield.ai.ui.theme.NavyBg

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val sharedText = extractSharedText(intent)
        val openWarnings = intent?.getStringExtra("navigate_to") == "warnings"

        setContent {
            FraudShieldTheme {
                Surface(color = NavyBg) {
                    val navController = rememberNavController()
                    var latestScanResult by remember { mutableStateOf<MessageScanResult?>(null) }

                    val startRoute = when {
                        sharedText != null -> "share_scan"
                        openWarnings -> "warnings"
                        else -> "welcome"
                    }

                    NavHost(navController = navController, startDestination = startRoute) {
                        composable("welcome") {
                            WelcomeScreen(onGetStarted = { navController.navigate("permissions") })
                        }
                        composable("permissions") {
                            PermissionSetupScreen(onContinueHome = {
                                navController.navigate("home") {
                                    popUpTo("welcome") { inclusive = true }
                                }
                            })
                        }
                        composable("home") {
                            HomeScreen(onNavigate = { route -> navController.navigate(route) })
                        }
                        composable("call_settings") {
                            CallProtectionSettingsScreen(onBack = { navController.popBackStack() })
                        }
                        composable("warnings") {
                            RecentCallWarningsScreen(onBack = { navController.navigate("home") })
                        }
                        composable("scanner") {
                            MessageScannerScreen(
                                onScanComplete = { result ->
                                    latestScanResult = result
                                    navController.navigate("results")
                                },
                                onBack = { navController.popBackStack() }
                            )
                        }
                        composable("share_scan") {
                            ShareToScanScreen(
                                sharedText = sharedText.orEmpty(),
                                onResultReady = { result ->
                                    latestScanResult = result
                                    navController.navigate("results")
                                },
                                onCancel = { navController.navigate("home") }
                            )
                        }
                        composable("results") {
                            val res = latestScanResult
                            if (res != null) {
                                ScanResultsScreen(
                                    result = res,
                                    onBackHome = { navController.navigate("home") }
                                )
                            } else {
                                HomeScreen(onNavigate = { route -> navController.navigate(route) })
                            }
                        }
                        composable("tips") {
                            SafetyTipsScreen(onBack = { navController.popBackStack() })
                        }
                    }
                }
            }
        }
    }

    private fun extractSharedText(intent: Intent?): String? {
        if (intent?.action == Intent.ACTION_SEND && intent.type == "text/plain") {
            return intent.getStringExtra(Intent.EXTRA_TEXT)?.takeIf { it.isNotBlank() }
        }
        return null
    }
}
