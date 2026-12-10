import React, { useEffect, useState } from 'react';
import { DollarSign, Sliders } from 'lucide-react';
import { apiFetch } from '../api/client';

export const BusinessValueView: React.FC<{ tenantId: string; permissions: string[] }> = ({ tenantId, permissions }) => {
  const [valData, setValData] = useState<any>(null);
  const [prioData, setPrioData] = useState<any>(null);
  const [assumptions, setAssumptions] = useState<any>({ labor_rate_hourly: 95, msu_monthly_cost: 420, currency: 'USD' });
  const [saving, setSaving] = useState(false);

  const canEditAssumptions = permissions.includes('*') || permissions.includes('write:value_assumptions');

  const loadAll = () => {
    apiFetch('/value/opportunities', {}, tenantId).then(setValData);
    apiFetch('/value/prioritization', {}, tenantId).then(setPrioData);
    apiFetch('/value/assumptions', {}, tenantId).then((a) => setAssumptions(a));
  };

  useEffect(() => {
    loadAll();
  }, [tenantId]);

  const handleUpdateAssumptions = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await apiFetch('/value/assumptions', {
        method: 'PUT',
        body: JSON.stringify({
          labor_rate_hourly: assumptions.labor_rate_hourly ? Number(assumptions.labor_rate_hourly) : null,
          msu_monthly_cost: assumptions.msu_monthly_cost ? Number(assumptions.msu_monthly_cost) : null,
          currency: assumptions.currency || 'USD',
        }),
      }, tenantId);
      loadAll();
    } finally {
      setSaving(false);
    }
  };

  if (!valData || !prioData) return <div className="text-sm text-slate-400">Calculating business value & prioritization...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold flex items-center gap-2">
          <DollarSign className="w-5 h-5 text-emerald-500" />
          Mainframe Business Value Discovery & Prioritization
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Transparent, formula-driven conversion of technical findings into measurable labor & infrastructure savings.
        </p>
      </div>

      {/* Cost Assumptions Form */}
      <form onSubmit={handleUpdateAssumptions} className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 flex flex-wrap items-end gap-4">
        <div>
          <label className="block text-[11px] text-slate-400 mb-1">Fully Loaded Labor Rate ($/hr)</label>
          <input
            type="number"
            step="0.5"
            disabled={!canEditAssumptions}
            value={assumptions.labor_rate_hourly ?? ''}
            onChange={(e) => setAssumptions({ ...assumptions, labor_rate_hourly: e.target.value })}
            placeholder="Insufficient data if blank"
            className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-1.5 w-44"
          />
        </div>
        <div>
          <label className="block text-[11px] text-slate-400 mb-1">Monthly MSU Unit Cost ($/MSU)</label>
          <input
            type="number"
            step="1"
            disabled={!canEditAssumptions}
            value={assumptions.msu_monthly_cost ?? ''}
            onChange={(e) => setAssumptions({ ...assumptions, msu_monthly_cost: e.target.value })}
            className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-1.5 w-44"
          />
        </div>
        {canEditAssumptions && (
          <button
            type="submit"
            disabled={saving}
            className="px-4 py-1.5 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold"
          >
            {saving ? 'Recalculating...' : 'Recalculate Business Value'}
          </button>
        )}
        <div className="ml-auto text-right">
          <div className="text-[11px] text-slate-400">Total Modelled Annual Value</div>
          <div className="text-lg font-bold text-emerald-500">
            ${Number(valData.summary.total_annual_value).toLocaleString()}/yr
          </div>
        </div>
      </form>

      {/* Value Opportunities Table */}
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-xs text-left">
          <thead className="bg-slate-100 dark:bg-slate-800/80 text-slate-500 dark:text-slate-300 uppercase">
            <tr>
              <th className="p-3">Opportunity</th>
              <th className="p-3">Classification</th>
              <th className="p-3">Hours Saved / Mo</th>
              <th className="p-3">Annual Value</th>
              <th className="p-3">Transparent Calculation Methodology</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
            {valData.items.map((item: any) => (
              <tr key={item.id}>
                <td className="p-3 font-semibold">{item.title}</td>
                <td className="p-3">
                  <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                    item.value_classification === 'Measured Savings' ? 'bg-emerald-500/15 text-emerald-400' : 'bg-sky-500/15 text-sky-400'
                  }`}>{item.value_classification}</span>
                </td>
                <td className="p-3">{item.manual_hours_saved_monthly} hrs</td>
                <td className="p-3 font-bold text-emerald-500">{item.display_value}</td>
                <td className="p-3 text-slate-400 font-mono text-[11px]">{item.calculation_methodology}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Prioritization Ranking */}
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 space-y-3">
        <h3 className="text-sm font-semibold flex items-center gap-2">
          <Sliders className="w-4 h-4 text-brand-500" />
          Prioritized Opportunity Roadmap (Weighted Scoring)
        </h3>
        <div className="space-y-2">
          {prioData.items.map((r: any) => (
            <div key={r.id} className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60 flex flex-wrap items-center justify-between gap-2 text-xs">
              <div>
                <span className={`mr-2 px-2 py-0.5 rounded text-[10px] font-bold ${
                  r.priority_tier === 'Critical' ? 'bg-red-500/20 text-red-400'
                    : r.priority_tier === 'High' ? 'bg-amber-500/20 text-amber-400'
                    : 'bg-sky-500/20 text-sky-400'
                }`}>{r.priority_tier}</span>
                <span className="font-semibold">{r.finding_title}</span>
              </div>
              <div className="flex items-center gap-4 text-slate-400">
                <span>Score: <strong className="text-slate-200">{r.priority_score}</strong></span>
                <span>TTB: <strong>{r.time_to_benefit_weeks} wks</strong></span>
                <span>Status: <strong>{r.status}</strong></span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
