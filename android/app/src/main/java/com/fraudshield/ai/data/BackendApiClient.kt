package com.fraudshield.ai.data

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL

object BackendApiClient {

    suspend fun analyzeMessage(baseUrl: String, text: String, source: String = "android_share"): MessageScanResult =
        withContext(Dispatchers.IO) {
            val endpoint = URL("$baseUrl/api/analyze/message")
            val conn = (endpoint.openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 5000
                readTimeout = 10000
                doOutput = true
                setRequestProperty("Content-Type", "application/json")
            }

            try {
                val payload = JSONObject().apply {
                    put("text", text)
                    put("source", source)
                }
                OutputStreamWriter(conn.outputStream).use { it.write(payload.toString()) }

                val stream = if (conn.responseCode in 200..299) conn.inputStream else conn.errorStream
                val body = BufferedReader(InputStreamReader(stream)).use { it.readText() }
                if (conn.responseCode !in 200..299) {
                    throw RuntimeException("Backend returned HTTP ${conn.responseCode}: $body")
                }

                val json = JSONObject(body)
                fun toList(key: String): List<String> {
                    val arr = json.optJSONArray(key) ?: return emptyList()
                    return List(arr.length()) { idx -> arr.getString(idx) }
                }

                MessageScanResult(
                    riskLevel = RiskLevel.valueOf(json.optString("risk_level", "MEDIUM")),
                    riskScore = json.optInt("risk_score", 0),
                    category = json.optString("category", "general_scam"),
                    summary = json.optString("summary", ""),
                    redFlags = toList("red_flags"),
                    evidence = toList("evidence"),
                    recommendedActions = toList("recommended_actions"),
                    uncertainty = json.optString("uncertainty", ""),
                    analysisMode = json.optString("analysis_mode", "heuristic_fallback")
                )
            } finally {
                conn.disconnect()
            }
        }

    suspend fun lookupPhoneReports(baseUrl: String, phoneNumber: String, isSaved: Boolean): Int? =
        withContext(Dispatchers.IO) {
            val endpoint = URL("$baseUrl/api/analyze/phone")
            val conn = (endpoint.openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 1500
                readTimeout = 2000
                doOutput = true
                setRequestProperty("Content-Type", "application/json")
            }
            try {
                val payload = JSONObject().apply {
                    put("phone_number", phoneNumber)
                    put("is_saved_contact", isSaved)
                }
                OutputStreamWriter(conn.outputStream).use { it.write(payload.toString()) }
                if (conn.responseCode !in 200..299) return@withContext null
                val body = BufferedReader(InputStreamReader(conn.inputStream)).use { it.readText() }
                val meta = JSONObject(body).optJSONObject("metadata") ?: return@withContext null
                meta.optInt("community_report_count", 0)
            } catch (_: Exception) {
                null
            } finally {
                conn.disconnect()
            }
        }
}
