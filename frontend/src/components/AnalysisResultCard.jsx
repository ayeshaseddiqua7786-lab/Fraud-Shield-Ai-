import React from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  ShieldAlert,
  Info,
  HelpCircle,
  Cpu,
  FileSearch,
  ListChecks,
} from 'lucide-react';

const RISK_STYLES = {
  HIGH: {
    badge: 'bg-rose-500/15 text-rose-300 border-rose-500/40',
    panel: 'border-rose-500/35 bg-rose-950/20',
    bar: 'bg-rose-500',
    icon: ShieldAlert,
    label: 'HIGH RISK',
  },
  MEDIUM: {
    badge: 'bg-amber-500/15 text-amber-300 border-amber-500/40',
    panel: 'border-amber-500/35 bg-amber-950/20',
    bar: 'bg-amber-500',
    icon: AlertTriangle,
    label: 'MEDIUM RISK — SUSPICIOUS',
  },
  LOW: {
    badge: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40',
    panel: 'border-emerald-500/30 bg-emerald-950/15',
    bar: 'bg-emerald-500',
    icon: CheckCircle2,
    label: 'LOW RISK',
  },
};

const IDENTITY_BADGES = {
  verified: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  unverified: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
  unknown: 'bg-slate-700/60 text-slate-300 border-slate-600',
};

