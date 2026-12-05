import React, { useEffect, useState } from 'react';
import { PlayCircle, Sparkles, AlertTriangle, Loader2 } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

export default function DemoPage() {
  const [scenarios, setScenarios] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [selectedScenario, setSelectedScenario] = useState(null);

  useEffect(() => {
    api
      .getDemoScenarios()
      .then((res) => setScenarios(res.scenarios || []))
      .catch((err) => setError(err.message));
  }, []);

  const runScenario = async (scenario) => {
    setActiveId(scenario.id);
    setSelectedScenario(scenario);
    setError('');
    setLoading(true);
    setResult(null);
    try {
      let data;
      if (scenario.scan_type === 'url') {
        data = await api.analyzeUrl(scenario.payload);
      } else if (scenario.scan_type === 'audio') {
        data = await api.analyzeAudio(scenario.payload);
      } else {
        data = await api.analyzeMessage(scenario.payload);
      }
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
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-500/15 border border-amber-500/35 text-amber-300 text-xs font-semibold mb-3">
          <AlertTriangle className="w-3.5 h-3.5" />
          SIMULATED DEMO INPUTS — LIVE BACKEND ANALYSIS
        </div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
          <PlayCircle className="w-6 h-6 text-sky-400" />
          Hackathon 2-Minute Demonstration Mode
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Select any clearly labelled simulated scam scenario below to run it live through the Fraud Shield AI backend engine.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {scenarios.map((sc) => {
          const isSelected = activeId === sc.id;
          return (
            <div
              key={sc.id}
              className={`rounded-xl border p-4 flex flex-col justify-between transition-colors ${
                isSelected
                  ? 'border-teal-400 bg-teal-950/20'
                  : 'border-slate-800 bg-[#0c1527] hover:border-slate-700'
              }`}
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-2">
                  <span className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 text-[10px] font-semibold uppercase">
                    Simulated
                  </span>
                  <span className="text-[11px] text-slate-400 uppercase">{sc.scan_type}</span>
                </div>
                <h2 className="font-semibold text-white text-base">{sc.title}</h2>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">{sc.description}</p>
              </div>

              <button
                onClick={() => runScenario(sc)}
                disabled={loading}
                className="mt-4 w-full inline-flex items-center justify-center gap-2 px-3.5 py-2 rounded-lg bg-teal-500 hover:bg-teal-400 disabled:opacity-60 text-slate-950 font-semibold text-xs transition-colors"
              >
                {loading && isSelected ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" /> Running...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-3.5 h-3.5" /> Run Live Analysis
                  </>
                )}
              </button>
            </div>
          );
        })}
      </div>

      {selectedScenario && (
        <div className="card-surface rounded-xl p-5">
          <div className="text-xs uppercase tracking-wider text-amber-300 font-semibold mb-2">
            Simulated Scenario Input ({selectedScenario.title})
          </div>
          <pre className="text-xs sm:text-sm text-slate-200 whitespace-pre-wrap bg-slate-900/80 border border-slate-800 rounded-lg p-3.5">
            {selectedScenario.payload.text ||
              selectedScenario.payload.transcript ||
              selectedScenario.payload.url}
          </pre>
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200">
          {error}
        </div>
      )}

      <AnalysisResultCard result={result} title="Live Backend Result for Simulated Input" />
    </div>
  );
}
