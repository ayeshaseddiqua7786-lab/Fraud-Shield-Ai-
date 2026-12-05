import React, { useEffect, useState } from 'react';
import { NavLink, Outlet, Link, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  MessageSquareWarning,
  Link2,
  MailWarning,
  Image as ImageIcon,
  Mic,
  PhoneCall,
  Flag,
  History,
  BookOpen,
  Settings,
  Menu,
  X,
  PlayCircle,
  ShieldCheck,
  LogOut,
} from 'lucide-react';
import ShieldLogo from './ShieldLogo';
import { api } from '../services/api';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/phone-lookup', label: 'Caller & Phone Lookup', icon: PhoneCall },
  { to: '/scan/message', label: 'Scan Message / SMS', icon: MessageSquareWarning },
  { to: '/scan/url', label: 'Scan Website URL', icon: Link2 },
  { to: '/scan/email', label: 'Scan Email', icon: MailWarning },
  { to: '/scan/screenshot', label: 'Screenshot Analysis', icon: ImageIcon },
  { to: '/scan/audio', label: 'Audio & Voice Check', icon: Mic },
  { to: '/demo', label: 'Hackathon Demo Mode', icon: PlayCircle },
  { to: '/reports', label: 'Scam Reports', icon: Flag },
  { to: '/history', label: 'Scan History', icon: History },
  { to: '/education', label: 'Safety Education', icon: BookOpen },
  { to: '/settings', label: 'Settings & Permissions', icon: Settings },
];

export default function Layout() {
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [health, setHealth] = useState(null);
  const user = JSON.parse(localStorage.getItem('fraud_shield_user') || 'null');

  const logout = async () => {
    try { await api.logout(); } catch (_) {}
    localStorage.removeItem('fraud_shield_token');
    localStorage.removeItem('fraud_shield_user');
    navigate('/auth');
  };

  useEffect(() => {
    api
      .getHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: 'unreachable', gemini_configured: false }));
  }, []);

  return (
    <div className="min-h-screen bg-[#060b16] text-slate-100 flex">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-72 bg-[#091020] border-r border-slate-800/80 flex flex-col transition-transform duration-200 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="p-5 border-b border-slate-800/80 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3">
            <ShieldLogo size={34} />
            <div>
              <div className="font-bold tracking-tight text-white text-sm">FRAUD SHIELD AI</div>
              <div className="text-[11px] text-teal-400">Your Digital Safety Companion</div>
            </div>
          </Link>
          <button
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden p-1.5 text-slate-400 hover:text-white"
            aria-label="Close navigation"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                    isActive
                      ? 'bg-teal-500/15 text-teal-300 border border-teal-500/30'
                      : 'text-slate-300 hover:bg-slate-800/60 hover:text-white border border-transparent'
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        {/* Honest Engine Status Footer */}
        <div className="p-4 border-t border-slate-800/80 text-xs">
          <div className="rounded-lg bg-slate-900/90 border border-slate-800 p-3 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-slate-400">Backend API</span>
              <span
                className={`font-medium ${
                  health?.status === 'ok' ? 'text-emerald-400' : 'text-rose-400'
                }`}
              >
                {health ? (health.status === 'ok' ? 'Connected' : 'Offline') : 'Checking...'}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-400">AI Mode</span>
              <span
                className={`font-medium ${
                  health?.gemini_configured ? 'text-teal-300' : 'text-amber-300'
                }`}
              >
                {health?.gemini_configured ? 'Gemini AI' : 'Rule Fallback'}
              </span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 border-b border-slate-800/80 bg-[#070d1b]/90 backdrop-blur px-4 sm:px-6 flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg text-slate-300 hover:bg-slate-800"
              aria-label="Open navigation"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="hidden sm:flex items-center gap-2 text-xs text-slate-400">
              <ShieldCheck className="w-4 h-4 text-teal-400" />
              <span>Spot It. Stop It. Before It Costs Anything.</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {user?.full_name && (
              <span className="hidden md:inline text-xs text-slate-400">{user.full_name}</span>
            )}
            <Link
              to="/demo"
              className="px-3 py-1.5 rounded-lg bg-sky-500/15 hover:bg-sky-500/25 border border-sky-500/30 text-sky-300 text-xs font-medium transition-colors"
            >
              Demo Mode
            </Link>
            <a
              href="https://cybercrime.gov.in"
              target="_blank"
              rel="noreferrer"
              className="px-3 py-1.5 rounded-lg bg-rose-500/15 hover:bg-rose-500/25 border border-rose-500/30 text-rose-300 text-xs font-medium"
            >
              Helpline: 1930
            </a>
            <button
              onClick={logout}
              className="p-2 rounded-lg text-slate-400 hover:text-rose-300 hover:bg-rose-500/10"
              title="Sign out"
              aria-label="Sign out"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-6xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
