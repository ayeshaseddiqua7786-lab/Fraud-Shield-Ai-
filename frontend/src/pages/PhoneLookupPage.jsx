import React, { useState } from 'react';
import { PhoneCall, ShieldAlert, ShieldCheck, UserCheck, Building2, AlertCircle } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

export default function PhoneLookupPage() {
  const [phoneNumber, setPhoneNumber] = useState('');
  const [isSavedContact, setIsSavedContact] = useState(false);
  const [savedContactName, setSavedContactName] = useState('');
  const [claimedOrg, setClaimedOrg] = useState('');
  const [callNotes, setCallNotes] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await api.analyzePhone({
        phone_number: phoneNumber,
        is_saved_contact: isSavedContact,
        saved_contact_name: isSavedContact ? savedContactName : null,
        claimed_organization: claimedOrg || null,
        call_notes: callNotes || null,
      });
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const meta = result?.metadata || {};

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
          <PhoneCall className="w-6 h-6 text-sky-400" />
          Caller Identity & Phone Number Lookup
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Checks verified public Indian helplines, saved contact status, and user-submitted scam reports.
          An unsaved number is never automatically labelled a scam.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">
              Incoming Phone Number *
            </label>
            <input
              type="text"
              required
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              placeholder="e.g. +91 98765 43210 or 1930"
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-teal-400"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">
              What organization did the caller claim? (Optional)
            </label>
            <input
              type="text"
              value={claimedOrg}
              onChange={(e) => setClaimedOrg(e.target.value)}
              placeholder="e.g. CBI, SBI Bank, TRAI, Blue Dart"
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-teal-400"
            />
          </div>
        </div>

        <div className="flex flex-col sm:flex-row sm:items-center gap-4 pt-1">
          <label className="inline-flex items-center gap-2 text-sm text-slate-200 cursor-pointer">
            <input
              type="checkbox"
              checked={isSavedContact}
              onChange={(e) => setIsSavedContact(e.target.checked)}
              className="rounded border-slate-600 bg-slate-900 text-teal-500"
            />
            This number is saved in my phone contacts
          </label>

          {isSavedContact && (
            <input
              type="text"
              value={savedContactName}
              onChange={(e) => setSavedContactName(e.target.value)}
              placeholder="Saved contact label (optional)"
              className="flex-1 rounded-lg bg-slate-900 border border-slate-700 px-3 py-1.5 text-sm text-white"
            />
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">
            What did the caller say? (Optional)
          </label>
          <textarea
            rows={3}
            value={callNotes}
            onChange={(e) => setCallNotes(e.target.value)}
            placeholder="e.g. Said my Aadhaar is linked to a parcel with drugs and asked me not to tell my family..."
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-teal-400"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap gap-2 text-xs">
            <button
              type="button"
              onClick={() => {
                setPhoneNumber('1930');
                setIsSavedContact(false);
                setClaimedOrg('Cyber Crime Helpline');
                setCallNotes('');
              }}
              className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300"
            >
              Try Official Helpline (1930)
            </button>
            <button
              type="button"
              onClick={() => {
                setPhoneNumber('+91 91234 56789');
                setIsSavedContact(false);
                setClaimedOrg('');
                setCallNotes('');
              }}
              className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300"
            >
              Try Unknown Harmless Number
            </button>
            <button
              type="button"
              onClick={() => {
                setPhoneNumber('+91 90000 11111');
                setIsSavedContact(false);
                setClaimedOrg('CBI');
                setCallNotes('Your Aadhaar is linked to a criminal case. Stay on Skype video call and do not tell your family.');
              }}
              className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-rose-300"
            >
              Try Fake CBI Claim
            </button>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-lg bg-teal-500 hover:bg-teal-400 disabled:opacity-60 text-slate-950 font-semibold text-sm"
          >
            {loading ? 'Checking Caller...' : 'Verify Caller'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      {/* Structured Caller Information Screen */}
      {result && (
        <div className="card-elevated rounded-xl p-5 sm:p-6">
          <div className="text-xs uppercase tracking-wider text-teal-400 font-semibold mb-4">
            Caller Information Screen
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
            <div className="bg-slate-900/70 border border-slate-800 rounded-lg p-3.5">
              <div className="text-xs text-slate-400">Incoming Phone Number</div>
              <div className="font-semibold text-white mt-1">{meta.phone_number}</div>
            </div>
            <div className="bg-slate-900/70 border border-slate-800 rounded-lg p-3.5">
              <div className="text-xs text-slate-400 flex items-center gap-1">
                <UserCheck className="w-3.5 h-3.5" /> Contact Status
              </div>
              <div className="font-semibold text-white mt-1">{meta.contact_status}</div>
            </div>
            <div className="bg-slate-900/70 border border-slate-800 rounded-lg p-3.5">
              <div className="text-xs text-slate-400">Verified Caller Name</div>
              <div className="font-semibold text-white mt-1">{meta.verified_caller_name || 'Unknown'}</div>
            </div>
            <div className="bg-slate-900/70 border border-slate-800 rounded-lg p-3.5">
              <div className="text-xs text-slate-400 flex items-center gap-1">
                <Building2 className="w-3.5 h-3.5" /> Verified Organization
              </div>
              <div className="font-semibold text-white mt-1">
                {meta.verified_organization || 'Not verified'}
              </div>
            </div>
            <div className="bg-slate-900/70 border border-slate-800 rounded-lg p-3.5">
              <div className="text-xs text-slate-400">Number Reputation</div>
              <div className="font-semibold text-white mt-1">{meta.reputation}</div>
            </div>
            <div className="bg-slate-900/70 border border-slate-800 rounded-lg p-3.5">
              <div className="text-xs text-slate-400">Community Scam Reports</div>
              <div className="font-semibold text-white mt-1">
                {meta.community_report_count || 0} report(s)
              </div>
            </div>
          </div>

          <AnalysisResultCard result={result} title="Caller Risk Evaluation" />
        </div>
      )}
    </div>
  );
}
