# Android Call Protection Setup & Platform Limitations

## 1. How to Build and Install
1. Open **Android Studio** and choose **Open** -> select `fraud-shield-ai/android`.
2. Let Gradle sync dependencies (Android Gradle Plugin 8.7.2, Kotlin 2.0.21, Jetpack Compose BOM `2024.11.00`).
3. Connect a **physical Android phone** via USB debugging (or build a debug APK via **Build -> Build Bundle(s) / APK(s) -> Build APK(s)** and install via `adb install app-debug.apk`).
4. Note: Real incoming telecom calls cannot be received on most emulators without telecom simulation; physical device testing is required for live PSTN/cellular CallScreeningService verification.

## 2. Permissions & Role Setup Flow
When launching the app for the first time:
1. **Default Call Screening Role (`RoleManager.ROLE_CALL_SCREENING`)**:
   - Required on **Android 10+ (API 29+)** so the OS invokes `FraudCallScreeningService.onScreenCall(callDetails)` when an incoming call arrives.
2. **Read Contacts (`READ_CONTACTS`) — Optional, Local Only**:
   - Used locally via `ContactsContract.PhoneLookup` solely to display *"Saved in contacts"* vs *"Not saved in contacts"*.
   - Contacts are **never** uploaded to the backend.
3. **Post Notifications (`POST_NOTIFICATIONS`)**:
   - Required on **Android 13+ (API 33+)** to display incoming call safety warning notifications.

## 3. Android Version Behavior Matrix
| Android Version | CallScreeningService Behavior | Limitations / Notes |
|---|---|---|
| Android 13–15 (API 33–35) | Full `CallScreeningService` + `RoleManager` + high-priority notification warnings | Must grant `POST_NOTIFICATIONS` at runtime; some OEM battery savers may delay background work unless exempted. |
| Android 10–12 (API 29–32) | Full `CallScreeningService` + `RoleManager` | Notifications work without runtime notification prompt; OEM autostart settings may still apply (MIUI/ColorOS). |
| Android 8.0–9.0 (API 26–28) | `CallScreeningService` existed primarily for system/default dialer apps | `RoleManager.ROLE_CALL_SCREENING` is unavailable below API 29; incoming call screening may not trigger for third-party apps. |

## 4. SMS & Messaging Policy Compliance
- Fraud Shield AI does **not** request broad background `READ_SMS` permissions that violate Google Play's default-SMS-handler policy.
- Instead, WhatsApp, SMS, and Telegram messages are supported via **Android Share Sheet (`ACTION_SEND` -> Share to Fraud Shield AI)** and the in-app **Message & Link Scanner**.

## 5. Strict Call Protection Rules Implemented in Code
- An unsaved number is **never** automatically labelled a scam (`LocalRiskEngine.evaluateIncomingCall`).
- Unknown callers are labelled `UNKNOWN` / `Not verified` — caller names and organizations are never invented.
- Auto-rejecting calls is **OFF by default** and only triggers if the user explicitly opts in AND confirmed scam reports exist.
- No secret call recording or private conversation capture is performed.
