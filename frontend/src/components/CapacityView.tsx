import React, { useEffect, useState } from 'react';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import { Gauge } from 'lucide-react';
import { apiFetch } from '../api/client';

export const CapacityView: React.FC<{ tenantId: string }> = ({ tenantId }) => {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch('/capacity/analysis', {}, tenantId).then(setData);
  }, [tenantId]);

  if (!data) return <div className="text-sm text-slate-400">Loading capacity & MSU forecast...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold flex items-center gap-2">
          <Gauge className="w-5 h-5 text-indigo-400" />
          Infrastructure & Capacity Intelligence
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          LPAR CPU, memory, DASD utilization, and OLS linear trend MSU forecasting (guarded against insufficient history).
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {data.environments.map((env: any) => (
          <div key={env.environment_id} className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 space-y-2">
            <div className="flex items-center justify-between">
              <span className="font-bold text-sm">{env.name} ({env.env_type})</span>
              <span className={`text-[11px] font-semibold px-2 py-0.5 rounded ${
                env.status === 'Capacity Risk' ? 'bg-red-500/15 text-red-400'
                  : env.status === 'Underutilized' ? 'bg-amber-500/15 text-amber-400'
                  : 'bg-emerald-500/15 text-emerald-400'
              }`}>{env.status}</span>
            </div>
            <div className="text-xs text-slate-400">{env.hardware_model} • {env.total_msu} MSU Cap</div>
            <div className="grid grid-cols-2 gap-2 text-xs pt-1">
              <div>Avg CPU: <strong>{env.avg_cpu_pct}%</strong></div>
              <div>Peak CPU: <strong>{env.peak_cpu_pct}%</strong></div>
              <div>Avg Mem: <strong>{env.avg_memory_pct}%</strong></div>
              <div>Avg DASD: <strong>{env.avg_dasd_pct}%</strong></div>
            </div>
          </div>
        ))}
      </div>

      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
          <div>
            <h3 className="text-sm font-semibold">12-Month Peak MSU Trend & 3-Month Statistical Forecast</h3>
            <p className="text-xs text-slate-400">
              {data.forecast.forecast_available
                ? `${data.forecast.method} • +${data.forecast.monthly_msu_growth} MSU/month${
                    data.forecast.months_to_90pct_threshold
                      ? ` • Est. ${data.forecast.months_to_90pct_threshold} months to 90% PROD capacity`
                      : ''
                  }`
                : data.forecast.reason}
            </p>
          </div>
        </div>
        {data.forecast.forecast_available && (
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.forecast.points}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                <XAxis dataKey="label" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Line type="monotone" dataKey="actual_msu_peak" stroke="#ff462d" strokeWidth={2} name="Actual Peak MSU" />
                <Line type="monotone" dataKey="forecast_msu_peak" stroke="#38bdf8" strokeDasharray="5 5" strokeWidth={2} name="Forecast MSU" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  );
};
