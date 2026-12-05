# Scoring Methodology, Evidence Separation & AI Limitations

## 1. Documented Deterministic Risk Scoring (0–100)
Every scan computes a transparent `scoring_breakdown` list where each matched indicator contributes documented points (capped at 100):
- **HIGH RISK (`score >= 60`)**
- **MEDIUM RISK (`30 <= score < 60`)**
- **LOW RISK (`score < 30`)**

### Key Rule Weights (`backend/app/services/scoring.py`)
- `DA_AUTHORITY_CLAIM` (+25): CBI, NCB, ED, Police, Supreme Court, Customs, RBI, TRAI, Digital Arrest claims.
- `DA_CRIMINAL_CASE_THREAT` (+30): Aadhaar misuse criminal case, money laundering, illegal parcel/drugs, Skype video interrogation.
- `DA_SECRECY_ISOLATION` (+25): "Do not tell your family", stay on video call, keep matter secret.
- `BANK_KYC_IMPERSONATION` (+28): Urgent KYC expiry, account/SIM/electricity blocking threats.
- `SENSITIVE_CREDENTIAL_REQUEST` (+35): Asking for OTP, PIN, CVV, password, MPIN, or AnyDesk/TeamViewer screen sharing.
- `FINANCIAL_PRESSURE_TRANSFER` (+30): Verification deposits, clearance fees, urgent QR/UPI payment demands.
- `COURIER_PARCEL_SCAM` (+28): Seized parcel, fake customs duty claims.
- `JOB_ADVANCE_FEE` (+35): Registration/training/processing fee demands, fake task income.
- `INVESTMENT_GUARANTEED_RETURN` (+30): Guaranteed daily ROI, double-money promises, VIP trading groups.
- `VOICE_EMERGENCY_IMPERSONATION` (+30): Urgent relative accident/arrest money transfer + "don't call back".
- `SUSPICIOUS_URL` (+20 to +35): Lookalike brand domains, high-risk TLDs, URL shorteners, raw IP hostnames, Punycode (`xn--`), `@` redirects, or sensitive query keys.

## 2. Gemini AI vs. Honest Heuristic Fallback
- When `GEMINI_API_KEY` is configured, `CentralAnalysisEngine` sends observed indicators + user input to Gemini (`gemini-2.5-flash` by default) with strict system instructions prohibiting fabricated evidence. Response returns `analysis_mode: "gemini_ai"` and `ai_available: true`.
- When `GEMINI_API_KEY` is missing or unreachable, text/URL/email/phone analysis runs deterministically and returns `analysis_mode: "heuristic_fallback"` and `ai_available: false`, with an explicit `uncertainty` note.
- Screenshot image vision (`/api/analyze/image`) and raw audio file analysis without transcript (`/api/analyze/audio`) return HTTP `503` when `GEMINI_API_KEY` is missing — never faked results.

## 3. Audio & Deepfake Uncertainty Boundary
Fraud Shield AI explicitly separates:
1. **Content-based scam suspicion** (evaluating what the caller asked for: money, secrecy, OTPs).
2. **Audio authenticity verification** (acoustic analysis of whether speech is synthetic).
3. **Confirmed deepfake detection** (forensic proof).

Without a dedicated acoustic deepfake forensics model, Fraud Shield AI **never claims a voice is definitively AI-cloned** and always advises calling the person back on their known saved number.
