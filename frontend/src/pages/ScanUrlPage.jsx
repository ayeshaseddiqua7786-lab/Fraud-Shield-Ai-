import React, { useState } from 'react';
import { Link2, AlertCircle, Shield } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

export default function ScanUrlPage() {
  const [url, setUrl] = useState('');
  const [context, setContext] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await api.analyzeUrl({ url, context: context || null });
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
          <Link2 className="w-6 h-6 text-amber-400" />
          Website & URL Safety Check
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Inspects lookalike domains, shorteners, IP URLs, and phishing parameters statically.
          Fraud Shield NEVER visits or opens suspicious links.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">Website URL *</label>
          <input
            type="text"
            required
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="e.g. https://sbi-kyc-update.xyz/verify"
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-teal-400"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">
            Where did you receive this link? (Optional)
          </label>
          <input
            type="text"
            value={context}
            onChange={(e) => setContext(e.target.value)}
            placeholder="e.g. Received via SMS claiming bank account will be blocked"
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap gap-2 text-xs">
            <button
              type="button"
              onClick={() => {
                setUrl('https://hdfc-secure-kyc-update.xyz/login?redirect=upi&otp=1');
                setContext('Received in SMS claiming KYC expired');
              }}
              className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-rose-300"
            >
              Sample: Lookalike Bank Phishing
            </button>
            <button
              type="button"
              onClick={() => {
                setUrl('https://bit.ly/3xClaimPrize');
                setContext('WhatsApp lottery reward link');
              }}
              className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-amber-300"
            >
              Sample: URL Shortener
            </button>
            <button
              type="button"
              onClick={() => {
                setUrl('https://cybercrime.gov.in');
                setContext('Official Indian cybercrime portal');
              }}
              className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-emerald-300"
            >
              Sample: Official Govt Domain
            </button>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-lg bg-teal-500 hover:bg-teal-400 disabled:opacity-60 text-slate-950 font-semibold text-sm"
          >
            {loading ? 'Inspecting URL...' : 'Inspect URL Safely'}
          </button>
        </div>
      </form>

      <div className="rounded-xl border border-sky-500/25 bg-sky-950/20 px-4 py-3 text-xs text-sky-200 flex items-center gap-2">
        <Shield className="w-4 h-4 shrink-0" />
        Reminder: A padlock or "HTTPS" only means the connection is encrypted — scammers also use HTTPS on fake lookalike websites.
      </div>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      <AnalysisResultCard result={result} title="Static URL Analysis" />
    </div>
  );
}
