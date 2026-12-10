import React, { useEffect, useState } from 'react';
import { Compass } from 'lucide-react';
import { apiFetch } from '../api/client';

export const ModernizationView: React.FC<{ tenantId: string }> = ({ tenantId }) => {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch('/modernization/assessments', {}, tenantId).then(setData);
  }, [tenantId]);

  if (!data) return <div className="text-sm text-slate-400">Evaluating application modernization strategies...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold flex items-center gap-2">
          <Compass className="w-5 h-5 text-violet-400" />
          Mainframe Modernization Intelligence
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Objective application-level assessment across 5 IBM Z & hybrid strategies. Never defaults to blind cloud migration.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {data.items.map((m: any) => (
          <div key={m.id} className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 space-y-3">
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="text-xs font-mono text-slate-400">{m.app_code} • {m.criticality} • {m.tech_stack}</div>
                <h3 className="text-base font-bold">{m.app_name}</h3>
              </div>
              <span className="px-2.5 py-1 rounded-lg bg-violet-500/15 text-violet-300 text-xs font-semibold">
                {m.strategy}
              </span>
            </div>

            <p className="text-xs text-slate-600 dark:text-slate-300">{m.strategy_rationale}</p>

            <div className="grid grid-cols-3 gap-2 text-xs bg-slate-50 dark:bg-slate-800/60 p-2.5 rounded-lg">
              <div>MSU Share: <strong>{m.msu_share_pct}%</strong></div>
              <div>Value Score: <strong>{m.business_value_score}/100</strong></div>
              <div>Complexity: <strong>{m.complexity_score}/100</strong></div>
            </div>

            {m.technical_constraints.length > 0 && (
              <div className="text-xs">
                <div className="font-semibold text-slate-400">Technical Constraints:</div>
                <ul className="list-disc list-inside text-slate-400">
                  {m.technical_constraints.map((c: string, i: number) => <li key={i}>{c}</li>)}
                </ul>
              </div>
            )}

            {m.missing_information.length > 0 && (
              <div className="text-xs text-amber-400">
                <strong>Missing Info:</strong> {m.missing_information.join('; ')}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
