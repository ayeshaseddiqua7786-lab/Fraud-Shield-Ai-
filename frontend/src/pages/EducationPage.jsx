import React from 'react';
import { BookOpen, ShieldAlert, PhoneOff, KeyRound, Building2, Mic, Briefcase, LifeBuoy } from 'lucide-react';

const GUIDES = [
  {
    icon: ShieldAlert,
    title: 'What is "Digital Arrest"?',
    body: 'Scammers pretend to be CBI, Police, Customs, or Narcotics officers on a phone or video call. They claim your Aadhaar, SIM, or a parcel is linked to a crime, order you to stay on camera, forbid you from telling family, and demand money for "verification".',
    example: 'Fake script: "Stay on Skype video call. Do not tell your family. Transfer Rs 50,000 to prove innocence."',
    rule: 'Truth: Indian police, CBI, and courts NEVER arrest people over video call and NEVER ask for money to clear your name.',
  },
  {
    icon: PhoneOff,
    title: 'How to Identify Fake Police Calls',
    body: 'Real police officers do not conduct interrogations from random mobile numbers or WhatsApp video calls wearing uniforms in front of fake backdrops, nor do they send arrest warrants on WhatsApp.',
    example: 'Red flag: Threats of immediate arrest unless you pay or stay isolated.',
    rule: 'Action: Hang up immediately, talk to a family member, and verify by calling your local police station or 112.',
  },
  {
    icon: KeyRound,
    title: 'Why You Should Never Share OTPs, PINs, or CVV',
    body: 'An OTP (One-Time Password) or UPI PIN authorizes money leaving your account or someone taking over your login. You NEVER need to enter your UPI PIN or share an OTP to RECEIVE money or a refund.',
    example: 'Trick: "Share this 6-digit code to cancel a wrong debit or receive a cashback."',
    rule: 'Rule: Never share OTP, ATM PIN, CVV, or screen-sharing apps (AnyDesk/TeamViewer) with anyone.',
  },
  {
    icon: Building2,
    title: 'How to Verify a Bank Call',
    body: 'Anyone can claim "I am calling from SBI / HDFC / ICICI KYC team." A caller ID or display name is NOT proof. Banks do not ask you to update KYC by clicking random .xyz links or sharing OTPs.',
    example: 'Safe check: Hang up and call the official customer care number printed on the back of your debit/credit card.',
    rule: 'Action: Use your bank’s official mobile app or branch for KYC updates.',
  },
  {
    icon: Mic,
    title: 'How AI Voice Cloning Scams Work',
    body: 'Scammers can take short voice clips from social media or voicemail and mimic a relative sounding panicked about an accident or arrest, asking you not to call their normal number and to send UPI money fast.',
    example: 'Trick: "Mom, my phone is dying, don’t call back! Send money urgently to this friend’s UPI."',
    rule: 'Safety step: Always hang up and call your relative directly on their saved regular number, or ask a personal question only they know.',
  },
  {
    icon: Briefcase,
    title: 'How to Recognize Fake Job & Investment Offers',
    body: 'Work-from-home offers promising Rs 5,000/day to like YouTube videos, or Telegram trading groups promising "guaranteed 100% profit", are classic advance-fee or Ponzi traps.',
    example: 'Red flag: Asking for a "registration fee", "security deposit", or "tax clearance" before releasing salary or profit.',
    rule: 'Rule: Genuine employers pay you — they never ask you to pay to get hired.',
  },
  {
    icon: LifeBuoy,
    title: 'What To Do After Receiving a Suspicious Message or Call',
    body: 'Do not panic, do not click any link, and do not reply in anger. Take a screenshot, block and report the number, and warn elderly family members.',
    example: 'If money was already transferred or credentials shared: Act within the "Golden Hour".',
    rule: 'Call National Cyber Crime Helpline 1930 immediately, report at cybercrime.gov.in, and alert your bank.',
  },
];

export default function EducationPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2.5">
          <BookOpen className="w-6 h-6 text-teal-400" />
          Scam Safety Education (Simple Everyday Guide)
        </h1>
        <p className="text-sm text-slate-400 mt-1">
          Written in simple language for students, parents, elderly family members, and first-time smartphone users.
        </p>
      </div>

      {/* Prominent Statutory Safety Warning */}
      <div className="rounded-xl border border-rose-500/40 bg-rose-950/25 p-5 sm:p-6">
        <div className="flex items-start gap-3">
          <ShieldAlert className="w-6 h-6 text-rose-400 shrink-0 mt-0.5" />
          <div>
            <h2 className="text-base sm:text-lg font-bold text-white">
              Important Rule Everyone Should Remember
            </h2>
            <p className="text-sm sm:text-base text-rose-100 mt-1 leading-relaxed">
              Legitimate police, CBI, courts, government departments, or banks will{' '}
              <strong>NEVER</strong> require you to transfer money to "prove your innocence", stay
              on a secret video call, or disclose OTPs, PINs, or banking passwords.
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {GUIDES.map((g) => {
          const Icon = g.icon;
          return (
            <div key={g.title} className="card-surface rounded-xl p-5 sm:p-6 space-y-3">
              <div className="flex items-center gap-3">
                <div className="w-9 h-9 rounded-lg bg-teal-500/10 border border-teal-500/25 flex items-center justify-center text-teal-400">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-semibold text-white">{g.title}</h3>
              </div>
              <p className="text-sm sm:text-base text-slate-300 leading-relaxed">{g.body}</p>
              <div className="rounded-lg bg-slate-900/80 border border-slate-800 p-3 text-xs sm:text-sm text-amber-200">
                {g.example}
              </div>
              <div className="text-xs sm:text-sm font-medium text-teal-300">{g.rule}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
