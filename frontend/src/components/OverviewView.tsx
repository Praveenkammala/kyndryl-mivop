import React, { useEffect, useState } from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  BarChart,
  Bar,
} from 'recharts';
import { Activity, AlertTriangle, CheckCircle2, DollarSign, Clock, Cpu } from 'lucide-react';
import { apiFetch } from '../api/client';

interface Props {
  tenantId: string;
}

export const OverviewView: React.FC<Props> = ({ tenantId }) => {
  const [data, setData] = useState<any>(null);
  const [envId, setEnvId] = useState('');
  const [appId, setAppId] = useState('');
  const [subsystem, setSubsystem] = useState('');
  const [severity, setSeverity] = useState('');
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams({ days: String(days) });
    if (envId) params.set('environment_id', envId);
    if (appId) params.set('application_id', appId);
    if (subsystem) params.set('subsystem', subsystem);
    if (severity) params.set('severity', severity);

    apiFetch(`/dashboard/overview?${params.toString()}`, {}, tenantId)
      .then(setData)
      .finally(() => setLoading(false));
  }, [tenantId, envId, appId, subsystem, severity, days]);

  if (loading && !data) {
    return <div className="text-sm text-slate-400">Loading Mainframe operational telemetry...</div>;
  }
  if (!data) return null;

  const k = data.kpis;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold">Executive Intelligence Overview</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Real-time Mainframe health, operational risk, and business-value discovery for {data.tenant.name}
          </p>
        </div>

        {/* Multi-dimensional Filters */}
        <div className="flex flex-wrap items-center gap-2">
          <select value={envId} onChange={(e) => setEnvId(e.target.value)} className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1.5">
            <option value="">All Environments</option>
            {data.filters.environments.map((e: any) => (
              <option key={e.id} value={e.id}>{e.name} ({e.env_type})</option>
            ))}
          </select>
          <select value={appId} onChange={(e) => setAppId(e.target.value)} className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1.5">
            <option value="">All Applications</option>
            {data.filters.applications.map((a: any) => (
              <option key={a.id} value={a.id}>{a.app_code} — {a.name}</option>
            ))}
          </select>
          <select value={subsystem} onChange={(e) => setSubsystem(e.target.value)} className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1.5">
            <option value="">All Subsystems</option>
            {data.filters.subsystems.map((s: string) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <select value={severity} onChange={(e) => setSeverity(e.target.value)} className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1.5">
            <option value="">All Severities</option>
            {data.filters.severities.map((s: string) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
          <select value={days} onChange={(e) => setDays(Number(e.target.value))} className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-2.5 py-1.5">
            <option value={7}>Last 7 Days</option>
            <option value={30}>Last 30 Days</option>
            <option value={90}>Last 90 Days</option>
          </select>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <KpiCard icon={Activity} label="Operational Health" value={`${k.operational_health_score}%`} sub="Composite telemetry score" accent="text-emerald-500" />
        <KpiCard icon={CheckCircle2} label="Batch Success Rate" value={`${k.batch_success_rate_pct}%`} sub={`${k.batch_failures} failures in window`} accent="text-sky-500" />
        <KpiCard icon={AlertTriangle} label="Open Incidents" value={`${k.open_incidents} / ${k.total_incidents}`} sub={`SLA: ${k.sla_compliance_pct ?? 'N/A'}%`} accent="text-amber-500" />
        <KpiCard icon={Cpu} label="Avg CPU / DASD" value={`${k.avg_cpu_util_pct}% / ${k.avg_dasd_util_pct}%`} sub="Across selected LPARs" accent="text-indigo-400" />
        <KpiCard icon={Clock} label="Recoverable Effort" value={`${k.recoverable_hours_monthly} hrs/mo`} sub={`${k.automation_opportunities} automation candidates`} accent="text-violet-400" />
        <KpiCard icon={DollarSign} label="Modelled Annual Value" value={`$${Number(k.potential_annual_value).toLocaleString()}`} sub={`${k.active_findings} findings | ${k.modernization_candidates} apps`} accent="text-brand-500" />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-semibold mb-4">Resource Utilization Trend (CPU / Memory / DASD %)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.charts.resource_utilization}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area type="monotone" dataKey="cpu" stroke="#ff462d" fill="#ff462d" fillOpacity={0.18} name="CPU %" />
                <Area type="monotone" dataKey="dasd" stroke="#38bdf8" fill="#38bdf8" fillOpacity={0.14} name="DASD %" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5">
          <h3 className="text-sm font-semibold mb-4">Daily Incident Volume (Filtered Window)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.charts.incident_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#f59e0b" radius={[4, 4, 0, 0]} name="Incidents" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

const KpiCard: React.FC<{ icon: React.FC<any>; label: string; value: string; sub: string; accent: string }> = ({
  icon: Icon,
  label,
  value,
  sub,
  accent,
}) => (
  <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
    <div className="flex items-center justify-between mb-2">
      <span className="text-xs font-medium text-slate-500 dark:text-slate-400">{label}</span>
      <Icon className={`w-4 h-4 ${accent}`} />
    </div>
    <div className="text-lg font-bold tracking-tight">{value}</div>
    <div className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">{sub}</div>
  </div>
);
