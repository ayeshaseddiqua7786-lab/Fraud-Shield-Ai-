import React, { useState } from 'react';
import { MailWarning, AlertCircle } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

export default function ScanEmailPage() {
  const [subject, setSubject] = useState('');
  const [senderEmail, setSenderEmail] = useState('');
  const [body, setBody] = useState('');
  const [hasAttachments, setHasAttachments] = useState(false);
  const [attachmentNames, setAttachmentNames] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const names = attachmentNames
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean);
      const data = await api.analyzeEmail({
        subject,
        sender_email: senderEmail,
        body,
        has_attachments: hasAttachments || names.length > 0,
        attachment_names: names,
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
          <MailWarning className="w-6 h-6 text-sky-400" />
          Email Phishing & Fake Invoice Scanner
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Paste suspicious email text below. Note: Fraud Shield does not connect to or monitor your Gmail inbox automatically.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">Sender Email</label>
            <input
              type="text"
              value={senderEmail}
              onChange={(e) => setSenderEmail(e.target.value)}
              placeholder="e.g. support-alert@gmail.com"
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-200 mb-1.5">Email Subject</label>
            <input
              type="text"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              placeholder="e.g. URGENT: Account Suspended - Action Required"
              className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">Email Body *</label>
          <textarea
            rows={5}
            required
            value={body}
            onChange={(e) => setBody(e.target.value)}
            placeholder="Paste the email content here..."
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-3 text-sm text-white"
          />
        </div>

        <div className="flex flex-col sm:flex-row sm:items-center gap-4">
          <label className="inline-flex items-center gap-2 text-sm text-slate-200 cursor-pointer">
            <input
              type="checkbox"
              checked={hasAttachments}
              onChange={(e) => setHasAttachments(e.target.checked)}
              className="rounded border-slate-600 bg-slate-900"
            />
            Email includes file attachments
          </label>
          <input
            type="text"
            value={attachmentNames}
            onChange={(e) => setAttachmentNames(e.target.value)}
            placeholder="Attachment filenames (optional, e.g. invoice.html, warrant.zip)"
            className="flex-1 rounded-lg bg-slate-900 border border-slate-700 px-3 py-1.5 text-sm text-white"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={() => {
              setSenderEmail('sbi-kyc-notice@gmail.com');
              setSubject('FINAL WARNING: SBI KYC Expired');
              setBody(
                'Dear Customer, your SBI account will be suspended within 24 hours. Download the attached form or click https://sbi-kyc-online.xyz/login to enter your OTP and PAN details immediately.'
              );
              setHasAttachments(true);
              setAttachmentNames('kyc_form.html');
            }}
            className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs text-rose-300"
          >
            Sample: Fake Bank Phishing Email
          </button>

          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-lg bg-teal-500 hover:bg-teal-400 disabled:opacity-60 text-slate-950 font-semibold text-sm"
          >
            {loading ? 'Analyzing Email...' : 'Analyze Email'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      <AnalysisResultCard result={result} title="Email Phishing Assessment" />
    </div>
  );
}
