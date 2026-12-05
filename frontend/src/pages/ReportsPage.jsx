import React, { useEffect, useState } from 'react';
import { Flag, CheckCircle2, AlertCircle } from 'lucide-react';
import { api } from '../services/api';

export default function ReportsPage() {
  const [reports, setReports] = useState([]);
  const [phoneNumber, setPhoneNumber] = useState('');
  const [suspiciousUrl, setSuspiciousUrl] = useState('');
  const [claimedOrg, setClaimedOrg] = useState('');
  const [category, setCategory] = useState('digital_arrest');
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  const loadReports = () => {
    api
      .getReports()
      .then(setReports)
      .catch((err) => setError(err.message));
  };

  useEffect(() => {
    loadReports();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccessMsg('');
    setLoading(true);
    try {
      await api.createReport({
        phone_number: phoneNumber || null,
        suspicious_url: suspiciousUrl || null,
        claimed_organization: claimedOrg || null,
        category,
        description,
      });
      setSuccessMsg('Report saved. Phone Lookup will now reference this report honestly.');
      setPhoneNumber('');
      setSuspiciousUrl('');
      setClaimedOrg('');
      setDescription('');
      loadReports();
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
          <Flag className="w-6 h-6 text-rose-400" />
          Community Scam Reports
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Report suspicious caller numbers or phishing links. Only real user-submitted reports are stored and shown.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <h2 className="font-semibold text-white">Submit a Scam Report</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">
              Suspicious Phone Number
            </label>
            <input
              type="text"
              value={phoneNumber}
              onChange={(e) => setPhoneNumber(e.target.value)}
              placeholder="+91 ..."
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">
              Suspicious URL (Optional)
            </label>
            <input
              type="text"
              value={suspiciousUrl}
              onChange={(e) => setSuspiciousUrl(e.target.value)}
              placeholder="https://..."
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
              placeholder="e.g. Fake CBI, Fake Bank"
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">Category *</label>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3 py-2.5 text-sm text-white"
            >
              <option value="digital_arrest">Digital Arrest / Fake Police</option>
              <option value="banking_kyc">Bank KYC / OTP Scam</option>
              <option value="courier_parcel">Fake Courier / Customs</option>
              <option value="job_investment">Job / Investment Scam</option>
              <option value="phishing_url">Phishing Website</option>
              <option value="voice_impersonation">Voice / Relative Impersonation</option>
            </select>
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">
            What happened? (Do not include your real OTPs or passwords) *
          </label>
          <textarea
            rows={3}
            required
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe what the caller or message asked you to do..."
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
          />
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-lg bg-rose-500 hover:bg-rose-400 disabled:opacity-60 text-white font-semibold text-sm"
          >
            {loading ? 'Submitting...' : 'Submit Scam Report'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      {successMsg && (
        <div className="rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-4 text-sm text-emerald-200 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          {successMsg}
        </div>
      )}

      <div className="card-surface rounded-xl p-5">
        <h2 className="font-semibold text-white mb-4">Stored Reports ({reports.length})</h2>
        {reports.length === 0 ? (
          <p className="text-sm text-slate-400">
            No user scam reports submitted yet. Submitted reports appear here immediately.
          </p>
        ) : (
          <div className="space-y-3">
            {reports.map((rep) => (
              <div
                key={rep.id}
                className="bg-slate-900/70 border border-slate-800 rounded-lg p-4 text-sm"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="font-semibold text-white">
                    {rep.phone_number || rep.suspicious_url}
                  </div>
                  <span className="px-2.5 py-0.5 rounded bg-rose-500/15 text-rose-300 text-xs">
                    {rep.category.replace(/_/g, ' ')}
                  </span>
                </div>
                {rep.claimed_organization && (
                  <div className="text-xs text-amber-300 mt-1">
                    Claimed Organization: {rep.claimed_organization}
                  </div>
                )}
                <p className="text-slate-300 mt-2">{rep.description}</p>
                <div className="text-xs text-slate-500 mt-2">
                  Reported: {new Date(rep.created_at).toLocaleString()}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
