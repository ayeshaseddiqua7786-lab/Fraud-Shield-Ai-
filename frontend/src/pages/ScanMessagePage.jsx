import React, { useState } from 'react';
import { MessageSquareWarning, AlertCircle } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

const SAMPLE_PROMPTS = [
  {
    label: 'Digital Arrest (Fake CBI)',
    source: 'call_transcript',
    org: 'CBI',
    text: 'Your Aadhaar has been linked to a criminal case. A CBI officer will contact you on Skype. Do not tell your family. Cooperate immediately and transfer Rs 50,000 for verification.',
  },
  {
    label: 'Bank KYC SMS',
    source: 'sms',
    org: 'SBI',
    text: 'Your bank account will be blocked today. Update KYC immediately using http://sbi-kyc-update.xyz/verify and confirm your OTP.',
  },
  {
    label: 'Fake Courier Customs',
    source: 'sms',
    org: 'India Post',
    text: 'Your parcel is held at customs due to unpaid customs duty. Pay Rs 199 at https://indiapost-track.top/pay or it will be seized.',
  },
  {
    label: 'Safe Normal Message',
    source: 'whatsapp',
    org: '',
    text: 'Hey! Are we still meeting at the library at 4 PM for project work?',
  },
];

export default function ScanMessagePage() {
  const [text, setText] = useState('');
  const [source, setSource] = useState('whatsapp');
  const [senderNumber, setSenderNumber] = useState('');
  const [claimedOrg, setClaimedOrg] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await api.analyzeMessage({
        text,
        source,
        sender_number: senderNumber || null,
        claimed_organization: claimedOrg || null,
      });
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
          <MessageSquareWarning className="w-6 h-6 text-teal-400" />
          Scan Suspicious Message, SMS, or Call Transcript
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Paste any SMS, WhatsApp forward, job offer, investment pitch, or what a caller told you.
          Never type your real OTPs, PINs, or passwords here.
        </p>
      </div>

      <form onSubmit={handleAnalyze} className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">Message Source</label>
            <select
              value={source}
              onChange={(e) => setSource(e.target.value)}
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2.5 text-sm text-white"
            >
              <option value="whatsapp">WhatsApp / Chat</option>
              <option value="sms">SMS</option>
              <option value="call_transcript">Call Notes / Transcript</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">
              Sender Number (Optional)
            </label>
            <input
              type="text"
              value={senderNumber}
              onChange={(e) => setSenderNumber(e.target.value)}
              placeholder="+91 ..."
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">
              Claimed Organization (Optional)
            </label>
            <input
              type="text"
              value={claimedOrg}
              onChange={(e) => setClaimedOrg(e.target.value)}
              placeholder="e.g. CBI, HDFC, Courier"
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">
            Message or Caller Statement *
          </label>
          <textarea
            rows={5}
            required
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste the suspicious SMS, WhatsApp message, or what the caller said..."
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-3 text-sm text-white focus:outline-none focus:border-teal-400"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap gap-2">
            {SAMPLE_PROMPTS.map((sample) => (
              <button
                key={sample.label}
                type="button"
                onClick={() => {
                  setText(sample.text);
                  setSource(sample.source);
                  setClaimedOrg(sample.org);
                }}
                className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs text-slate-300"
              >
                Sample: {sample.label}
              </button>
            ))}
          </div>
          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-lg bg-teal-500 hover:bg-teal-400 disabled:opacity-60 text-slate-950 font-semibold text-sm"
          >
            {loading ? 'Analyzing...' : 'Analyze Message'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      <AnalysisResultCard result={result} title="Message Scam Analysis" />
    </div>
  );
}
