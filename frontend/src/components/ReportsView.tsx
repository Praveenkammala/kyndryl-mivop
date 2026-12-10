import React, { useEffect, useState } from 'react';
import { FileText, Download } from 'lucide-react';
import { apiFetch, downloadBlob } from '../api/client';

export const ReportsView: React.FC<{ tenantId: string; permissions: string[] }> = ({ tenantId, permissions }) => {
  const [report, setReport] = useState<any>(null);
  const canExport = permissions.includes('*') || permissions.includes('export:reports');

  useEffect(() => {
    apiFetch('/reports/preview', {}, tenantId).then(setReport);
  }, [tenantId]);

  if (!report) return <div className="text-sm text-slate-400">Generating customer value report preview...</div>;

  const es = report.executive_summary;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold flex items-center gap-2">
            <FileText className="w-5 h-5 text-brand-500" />
            Customer Value Report Generator
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Executive-ready summary distinguishing simulated vs actual results ({report.data_classification}).
          </p>
        </div>
        {canExport && (
          <div className="flex items-center gap-2">
            <button
              onClick={() => downloadBlob('/reports/export/pdf', 'mivop_customer_value_report.pdf', tenantId)}
              className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold"
            >
              <Download className="w-4 h-4" /> Export PDF
            </button>
            <button
              onClick={() => downloadBlob('/reports/export/csv', 'mivop_customer_value_report.csv', tenantId)}
              className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold"
            >
              <Download className="w-4 h-4" /> Export CSV
            </button>
          </div>
        )}
      </div>

      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-6 space-y-5">
        <div className="border-b border-slate-200 dark:border-slate-800 pb-4">
          <div className="text-xs font-bold text-amber-400">{report.data_classification}</div>
          <h3 className="text-lg font-bold mt-1">{report.tenant_name} — Mainframe Value Optimization Report</h3>
          <div className="text-xs text-slate-400">Industry: {report.industry} • Generated: {report.generated_at}</div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-xs">
          <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
            <div className="text-slate-400">Total Findings</div>
            <div className="text-lg font-bold">{es.total_findings} ({es.approved_findings} approved)</div>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
            <div className="text-slate-400">Avg SLA Compliance</div>
            <div className="text-lg font-bold">{es.avg_sla_pct ?? 'N/A'}%</div>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
            <div className="text-slate-400">Recoverable Hours</div>
            <div className="text-lg font-bold">{es.total_monthly_hours_recoverable} hrs/mo</div>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
            <div className="text-slate-400">Estimated Annual Value</div>
            <div className="text-lg font-bold text-emerald-500">${Number(es.total_estimated_annual_value).toLocaleString()}</div>
          </div>
        </div>

        <div>
          <h4 className="text-sm font-semibold mb-2">Recommended Improvement Roadmap</h4>
          <div className="space-y-1.5 text-xs">
            {report.roadmap.slice(0, 6).map((r: any, i: number) => (
              <div key={i} className="p-2.5 rounded bg-slate-50 dark:bg-slate-800/60 flex justify-between">
                <span><strong>[{r.priority_tier}]</strong> {r.title}</span>
                <span className="text-slate-400">Score {r.priority_score} • {r.weeks_to_benefit} wks</span>
              </div>
            ))}
          </div>
        </div>

        <div className="text-xs text-slate-400 border-t border-slate-200 dark:border-slate-800 pt-3">
          <strong>Assumptions & Limitations:</strong>
          <ul className="list-disc list-inside mt-1">
            {report.assumptions_and_limitations.map((a: string, i: number) => <li key={i}>{a}</li>)}
          </ul>
        </div>
      </div>
    </div>
  );
};
