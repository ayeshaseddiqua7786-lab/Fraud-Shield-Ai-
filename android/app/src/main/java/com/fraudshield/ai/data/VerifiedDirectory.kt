package com.fraudshield.ai.data

data class OfficialEntry(
    val name: String,
    val category: String,
    val website: String
)

object VerifiedDirectory {
    private val directory: Map<String, OfficialEntry> = mapOf(
        "1930" to OfficialEntry("National Cyber Crime Helpline", "Government Helpline", "https://cybercrime.gov.in"),
        "112" to OfficialEntry("Emergency Response Support System", "Government Emergency", "https://112.gov.in"),
        "100" to OfficialEntry("Police Emergency Helpline", "Government Emergency", "https://112.gov.in"),
        "14440" to OfficialEntry("RBI Financial Fraud Awareness Helpline", "Regulator", "https://rbi.org.in"),
        "1909" to OfficialEntry("TRAI DND / Telecom Helpline", "Telecom Regulator", "https://trai.gov.in"),
        "18001234" to OfficialEntry("State Bank of India (SBI) Toll-Free", "Bank", "https://sbi.co.in"),
        "18002100" to OfficialEntry("State Bank of India (SBI) Toll-Free", "Bank", "https://sbi.co.in"),
        "18001080" to OfficialEntry("ICICI Bank Customer Care", "Bank", "https://icicibank.com"),
        "18002026161" to OfficialEntry("HDFC Bank Customer Care", "Bank", "https://hdfcbank.com"),
        "18001035577" to OfficialEntry("Axis Bank Customer Care", "Bank", "https://axisbank.com"),
        "18002666868" to OfficialEntry("India Post Customer Care", "Courier / Postal", "https://indiapost.gov.in")
    )

    fun normalizePhone(raw: String?): String {
        if (raw.isNullOrBlank()) return ""
        var digits = raw.filter { it.isDigit() }
        if (digits.startsWith("00") && digits.length > 4) {
            digits = digits.substring(2)
        }
        if (digits.length == 10 && digits[0] in listOf('6', '7', '8', '9')) {
            return "91$digits"
        }
        if (digits.length == 11 && digits.startsWith("0") && digits[1] in listOf('6', '7', '8', '9')) {
            return "91${digits.substring(1)}"
        }
        return digits
    }

    fun lookup(rawPhone: String?): OfficialEntry? {
        if (rawPhone.isNullOrBlank()) return null
        val rawDigits = rawPhone.filter { it.isDigit() }
        return directory[rawDigits] ?: directory[normalizePhone(rawPhone)]
    }
}