export default function AnalysisResultCard({ result, title }) {
  if (!result) return null;

  const style = RISK_STYLES[result.risk_level] || RISK_STYLES.MEDIUM;
  const RiskIcon = style.icon;
  const identityStyle = IDENTITY_BADGES[result.identity_status] || IDENTITY_BADGES.unknown;

  return (
    <div className="space-y-5 mt-6">
      {/* Main Verdict Banner */}
      <div className={`rounded-xl border p-5 sm:p-6 ${style.panel}`}>
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="flex items-start gap-3.5">
            <div className="p-2.5 rounded-lg bg-slate-900/70 border border-slate-700/60">
              <RiskIcon className="w-6 h-6" />
            </div>
            <div>
              {title && <p className="text-xs uppercase tracking-wider text-slate-400 mb-1">{title}</p>}
              <div className="flex flex-wrap items-center gap-2.5">
                <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${style.badge}`}>
                  {style.label}
                </span>
                <span className="px-2.5 py-1 rounded-full text-xs font-medium bg-slate-800/80 text-slate-300 border border-slate-700">
                  Category: {result.category.replace(/_/g, ' ')}
                </span>
                <span className={`px-2.5 py-1 rounded-full text-xs font-medium border ${identityStyle}`}>
                  Identity: {result.identity_status.toUpperCase()}
                </span>
              </div>
              <p className="mt-3 text-base sm:text-lg text-slate-100 leading-relaxed font-medium">
                {result.summary}
              </p>
            </div>
          </div>

          <div className="sm:text-right shrink-0 bg-slate-900/70 border border-slate-800 rounded-lg px-4 py-3">
            <div className="text-xs text-slate-400 uppercase tracking-wide">Risk Score</div>
            <div className="text-3xl font-bold text-white mt-0.5">
              {result.risk_score}
              <span className="text-sm font-normal text-slate-400">/100</span>
            </div>
            <div className="w-28 h-1.5 bg-slate-800 rounded-full mt-2 overflow-hidden">
              <div
                className={`h-full ${style.bar}`}
                style={{ width: `${Math.min(100, Math.max(4, result.risk_score))}%` }}
              />
            </div>
          </div>
        </div>

        {/* Engine Mode Transparency */}
        <div className="mt-4 pt-3.5 border-t border-slate-700/40 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-300">
          <div className="flex items-center gap-2">
            <Cpu className="w-4 h-4 text-teal-400" />
            <span>
              Analysis Engine:{' '}
              <strong className="text-slate-100">
                {result.analysis_mode === 'gemini_ai'
                  ? 'Gemini AI + Deterministic Scoring'
                  : 'Deterministic Heuristic Fallback (Gemini Key Not Active)'}
              </strong>
            </span>
          </div>
          <span className="text-slate-400">{result.disclaimer}</span>
        </div>
      </div>

      {/* Actionable Advice First for Ordinary Users */}
      {result.recommended_actions?.length > 0 && (
        <div className="card-surface rounded-xl p-5">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-teal-300 flex items-center gap-2 mb-3">
            <ListChecks className="w-4 h-4" />
            What You Should Do Now
          </h3>
          <ul className="space-y-2.5">
            {result.recommended_actions.map((action, idx) => (
              <li key={idx} className="flex items-start gap-2.5 text-sm sm:text-base text-slate-200">
                <span className="mt-1.5 w-2 h-2 rounded-full bg-teal-400 shrink-0" />
                <span>{action}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Red Flags & Manipulation Tactics */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="card-surface rounded-xl p-5">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-2 mb-3">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            Red Flags & Suspicious Phrases
          </h3>
          {result.red_flags?.length > 0 ? (
            <ul className="space-y-2 text-sm text-slate-300">
              {result.red_flags.map((flag, i) => (
                <li key={i} className="flex items-start gap-2">
                  <span className="text-amber-400 mt-0.5">•</span>
                  <span>{flag}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-400">No specific red flags identified.</p>
          )}

          {result.suspicious_phrases?.length > 0 && (
            <div className="mt-4 pt-3 border-t border-slate-800">
              <div className="text-xs text-slate-400 mb-2">Exact Suspicious Phrases Found:</div>
              <div className="flex flex-wrap gap-1.5">
                {result.suspicious_phrases.map((phrase, idx) => (
                  <span
                    key={idx}
                    className="px-2.5 py-1 rounded bg-rose-500/10 border border-rose-500/25 text-rose-200 text-xs"
                  >
                    "{phrase}"
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Observed Evidence vs AI Inference */}
        <div className="card-surface rounded-xl p-5">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-2 mb-3">
            <FileSearch className="w-4 h-4 text-sky-400" />
            Observed Evidence & Tactics
          </h3>
          {result.manipulation_tactics?.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mb-3">
              {result.manipulation_tactics.map((tactic, idx) => (
                <span
                  key={idx}
                  className="px-2.5 py-1 rounded-md bg-sky-500/10 border border-sky-500/25 text-sky-200 text-xs font-medium"
                >
                  {tactic}
                </span>
              ))}
            </div>
          )}
          {result.evidence?.length > 0 ? (
            <ul className="space-y-2 text-sm text-slate-300">
              {result.evidence.map((item, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span className="text-sky-400 mt-0.5">•</span>
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-400">No additional evidence recorded.</p>
          )}
        </div>
      </div>

      {/* Scoring Breakdown & Uncertainty */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {result.scoring_breakdown?.length > 0 && (
          <div className="card-surface rounded-xl p-5">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-2 mb-3">
              <Info className="w-4 h-4 text-teal-400" />
              Transparent Scoring Breakdown
            </h3>
            <div className="space-y-2">
              {result.scoring_breakdown.map((hit, idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between text-xs sm:text-sm bg-slate-900/60 border border-slate-800 rounded-lg px-3 py-2"
                >
                  <div className="pr-3">
                    <div className="text-slate-200 font-medium">{hit.label}</div>
                    <div className="text-slate-400 text-xs truncate max-w-xs">
                      Match: {hit.evidence_excerpt}
                    </div>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-teal-300 font-semibold shrink-0">
                    +{hit.points} pts
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="card-surface rounded-xl p-5">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-300 flex items-center gap-2 mb-3">
            <HelpCircle className="w-4 h-4 text-slate-400" />
            What Could Not Be Verified (Uncertainty)
          </h3>
          <p className="text-sm text-slate-300 leading-relaxed">{result.uncertainty}</p>
        </div>
      </div>
    </div>
  );
}
