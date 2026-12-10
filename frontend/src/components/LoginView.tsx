import React, { useState } from 'react';
import { ShieldCheck, Server, Lock, AlertCircle } from 'lucide-react';
import { apiFetch } from '../api/client';
import { AuthSession } from '../types';

interface Props {
  onLogin: (session: AuthSession) => void;
}

const DEMO_ACCOUNTS = [
  { label: 'Platform Admin (All Tenants)', email: 'admin@apex.mivop.demo' },
  { label: 'VP Technology (Executive)', email: 'exec@apex.mivop.demo' },
  { label: 'Service Delivery Manager', email: 'sdm@apex.mivop.demo' },
  { label: 'Enterprise Architect', email: 'architect@apex.mivop.demo' },
  { label: 'System Programmer (SysProg)', email: 'sysprog@apex.mivop.demo' },
  { label: 'Capacity Engineer', email: 'capacity@apex.mivop.demo' },
  { label: 'L1/L2 Operations Engineer', email: 'operator@apex.mivop.demo' },
  { label: 'Meridian Insurance (Isolated Tenant)', email: 'ops@meridian.mivop.demo' },
];

export const LoginView: React.FC<Props> = ({ onLogin }) => {
  const [email, setEmail] = useState('admin@apex.mivop.demo');
  const [password, setPassword] = useState('MivopDemo!2026');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const session = await apiFetch<AuthSession>('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });
      localStorage.setItem('mivop_token', session.access_token);
      onLogin(session);
    } catch (err: any) {
      setError(err.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-950 px-4 py-10">
      <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2.5 rounded-xl bg-brand-600/20 border border-brand-500/40 text-brand-500">
            <Server className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-white tracking-tight">Kyndryl MIVOP</h1>
            <p className="text-xs text-slate-400">Mainframe Intelligence & Value Optimization</p>
          </div>
        </div>

        <div className="mb-5 p-3 rounded-lg bg-amber-500/10 border border-amber-500/30 text-xs text-amber-200 flex items-start gap-2">
          <ShieldCheck className="w-4 h-4 shrink-0 mt-0.5 text-amber-400" />
          <span>
            Enterprise Demo Environment using <strong>simulated</strong> Mainframe telemetry. Multi-tenant isolation & RBAC enforced.
          </span>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-500/10 border border-red-500/30 text-xs text-red-300 flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Quick Role Selector (Demo)</label>
            <select
              aria-label="Quick Role Selector"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-brand-500"
            >
              {DEMO_ACCOUNTS.map((acc) => (
                <option key={acc.email} value={acc.email}>
                  {acc.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Enterprise Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-brand-500"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300 mb-1">Password</label>
            <div className="relative">
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-brand-500"
              />
              <Lock className="w-4 h-4 text-slate-500 absolute right-3 top-2.5" />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 rounded-lg bg-brand-600 hover:bg-brand-500 disabled:opacity-50 text-white font-semibold text-sm transition"
          >
            {loading ? 'Authenticating...' : 'Sign In to MIVOP'}
          </button>
        </form>
      </div>
    </div>
  );
};
