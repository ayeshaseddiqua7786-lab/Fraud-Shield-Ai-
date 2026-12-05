package com.fraudshield.ai.data

import android.content.Context
import org.json.JSONArray
import org.json.JSONObject

/**
 * Stores user settings and call screening warning logs locally on-device using SharedPreferences.
 */
class FraudShieldPrefs(context: Context) {
    private val prefs = context.getSharedPreferences("fraud_shield_prefs", Context.MODE_PRIVATE)

    var backendBaseUrl: String
        get() = prefs.getString("backend_url", "http://10.0.2.2:8000") ?: "http://10.0.2.2:8000"
        set(value) = prefs.edit().putString("backend_url", value.trim().trimEnd('/')).apply()

    // Disabled by default per Call Protection Rules (never reject calls without explicit user consent)
    var autoRejectConfirmedHighRisk: Boolean
        get() = prefs.getBoolean("auto_reject_high_risk", false)
        set(value) = prefs.edit().putBoolean("auto_reject_high_risk", value).apply()

    var notifyOnUnknownCallers: Boolean
        get() = prefs.getBoolean("notify_unknown_callers", true)
        set(value) = prefs.edit().putBoolean("notify_unknown_callers", value).apply()

    fun addReportedNumber(rawPhone: String) {
        val norm = VerifiedDirectory.normalizePhone(rawPhone)
        if (norm.isBlank()) return
        val existing = getReportedNumbersMap().toMutableMap()
        existing[norm] = (existing[norm] ?: 0) + 1
        val obj = JSONObject()
        existing.forEach { (k, v) -> obj.put(k, v) }
        prefs.edit().putString("reported_numbers", obj.toString()).apply()
    }

    fun getReportCount(rawPhone: String): Int {
        val norm = VerifiedDirectory.normalizePhone(rawPhone)
        if (norm.isBlank()) return 0
        return getReportedNumbersMap()[norm] ?: 0
    }

    private fun getReportedNumbersMap(): Map<String, Int> {
        val raw = prefs.getString("reported_numbers", "{}") ?: "{}"
        val obj = JSONObject(raw)
        val out = mutableMapOf<String, Int>()
        val keys = obj.keys()
        while (keys.hasNext()) {
            val k = keys.next()
            out[k] = obj.optInt(k, 0)
        }
        return out
    }

    fun saveCallWarning(info: CallerScreeningInfo) {
        val list = getCallWarnings().toMutableList()
        list.add(0, info)
        val capped = list.take(30)
        val arr = JSONArray()
        capped.forEach { item ->
            arr.put(
                JSONObject().apply {
                    put("id", item.id)
                    put("phoneNumber", item.phoneNumber)
                    put("isSavedContact", item.isSavedContact)
                    put("savedContactName", item.savedContactName ?: "")
                    put("verifiedCallerName", item.verifiedCallerName)
                    put("verifiedOrganization", item.verifiedOrganization)
                    put("identityStatus", item.identityStatus.name)
                    put("reputation", item.reputation)
                    put("communityReportCount", item.communityReportCount)
                    put("riskLevel", item.riskLevel.name)
                    put("riskScore", item.riskScore)
                    put("reasons", JSONArray(item.reasons))
                    put("recommendation", item.recommendation)
                    put("timestampMillis", item.timestampMillis)
                    put("isSimulated", item.isSimulated)
                }
            )
        }
        prefs.edit().putString("call_warnings", arr.toString()).apply()
    }

    fun getCallWarnings(): List<CallerScreeningInfo> {
        val raw = prefs.getString("call_warnings", "[]") ?: "[]"
        val arr = JSONArray(raw)
        val list = mutableListOf<CallerScreeningInfo>()
        for (i in 0 until arr.length()) {
            val obj = arr.getJSONObject(i)
            val reasonsArr = obj.optJSONArray("reasons") ?: JSONArray()
            val reasons = List(reasonsArr.length()) { idx -> reasonsArr.getString(idx) }
            list.add(
                CallerScreeningInfo(
                    id = obj.optString("id"),
                    phoneNumber = obj.optString("phoneNumber"),
                    isSavedContact = obj.optBoolean("isSavedContact"),
                    savedContactName = obj.optString("savedContactName").takeIf { it.isNotBlank() },
                    verifiedCallerName = obj.optString("verifiedCallerName", "Unknown"),
                    verifiedOrganization = obj.optString("verifiedOrganization", "Not verified"),
                    identityStatus = runCatching {
                        IdentityStatus.valueOf(obj.optString("identityStatus", "UNKNOWN"))
                    }.getOrDefault(IdentityStatus.UNKNOWN),
                    reputation = obj.optString("reputation", "No scam reports recorded"),
                    communityReportCount = obj.optInt("communityReportCount", 0),
                    riskLevel = runCatching {
                        RiskLevel.valueOf(obj.optString("riskLevel", "LOW"))
                    }.getOrDefault(RiskLevel.LOW),
                    riskScore = obj.optInt("riskScore", 0),
                    reasons = reasons,
                    recommendation = obj.optString("recommendation"),
                    timestampMillis = obj.optLong("timestampMillis", 0L),
                    isSimulated = obj.optBoolean("isSimulated", false)
                )
            )
        }
        return list
    }
}
