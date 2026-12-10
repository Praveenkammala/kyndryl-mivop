import React, { useEffect, useState } from 'react';
import { Layers } from 'lucide-react';
import { apiFetch } from '../api/client';

export const BatchView: React.FC<{ tenantId: string }> = ({ tenantId }) => {
  const [data, setData] = useState<any>(null);
  const [search, setSearch] = useState('');

  useEffect(() => {
    apiFetch('/batch/analysis', {}, tenantId).then(setData);
  }, [tenantId]);

  if (!data) return <div className="text-sm text-slate-400">Analyzing JES2/DB2 batch workload history...</div>;

  const jobs = (data.jobs || []).filter((j: any) =>
    j.job_name.toLowerCase().includes(search.toLowerCase()) ||
    j.application.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold flex items-center gap-2">
            <Layers className="w-5 h-5 text-sky-500" />
            Mainframe Batch Workload Intelligence
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Execution history, ABEND patterns, duration creep, and 4HRA window overlap. Read-only advisory (no autonomous JCL edits).
          </p>
        </div>
        <input
          type="text"
          placeholder="Search job or application..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-1.5 w-60"
        />
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Monitored Jobs</div>
          <div className="text-xl font-bold">{data.summary.total_jobs}</div>
        </div>
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Total Executions</div>
          <div className="text-xl font-bold">{data.summary.total_executions}</div>
        </div>
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Success Rate</div>
          <div className="text-xl font-bold text-emerald-500">{data.summary.overall_success_rate_pct}%</div>
        </div>
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4">
          <div className="text-xs text-slate-400">Flagged Jobs</div>
          <div className="text-xl font-bold text-amber-500">{data.summary.jobs_with_flags}</div>
        </div>
      </div>

      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-xs text-left">
          <thead className="bg-slate-100 dark:bg-slate-800/80 text-slate-500 dark:text-slate-300 uppercase">
            <tr>
              <th className="p-3">Job Name</th>
              <th className="p-3">Application</th>
              <th className="p-3">Window</th>
              <th className="p-3">Avg vs Exp (s)</th>
              <th className="p-3">Failure Rate</th>
              <th className="p-3">Duration Trend</th>
              <th className="p-3">ABENDs</th>
              <th className="p-3">Detected Flags</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
            {jobs.map((j: any) => (
              <tr key={j.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/40">
                <td className="p-3 font-mono font-bold">{j.job_name}</td>
                <td className="p-3">{j.application}</td>
                <td className="p-3 font-mono">{j.schedule_window}</td>
                <td className="p-3">{j.avg_duration_sec}s / {j.expected_duration_sec}s</td>
                <td className="p-3">{j.failure_rate_pct}% ({j.failures})</td>
                <td className={`p-3 font-semibold ${j.duration_trend_pct >= 20 ? 'text-amber-400' : 'text-slate-400'}`}>
                  {j.duration_trend_pct > 0 ? `+${j.duration_trend_pct}%` : `${j.duration_trend_pct}%`}
                </td>
                <td className="p-3 font-mono text-red-400">{j.abends.join(', ') || '—'}</td>
                <td className="p-3">
                  <div className="flex flex-wrap gap-1">
                    {j.flags.length ? j.flags.map((fl: string) => (
                      <span key={fl} className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-400 text-[10px] font-semibold">{fl}</span>
                    )) : <span className="text-emerald-500">Nominal</span>}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
