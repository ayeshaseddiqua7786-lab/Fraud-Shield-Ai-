import React from 'react';
import { Link } from 'react-router-dom';
import {
  PhoneCall,
  MessageSquareWarning,
  Link2,
  ShieldAlert,
  BookOpen,
  ArrowRight,
  Lock,
  CheckCircle2,
  PlayCircle,
} from 'lucide-react';
import ShieldLogo from '../components/ShieldLogo';

const HIGHLIGHTS = [
  {
    icon: PhoneCall,
    title: 'Incoming Call Protection',
    desc: 'Android CallScreeningService checks contact status, verified helplines, and real community scam reports without inventing caller names.',
  },
  {
    icon: ShieldAlert,
    title: 'Digital Arrest & Police Scam Detection',
    desc: 'Detects fake CBI, police, narcotics, Aadhaar misuse threats, secrecy pressure, and illegal money-transfer demands.',
  },
  {
    icon: MessageSquareWarning,
    title: 'SMS, WhatsApp & Email Scanner',
    desc: 'Paste or share suspicious messages, KYC alerts, courier customs notices, or fake job offers for instant plain-English explanation.',
  },
  {
    icon: Link2,
    title: 'Safe Static URL Inspection',
    desc: 'Detects lookalike bank/govt domains, shorteners, IP URLs, and phishing queries without ever visiting the suspicious site.',
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#060b16] text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800/80 bg-[#070d1b]/90 backdrop-blur sticky top-0 z-20">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <ShieldLogo size={34} />
            <div>
              <div className="font-bold text-white tracking-tight">FRAUD SHIELD AI</div>
              <div className="text-[11px] text-teal-400">Your Digital Safety Companion</div>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to="/education"
              className="hidden sm:inline-block text-sm text-slate-300 hover:text-white px-3 py-1.5"
            >
              Safety Guides
            </Link>
            <Link
              to="/demo"
              className="text-sm text-sky-300 hover:text-sky-200 px-3 py-1.5 border border-sky-500/30 rounded-lg bg-sky-500/10"
            >
              Demo Mode
            </Link>
            <Link
              to={localStorage.getItem('fraud_shield_token') ? '/dashboard' : '/auth'}
              className="text-sm font-semibold bg-teal-500 hover:bg-teal-400 text-slate-950 px-4 py-2 rounded-lg transition-colors"
            >
              {localStorage.getItem('fraud_shield_token') ? 'Open Dashboard' : 'Sign In'}
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 py-14 sm:py-20">
        <div className="max-w-3xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-teal-500/10 border border-teal-500/30 text-teal-300 text-xs font-medium mb-6">
            <Lock className="w-3.5 h-3.5" />
            PromptWars x Quad AI — Bengaluru | Real-Time Scam Defense
          </div>
          <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-white leading-tight">
            Spot It. Stop It. <span className="text-teal-400">Before It Costs Anything.</span>
          </h1>
          <p className="mt-5 text-base sm:text-lg text-slate-300 leading-relaxed">
            Fraud Shield AI helps students, parents, elderly users, and everyday smartphone users
            recognize digital arrest threats, fake bank KYC alerts, suspicious links, and unknown
            callers in plain language — with honest, evidence-backed analysis.
          </p>

          <div className="mt-8 flex flex-wrap gap-3.5">
            <Link
              to="/scan/message"
              className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-teal-500 hover:bg-teal-400 text-slate-950 font-semibold transition-colors"
            >
              Scan a Suspicious Message
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/phone-lookup"
              className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-medium border border-slate-700 transition-colors"
            >
              <PhoneCall className="w-4 h-4 text-sky-400" />
              Check Phone Number
            </Link>
            <Link
              to="/demo"
              className="inline-flex items-center gap-2 px-5 py-3 rounded-xl bg-sky-500/15 hover:bg-sky-500/25 text-sky-300 font-medium border border-sky-500/30 transition-colors"
            >
              <PlayCircle className="w-4 h-4" />
              Try 2-Minute Demo
            </Link>
          </div>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mt-14">
          {HIGHLIGHTS.map((item) => {
            const Icon = item.icon;
            return (
              <div key={item.title} className="card-surface rounded-xl p-6">
                <div className="w-10 h-10 rounded-lg bg-teal-500/10 border border-teal-500/25 flex items-center justify-center text-teal-400 mb-4">
                  <Icon className="w-5 h-5" />
                </div>
                <h2 className="text-lg font-semibold text-white">{item.title}</h2>
                <p className="mt-2 text-sm text-slate-300 leading-relaxed">{item.desc}</p>
              </div>
            );
          })}
        </div>

        {/* Trust Commitments */}
        <div className="mt-12 card-elevated rounded-xl p-6 sm:p-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
            <div>
              <h2 className="text-xl font-semibold text-white">Built on Honest Security Principles</h2>
              <p className="text-sm text-slate-300 mt-1">
                No fabricated caller names, no invented scam reports, and no false certainty.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 mt-4 text-sm text-slate-200">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-teal-400 shrink-0" />
                  <span>Unsaved numbers are never auto-labelled as scams</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-teal-400 shrink-0" />
                  <span>Separates observed evidence from AI inference</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-teal-400 shrink-0" />
                  <span>Never asks for OTPs, PINs, or bank passwords</span>
                </div>
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-teal-400 shrink-0" />
                  <span>Respects Android CallScreeningService permissions</span>
                </div>
              </div>
            </div>
            <Link
              to="/education"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-sm font-medium shrink-0 self-start"
            >
              <BookOpen className="w-4 h-4 text-teal-400" />
              Read Safety Guides
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
