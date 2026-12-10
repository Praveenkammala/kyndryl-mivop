import React, { useEffect, useState } from 'react';
import { Settings, Shield, TrendingUp } from 'lucide-react';
import { apiFetch } from '../api/client';

export const AdminView: React.FC<{ tenantId: string }> = ({ tenantId }) => {
  const [aiCfg, setAiCfg] = useState<any>(null);
  const [audit, setAudit] = useState<any[]>([]);
  const [impact, setImpact] = useState<any>(null);

  useEffect(() => {
    apiFetch('/admin/ai-config', {}, tenantId).then(setAiCfg);
    apiFetch('/admin/audit-events?limit=20', {}, tenantId).then((r) => setAudit(r.items || []));
    apiFetch('/impact/summary', {}, tenantId).then(setImpact);
  }, [tenantId]);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold flex items-center gap-2">
          <Settings className="w-5 h-5 text-slate-400" />
          Administration, Security Audit & Business Impact Measurement
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          AI provider status, baseline-vs-assisted impact telemetry, and immutable tenant audit trail.
        </p>
      </div>

      {aiCfg && (
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 text-xs space-y-1">
          <div className="font-semibold text-sm mb-1">AI Provider Configuration</div>
          <div>Active Provider: <strong>{aiCfg.ai_provider}</strong> ({aiCfg.demo_mode ? 'Deterministic Demo Mode' : 'External LLM Active'})</div>
          <div className="text-slate-400">{aiCfg.notice}</div>
        </div>
      )}

      {impact && impact.scenarios?.length > 0 && (
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 space-y-3">
          <h3 className="text-sm font-semibold flex items-center gap-2">
            <TrendingUp className="w-4 h-4 text-emerald-500" />
            Business Impact Measurement (Baseline vs. MIVOP Assisted)
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
              <div className="text-slate-400">Analysis & Report Time Reduction</div>
              <div className="text-lg font-bold text-emerald-500">{impact.totals.time_reduction_pct}%</div>
              <div className="text-[11px] text-slate-400">
                {impact.totals.total_baseline_minutes}m baseline → {impact.totals.total_assisted_minutes}m assisted
              </div>
            </div>
            <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
              <div className="text-slate-400">Measured Engineering Hours Saved</div>
              <div className="text-lg font-bold">{impact.totals.total_measured_hours_saved} hrs</div>
            </div>
            <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
              <div className="text-slate-400">Controlled Scenario Cost Savings</div>
              <div className="text-lg font-bold text-emerald-500">${Number(impact.totals.total_estimated_cost_savings).toLocaleString()}</div>
            </div>
          </div>
          <div className="text-[11px] text-amber-400">{impact.totals.disclaimer}</div>
        </div>
      )}

      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 space-y-3">
        <h3 className="text-sm font-semibold flex items-center gap-2">
          <Shield className="w-4 h-4 text-sky-400" />
          Recent Tenant Audit Events ({audit.length})
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-100 dark:bg-slate-800/80 text-slate-400 uppercase">
              <tr>
                <th className="p-2.5">Timestamp</th>
                <th className="p-2.5">User</th>
                <th className="p-2.5">Action</th>
                <th className="p-2.5">Resource</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {audit.map((ev) => (
                <tr key={ev.id}>
                  <td className="p-2.5 font-mono text-[11px]">{ev.created_at}</td>
                  <td className="p-2.5">{ev.user_email || 'System'}</td>
                  <td className="p-2.5 font-semibold">{ev.action}</td>
                  <td className="p-2.5 text-slate-400">{ev.resource_type}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
