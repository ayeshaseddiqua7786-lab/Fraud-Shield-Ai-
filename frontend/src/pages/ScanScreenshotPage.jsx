import React, { useState } from 'react';
import { Image as ImageIcon, Upload, AlertCircle, Info } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

export default function ScanScreenshotPage() {
  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [context, setContext] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleFileChange = (e) => {
    const selected = e.target.files?.[0];
    if (!selected) return;
    setFile(selected);
    setPreviewUrl(URL.createObjectURL(selected));
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a PNG, JPEG, or WEBP screenshot first.');
      return;
    }
    setError('');
    setLoading(true);
    try {
      const data = await api.analyzeImage(file, context);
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
          <ImageIcon className="w-6 h-6 text-teal-400" />
          Screenshot Scam Analysis
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Upload a screenshot of a WhatsApp chat, SMS, fake police warrant, UPI payment request, or email (PNG/JPEG/WEBP, max 10 MB).
        </p>
      </div>

      <div className="rounded-xl border border-sky-500/25 bg-sky-950/20 px-4 py-3 text-xs text-sky-200 flex items-center gap-2">
        <Info className="w-4 h-4 shrink-0" />
        Screenshot vision inspection requires <code>GEMINI_API_KEY</code> on the backend. If not configured, the API returns an honest error instead of faking OCR results.
      </div>

      <form onSubmit={handleSubmit} className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <label className="block border-2 border-dashed border-slate-700 hover:border-teal-500/50 rounded-xl p-6 text-center cursor-pointer transition-colors">
          <Upload className="w-8 h-8 text-slate-400 mx-auto mb-2" />
          <div className="text-sm font-medium text-slate-200">
            {file ? file.name : 'Click to upload screenshot (PNG, JPG, WEBP)'}
          </div>
          <div className="text-xs text-slate-400 mt-1">Only upload screenshots you are authorized to check.</div>
          <input
            type="file"
            accept="image/png,image/jpeg,image/webp"
            onChange={handleFileChange}
            className="hidden"
          />
        </label>

        {previewUrl && (
          <div className="bg-slate-900/70 border border-slate-800 rounded-lg p-3">
            <img
              src={previewUrl}
              alt="Uploaded screenshot preview"
              className="max-h-64 rounded mx-auto object-contain"
            />
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">
            Additional Context (Optional)
          </label>
          <input
            type="text"
            value={context}
            onChange={(e) => setContext(e.target.value)}
            placeholder="e.g. Sent by someone claiming to be an HR manager or courier agent"
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
          />
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-lg bg-teal-500 hover:bg-teal-400 disabled:opacity-60 text-slate-950 font-semibold text-sm"
          >
            {loading ? 'Analyzing Screenshot...' : 'Analyze Screenshot'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      <AnalysisResultCard result={result} title="Screenshot Scam Assessment" />
    </div>
  );
}
