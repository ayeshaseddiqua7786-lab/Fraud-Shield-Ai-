import React, { useState } from 'react';
import { Mic, Upload, AlertCircle, ShieldAlert } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

export default function ScanAudioPage() {
  const [file, setFile] = useState(null);
  const [transcript, setTranscript] = useState('');
  const [context, setContext] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await api.analyzeAudio({ file, transcript, context });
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
          <Mic className="w-6 h-6 text-sky-400" />
          Audio & AI Voice Scam Analysis
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Analyze a suspicious voice note, authorized call recording, or transcript of what the caller said.
        </p>
      </div>

      {/* Explicit Deepfake Honesty Notice */}
      <div className="rounded-xl border border-amber-500/30 bg-amber-950/20 p-4 text-xs sm:text-sm text-amber-200 space-y-1.5">
        <div className="font-semibold flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 shrink-0" />
          Understanding Audio Scam Check vs. Deepfake Detection
        </div>
        <p>
          • <strong>Content-based scam suspicion:</strong> Checks what is being asked (emergency money, secrecy, OTPs, threats).
        </p>
        <p>
          • <strong>Audio authenticity / Confirmed deepfake detection:</strong> Requires dedicated acoustic forensics and is{' '}
          <strong>NOT claimed or guaranteed here</strong>. Never assume a voice is real or AI-cloned from a transcript alone — always call your relative back on their known saved number.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface rounded-xl p-5 sm:p-6 space-y-4">
        <label className="block border-2 border-dashed border-slate-700 hover:border-teal-500/50 rounded-xl p-5 text-center cursor-pointer transition-colors">
          <Upload className="w-7 h-7 text-slate-400 mx-auto mb-2" />
          <div className="text-sm font-medium text-slate-200">
            {file ? `Selected: ${file.name}` : 'Optional: Upload audio file (WAV, MP3, M4A, OGG, WEBM)'}
          </div>
          <div className="text-xs text-slate-400 mt-1">
            Only upload audio you are authorized to analyze. Raw audio processing requires Gemini API key.
          </div>
          <input
            type="file"
            accept="audio/*"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="hidden"
          />
        </label>

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">
            Voice Message / Call Transcript (Works even offline in heuristic mode)
          </label>
          <textarea
            rows={4}
            value={transcript}
            onChange={(e) => setTranscript(e.target.value)}
            placeholder="Paste what the voice message or caller said..."
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-3 text-sm text-white"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-200 mb-1.5">Context (Optional)</label>
          <input
            type="text"
            value={context}
            onChange={(e) => setContext(e.target.value)}
            placeholder="e.g. Caller sounded like my cousin calling from an unknown number"
            className="w-full rounded-lg bg-slate-900 border border-slate-700 px-3.5 py-2.5 text-sm text-white"
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={() => {
              setTranscript(
                "Mom, I had an accident and I'm at the police station. My phone battery is dying, don't call back on my old number! Send Rs 25,000 urgently on this UPI ID right now!"
              );
              setContext('Caller sounded like family member from unknown number');
            }}
            className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs text-rose-300"
          >
            Sample: Emergency Voice Impersonation Transcript
          </button>

          <button
            type="submit"
            disabled={loading}
            className="px-5 py-2.5 rounded-lg bg-teal-500 hover:bg-teal-400 disabled:opacity-60 text-slate-950 font-semibold text-sm"
          >
            {loading ? 'Analyzing Audio...' : 'Analyze Audio / Transcript'}
          </button>
        </div>
      </form>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      <AnalysisResultCard result={result} title="Audio / Voice Scam Assessment" />
    </div>
  );
}
