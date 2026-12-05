import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ShieldAlert,
  Activity,
  Flag,
  MessageSquareWarning,
  Link2,
  PhoneCall,
  PlayCircle,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { api } from '../services/api';

const PIE_COLORS = {
  HIGH: '#f43f5e',
  MEDIUM: '#f59e0b',
  LOW: '#10b981',
};

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .getStats()
      .then(setStats)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="text-slate-400 py-10">Loading dashboard metrics...</div>;
  }

  if (error) {
    return (
      <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-5 text-rose-200">
        Unable to load dashboard stats from backend: {error}
      </div>
    );
  }

  const riskData = [
    { name: 'HIGH', value: stats.high_risk_count },
    { name: 'MEDIUM', value: stats.medium_risk_count },
    { name: 'LOW', value: stats.low_risk_count },
  ].filter((d) => d.value > 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Security Overview Dashboard</h1>
          <p className="text-sm text-slate-400 mt-1">
            Displays only real scans and community reports stored in your database.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link
            to="/scan/message"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-teal-500 hover:bg-teal-400 text-slate-950 text-sm font-semibold"
          >
            <MessageSquareWarning className="w-4 h-4" />
            New Scan
          </Link>
          <Link
            to="/demo"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-sky-500/15 hover:bg-sky-500/25 border border-sky-500/30 text-sky-300 text-sm font-medium"
          >
            <PlayCircle className="w-4 h-4" />
            Launch Demo
          </Link>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="card-surface rounded-xl p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase tracking-wider">
            <span>Total Real Scans</span>
            <Activity className="w-4 h-4 text-sky-400" />
          </div>
          <div className="text-3xl font-bold text-white mt-2">{stats.total_scans}</div>
          <div className="text-xs text-slate-400 mt-1">Saved in local SQLite history</div>
        </div>

        <div className="card-surface rounded-xl p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase tracking-wider">
            <span>High-Risk Detections</span>
            <ShieldAlert className="w-4 h-4 text-rose-400" />
          </div>
          <div className="text-3xl font-bold text-rose-400 mt-2">{stats.high_risk_count}</div>
          <div className="text-xs text-slate-400 mt-1">Urgent scams & digital arrest flags</div>
        </div>

        <div className="card-surface rounded-xl p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase tracking-wider">
            <span>Medium-Risk Alerts</span>
            <AlertTriangle className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-3xl font-bold text-amber-300 mt-2">{stats.medium_risk_count}</div>
          <div className="text-xs text-slate-400 mt-1">Suspicious or unverified claims</div>
        </div>

        <div className="card-surface rounded-xl p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase tracking-wider">
            <span>User Scam Reports</span>
            <Flag className="w-4 h-4 text-teal-400" />
          </div>
          <div className="text-3xl font-bold text-teal-300 mt-2">{stats.total_community_reports}</div>
          <div className="text-xs text-slate-400 mt-1">Submitted number & URL reports</div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link
          to="/phone-lookup"
          className="card-surface hover:border-teal-500/40 rounded-xl p-5 transition-colors"
        >
          <PhoneCall className="w-5 h-5 text-sky-400 mb-2" />
          <div className="font-semibold text-white">Caller & Phone Check</div>
          <p className="text-xs text-slate-400 mt-1">
            Verify claimed bank/police numbers against official directories & reports.
          </p>
        </Link>
        <Link
          to="/scan/message"
          className="card-surface hover:border-teal-500/40 rounded-xl p-5 transition-colors"
        >
          <MessageSquareWarning className="w-5 h-5 text-teal-400 mb-2" />
          <div className="font-semibold text-white">Digital Arrest & SMS Check</div>
          <p className="text-xs text-slate-400 mt-1">
            Analyze suspicious WhatsApp, SMS, or call notes for manipulation tactics.
          </p>
        </Link>
        <Link
          to="/scan/url"
          className="card-surface hover:border-teal-500/40 rounded-xl p-5 transition-colors"
        >
          <Link2 className="w-5 h-5 text-amber-400 mb-2" />
          <div className="font-semibold text-white">Website URL Check</div>
          <p className="text-xs text-slate-400 mt-1">
            Safely inspect suspicious KYC, courier, or payment links without opening them.
          </p>
        </Link>
      </div>

      {/* Charts — strictly rendered from real stored data */}
      {stats.total_scans === 0 ? (
        <div className="card-surface rounded-xl p-8 text-center">
          <CheckCircle2 className="w-8 h-8 text-teal-400 mx-auto mb-3" />
          <h2 className="text-lg font-semibold text-white">No Scans Recorded Yet</h2>
          <p className="text-sm text-slate-400 max-w-lg mx-auto mt-1.5">
            We never show fake analytics. Run a real scan in Message Scanner, Phone Lookup, or
            try the Hackathon Demo Mode to see live risk distributions and scam categories here.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <div className="card-surface rounded-xl p-5">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300 mb-4">
              Risk Distribution (Real Scans)
            </h2>
            <div className="h-60">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={riskData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    label={({ name, value }) => `${name}: ${value}`}
                  >
                    {riskData.map((entry) => (
                      <Cell key={entry.name} fill={PIE_COLORS[entry.name]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card-surface rounded-xl p-5">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300 mb-4">
              Detected Categories (Real Scans)
            </h2>
            <div className="h-60">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={stats.category_counts}>
                  <XAxis dataKey="category" stroke="#94a3b8" fontSize={11} />
                  <YAxis stroke="#94a3b8" allowDecimals={false} fontSize={11} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2dd4bf" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {/* Recent Scans & Safety Recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 card-surface rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300">
              Recent Scans
            </h2>
            <Link to="/history" className="text-xs text-teal-400 hover:underline">
              View All
            </Link>
          </div>
          {stats.recent_scans.length === 0 ? (
            <p className="text-sm text-slate-400">No scans yet.</p>
          ) : (
            <div className="space-y-2.5">
              {stats.recent_scans.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between gap-3 bg-slate-900/70 border border-slate-800 rounded-lg px-3.5 py-2.5"
                >
                  <div className="min-w-0">
                    <div className="text-sm text-slate-200 truncate">{item.input_preview}</div>
                    <div className="text-xs text-slate-400 mt-0.5">
                      {item.scan_type.toUpperCase()} • {item.category.replace(/_/g, ' ')}
                    </div>
                  </div>
                  <span
                    className={`px-2.5 py-1 rounded-full text-xs font-semibold shrink-0 ${
                      item.risk_level === 'HIGH'
                        ? 'bg-rose-500/15 text-rose-300'
                        : item.risk_level === 'MEDIUM'
                        ? 'bg-amber-500/15 text-amber-300'
                        : 'bg-emerald-500/15 text-emerald-300'
                    }`}
                  >
                    {item.risk_level} ({item.risk_score})
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card-surface rounded-xl p-5">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-teal-300 mb-3">
            Golden Safety Rules
          </h2>
          <ul className="space-y-2.5 text-sm text-slate-300">
            <li>• Police, CBI, and courts NEVER conduct "digital arrests" on video calls.</li>
            <li>• No real bank or officer ever asks you to transfer money for "verification".</li>
            <li>• Never share OTP, PIN, CVV, or screen access with any caller.</li>
            <li>• Always call back on official numbers from the organization's website.</li>
          </ul>
        </div>
      </div>
    </div>
  );
}
