import React, { useEffect, useState } from 'react';
import { AlertTriangle, GitMerge } from 'lucide-react';
import { apiFetch } from '../api/client';

export const IncidentsView: React.FC<{ tenantId: string }> = ({ tenantId }) => {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch('/incidents/analysis', {}, tenantId).then(setData);
  }, [tenantId]);

  if (!data) return <div className="text-sm text-slate-400">Correlating Mainframe incidents...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-amber-500" />
          Intelligent Incident & Problem Management
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          TF-IDF similarity clustering detects recurring incidents originating from a shared underlying problem.
        </p>
      </div>

      {/* Correlated Problem Clusters */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold flex items-center gap-2">
          <GitMerge className="w-4 h-4 text-brand-500" />
          Correlated Problem Clusters ({data.clusters.length})
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {data.clusters.map((c: any) => (
            <div key={c.cluster_id} className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono font-bold text-brand-500">{c.cluster_id} • {c.subsystem}</span>
                <span className="text-[11px] px-2 py-0.5 rounded bg-sky-500/15 text-sky-400 font-semibold">
                  {c.incident_count}x Incidents • {Math.round(c.similarity_confidence * 100)}% Confidence
                </span>
              </div>
              <div className="text-sm font-semibold">{c.representative_title}</div>
              <p className="text-xs text-slate-500 dark:text-slate-400">{c.problem_hypothesis}</p>
              <div className="text-xs text-emerald-400"><strong>Runbook:</strong> {c.recommended_runbook}</div>
              <div className="text-[11px] text-slate-400">
                Effort consumed: {c.total_manual_effort_hours} hrs | Tickets: {c.incident_keys.slice(0, 6).join(', ')}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Incident Table */}
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-xs text-left">
          <thead className="bg-slate-100 dark:bg-slate-800/80 text-slate-500 dark:text-slate-300 uppercase">
            <tr>
              <th className="p-3">Key</th>
              <th className="p-3">Title</th>
              <th className="p-3">Subsystem</th>
              <th className="p-3">Severity</th>
              <th className="p-3">Status</th>
              <th className="p-3">Effort (min)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
            {data.incidents.slice(0, 25).map((inc: any) => (
              <tr key={inc.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/40">
                <td className="p-3 font-mono font-semibold">{inc.incident_key}</td>
                <td className="p-3">{inc.title}</td>
                <td className="p-3">{inc.subsystem}</td>
                <td className="p-3">
                  <span className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                    inc.severity === 'Critical' ? 'bg-red-500/20 text-red-400'
                      : inc.severity === 'High' ? 'bg-amber-500/20 text-amber-400'
                      : 'bg-slate-500/20 text-slate-300'
                  }`}>{inc.severity}</span>
                </td>
                <td className="p-3">{inc.status}</td>
                <td className="p-3">{inc.manual_effort_minutes}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
