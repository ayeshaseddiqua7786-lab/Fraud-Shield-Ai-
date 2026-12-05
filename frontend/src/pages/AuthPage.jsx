import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, CheckCircle2, ShieldCheck } from 'lucide-react';
import ShieldLogo from '../components/ShieldLogo';
import { api } from '../services/api';

export default function AuthPage() {
  const navigate = useNavigate();
  const [mode, setMode] = useState('login');
  const [step, setStep] = useState('form');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [otp, setOtp] = useState('');
  const [form, setForm] = useState({
    full_name: '', email: '', mobile_number: '', password: '',
    accepted_terms: false, consent_store_profile: true,
  });

  const update = (key, value) => setForm((current) => ({ ...current, [key]: value }));
  const saveSession = (data) => {
    localStorage.setItem('fraud_shield_token', data.access_token);
    localStorage.setItem('fraud_shield_user', JSON.stringify(data.user));
  };

  const submit = async (event) => {
    event.preventDefault();
    setLoading(true); setError(''); setNotice('');
    try {
      if (mode === 'login') {
        const data = await api.login({ email: form.email, password: form.password });
        saveSession(data);
        navigate('/dashboard');
      } else if (mode === 'register') {
        const data = await api.register(form);
        saveSession(data);
        navigate('/dashboard');
      } else {
        const data = await api.forgotPassword(form.email);
        setStep('reset');
        setNotice(data.message);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const resetPassword = async (event) => {
    event.preventDefault();
    setLoading(true); setError('');
    try {
      await api.resetPassword({ email: form.email, otp, new_password: form.password });
      setMode('login'); setStep('form'); setOtp('');
      setNotice('Password reset successfully. Please sign in.');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const switchMode = (next) => {
    setMode(next); setStep('form'); setError(''); setNotice('');
  };

  return (
    <div className="min-h-screen bg-[#060b16] text-slate-100 flex items-center justify-center p-4">
      <div className="w-full max-w-md card-elevated rounded-2xl p-6 sm:p-8">
        <Link to="/" className="flex items-center gap-3 mb-6">
          <ShieldLogo size={40} />
          <div><div className="font-bold">FRAUD SHIELD AI</div><div className="text-xs text-teal-400">Secure account access</div></div>
        </Link>

        {step === 'reset' ? (
          <form onSubmit={resetPassword} className="space-y-4">
            <h1 className="text-xl font-bold text-white">Reset password</h1>
            <p className="text-sm text-slate-400">{notice}</p>
            <input aria-label="Reset code" inputMode="numeric" maxLength={6} value={otp} onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))} className="auth-input text-center tracking-[0.35em]" placeholder="6-digit code" required />
            <label className="block"><span className="text-sm text-slate-300">New password</span><input type="password" minLength={8} value={form.password} onChange={(e) => update('password', e.target.value)} className="auth-input mt-1.5" required /></label>
            {error && <div className="text-sm text-rose-300">{error}</div>}
            <button disabled={loading} className="primary-button w-full">{loading ? 'Updating...' : 'Reset Password'}</button>
          </form>
        ) : (
          <>
            <div className="flex gap-2 mb-6 p-1 bg-slate-900 rounded-lg">
              {['login', 'register', 'forgot'].map((item) => (
                <button key={item} type="button" onClick={() => switchMode(item)} className={`flex-1 py-2 text-xs font-semibold rounded-md ${mode === item ? 'bg-teal-500 text-slate-950' : 'text-slate-400'}`}>
                  {item === 'forgot' ? 'Forgot' : item[0].toUpperCase() + item.slice(1)}
                </button>
              ))}
            </div>
            <form onSubmit={submit} className="space-y-4">
              {mode === 'register' && (
                <>
                  <label className="block"><span className="text-sm text-slate-300">Full name</span><input value={form.full_name} onChange={(e) => update('full_name', e.target.value)} className="auth-input mt-1.5" required /></label>
                  <label className="block"><span className="text-sm text-slate-300">Mobile number</span><input value={form.mobile_number} onChange={(e) => update('mobile_number', e.target.value)} className="auth-input mt-1.5" placeholder="+91..." required /></label>
                </>
              )}
              <label className="block"><span className="text-sm text-slate-300">Email address</span><input type="email" value={form.email} onChange={(e) => update('email', e.target.value)} className="auth-input mt-1.5" required /></label>
              {mode !== 'forgot' && (
                <label className="block"><span className="text-sm text-slate-300">Password</span><div className="relative"><input type={showPassword ? 'text' : 'password'} minLength={8} value={form.password} onChange={(e) => update('password', e.target.value)} className="auth-input mt-1.5 pr-11" required /><button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-3 top-[19px] text-slate-400">{showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}</button></div></label>
              )}
              {mode === 'register' && (
                <label className="flex gap-2 text-xs text-slate-400"><input type="checkbox" checked={form.accepted_terms} onChange={(e) => update('accepted_terms', e.target.checked)} required /><span>I accept the privacy terms and consent to storing my profile and scan history.</span></label>
              )}
              {notice && <div className="text-sm text-emerald-300 flex gap-2"><CheckCircle2 className="w-4 h-4 shrink-0" />{notice}</div>}
              {error && <div className="text-sm text-rose-300">{error}</div>}
              <button disabled={loading} className="primary-button w-full flex items-center justify-center gap-2"><ShieldCheck className="w-4 h-4" />{loading ? 'Please wait...' : mode === 'login' ? 'Sign in securely' : mode === 'register' ? 'Create account' : 'Send reset code'}</button>
            </form>
          </>
        )}
      </div>
    </div>
  );
}
