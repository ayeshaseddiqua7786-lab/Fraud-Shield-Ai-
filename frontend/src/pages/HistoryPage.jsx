import React, { useEffect, useState } from 'react';
import { History, Trash2, AlertCircle } from 'lucide-react';
import { api } from '../services/api';
import AnalysisResultCard from '../components/AnalysisResultCard';

export default function HistoryPage() {
  const [items, setItems] = useState([]);
  const [filter, setFilter] = useState('');
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadHistory = (riskFilter = filter) => {
    setLoading(true);
    api
      .getHistory(riskFilter)
      .then(setItems)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadHistory(filter);
  }, [filter]);

  const handleDelete = async (id) => {
    try {
      await api.deleteHistoryItem(id);
      if (selected?.id === id) setSelected(null);
      loadHistory(filter);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleClearAll = async () => {
    try {
      await api.clearHistory();
      setSelected(null);
      loadHistory(filter);
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
            <History className="w-6 h-6 text-teal-400" />
            Scan History
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Review past message, URL, email, audio, and phone checks saved in your local database.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-sm text-white"
          >
            <option value="">All Risk Levels</option>
            <option value="HIGH">High Risk</option>
            <option value="MEDIUM">Medium Risk</option>
            <option value="LOW">Low Risk</option>
          </select>
          {items.length > 0 && (
            <button
              onClick={handleClearAll}
              className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-rose-500/20 text-slate-300 hover:text-rose-300 border border-slate-700 text-xs font-medium"
            >
              Clear All
            </button>
          )}
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}

      {loading ? (
        <div className="text-slate-400 py-8">Loading scan history...</div>
      ) : items.length === 0 ? (
        <div className="card-surface rounded-xl p-8 text-center text-slate-400 text-sm">
          No scan history entries match this filter.
        </div>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div
              key={item.id}
              onClick={() => setSelected(item)}
              className={`card-surface rounded-xl p-4 cursor-pointer transition-colors ${
                selected?.id === item.id ? 'border-teal-400' : 'hover:border-slate-700'
              }`}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2 text-xs mb-1">
                    <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 uppercase font-medium">
                      {item.scan_type}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded font-semibold ${
                        item.risk_level === 'HIGH'
                          ? 'bg-rose-500/15 text-rose-300'
                          : item.risk_level === 'MEDIUM'
                          ? 'bg-amber-500/15 text-amber-300'
                          : 'bg-emerald-500/15 text-emerald-300'
                      }`}
                    >
                      {item.risk_level} ({item.risk_score}/100)
                    </span>
                    <span className="text-slate-400">
                      {new Date(item.created_at).toLocaleString()}
                    </span>
                  </div>
                  <div className="text-sm text-slate-200 truncate">{item.input_preview}</div>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDelete(item.id);
                  }}
                  className="p-2 text-slate-400 hover:text-rose-400"
                  aria-label="Delete scan"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {selected && (
        <div className="pt-2">
          <AnalysisResultCard
            result={selected.result}
            title={`Saved Scan Details (${selected.scan_type.toUpperCase()})`}
          />
        </div>
      )}
    </div>
  );
}
