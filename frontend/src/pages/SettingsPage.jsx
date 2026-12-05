import React, { useEffect, useState } from 'react';
import { Settings, Smartphone, ShieldCheck, Lock, AlertTriangle } from 'lucide-react';
import { api } from '../services/api';

export default function SettingsPage() {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    api
      .getHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: 'unreachable' }));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
          <Settings className="w-6 h-6 text-teal-400" />
          Settings, Privacy & Android Call Screening Setup
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Transparent system status, privacy commitments, and Android device setup guide.
        </p>
      </div>

      {/* Backend & AI Status */}
      <div className="card-surface rounded-xl p-5 sm:p-6 space-y-3">
        <h2 className="font-semibold text-white flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-teal-400" />
          Backend & Gemini AI Status
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-sm">
          <div className="bg-slate-900/80 border border-slate-800 rounded-lg p-3.5">
            <div className="text-xs text-slate-400">API Health</div>
            <div className="font-semibold text-white mt-1">
              {health?.status === 'ok' ? 'Connected (OK)' : 'Unreachable'}
            </div>
          </div>
          <div className="bg-slate-900/80 border border-slate-800 rounded-lg p-3.5">
            <div className="text-xs text-slate-400">Gemini API Key</div>
            <div className="font-semibold text-white mt-1">
              {health?.gemini_configured ? 'Configured' : 'Not Set (Heuristic Fallback)'}
            </div>
          </div>
          <div className="bg-slate-900/80 border border-slate-800 rounded-lg p-3.5">
            <div className="text-xs text-slate-400">Active Model</div>
            <div className="font-semibold text-white mt-1">
              {health?.gemini_model || 'Rule-based fallback'}
            </div>
          </div>
        </div>
        {health && !health.gemini_configured && (
          <p className="text-xs text-amber-300">
            To enable Gemini AI & screenshot/audio analysis, add <code>GEMINI_API_KEY</code> to{' '}
            <code>fraud-shield-ai/.env</code> and restart the FastAPI backend.
          </p>
        )}
      </div>

      {/* Privacy & Minimum Permissions */}
      <div className="card-surface rounded-xl p-5 sm:p-6 space-y-3">
        <h2 className="font-semibold text-white flex items-center gap-2">
          <Lock className="w-5 h-5 text-sky-400" />
          Privacy & Minimum Necessary Permissions
        </h2>
        <ul className="space-y-2 text-sm text-slate-300">
          <li>• Contacts are checked ONLY locally on-device if you grant Read Contacts permission — your address book is never bulk-uploaded to the backend.</li>
          <li>• Fraud Shield never secretly records phone calls, reads private WhatsApp chats, or accesses Gmail automatically.</li>
          <li>• Never enter real OTPs, PINs, CVVs, or banking passwords into any scanner form.</li>
          <li>• Uploaded screenshots and audio clips are validated for size (max 10 MB) and file type before processing.</li>
        </ul>
      </div>

      {/* Android CallScreeningService Setup */}
      <div className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <h2 className="font-semibold text-white flex items-center gap-2">
          <Smartphone className="w-5 h-5 text-teal-400" />
          Android Incoming Call Protection Setup (CallScreeningService)
        </h2>
        <ol className="list-decimal list-inside space-y-2 text-sm text-slate-300">
          <li>Open the <strong>fraud-shield-ai/android</strong> project in Android Studio and install it onto a physical Android device (Android 10+ / API 29+ recommended).</li>
          <li>Complete the in-app Welcome & Permission Setup screens.</li>
          <li>Grant <strong>Default Call Screening App</strong> role via Android’s <code>RoleManager.ROLE_CALL_SCREENING</code> prompt.</li>
          <li>Optionally grant <strong>Read Contacts</strong> permission so saved family/friend numbers can be recognized locally.</li>
          <li>Grant <strong>Post Notifications</strong> permission (required on Android 13+ / API 33+) so incoming call safety alerts are visible immediately.</li>
        </ol>

        <div className="rounded-lg border border-amber-500/30 bg-amber-950/20 p-4 text-xs sm:text-sm text-amber-200 flex items-start gap-2.5">
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
          <div>
            <strong>Platform & Device Limitations:</strong> Real telecom incoming call screening via{' '}
            <code>CallScreeningService</code> requires a physical Android phone with SIM/telephony service and user-approved Call Screening role. Some OEM skins (MIUI, ColorOS, FunTouchOS) require enabling autostart/background notifications in device settings. Automatic call rejection is disabled by default so you stay in control.
          </div>
        </div>
      </div>
    </div>
  );
}
