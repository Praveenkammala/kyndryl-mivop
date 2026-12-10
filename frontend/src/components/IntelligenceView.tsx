import React, { useEffect, useState } from 'react';
import { BrainCircuit, CheckCircle, XCircle, RefreshCw, ShieldAlert } from 'lucide-react';
import { apiFetch } from '../api/client';

interface Props {
  tenantId: string;
  permissions: string[];
}

export const IntelligenceView: React.FC<Props> = ({ tenantId, permissions }) => {
  const [findings, setFindings] = useState<any[]>([]);
  const [running, setRunning] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');

  const canRun = permissions.includes('*') || permissions.includes('run:analysis');
  const canReview = permissions.includes('*') || permissions.includes('review:findings');

  const loadFindings = () => {
    apiFetch('/intelligence/findings', {}, tenantId).then((res) => setFindings(res.items || []));
  };

  useEffect(() => {
    loadFindings();
  }, [tenantId]);

  const handleAnalyze = async () => {
    setRunning(true);
    setStatusMsg('');
    try {
      const res = await apiFetch('/intelligence/analyze', { method: 'POST' }, tenantId);
      setStatusMsg(`Analysis completed in ${res.duration_ms}ms — ${res.findings_count} findings generated.`);
      loadFindings();
    } catch (e: any) {
      setStatusMsg(e.message);
    } finally {
      setRunning(false);
    }
  };

  const handleReview = async (id: string, decision: 'Approved' | 'Rejected') => {
    await apiFetch(`/intelligence/findings/${id}/review`, {
      method: 'POST',
      body: JSON.stringify({ decision }),
    }, tenantId);
    loadFindings();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-bold flex items-center gap-2">
            <BrainCircuit className="w-5 h-5 text-brand-500" />
            AI-Powered Operational Intelligence
          </h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Cross-source correlation distinguishing Verified Facts, Analytical Inferences, and AI Hypotheses. Human review required.
          </p>
        </div>
        {canRun && (
          <button
            onClick={handleAnalyze}
            disabled={running}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${running ? 'animate-spin' : ''}`} />
            {running ? 'Running Correlation Engine...' : 'Run Full Intelligence Analysis'}
          </button>
        )}
      </div>

      {statusMsg && (
        <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-400">
          {statusMsg}
        </div>
      )}

      <div className="space-y-4">
        {findings.map((f) => (
          <div key={f.id} className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 space-y-3">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="flex flex-wrap items-center gap-2 mb-1">
                  <span className="text-[11px] font-semibold uppercase px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800">{f.module}</span>
                  <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-sky-500/15 text-sky-400">{f.fact_type}</span>
                  <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-400">
                    Confidence: {f.confidence_level} ({Math.round(f.confidence_score * 100)}%)
                  </span>
                  <span className={`text-[11px] font-semibold px-2 py-0.5 rounded ${
                    f.review_status === 'Approved'
                      ? 'bg-emerald-500/15 text-emerald-400'
                      : f.review_status === 'Rejected'
                      ? 'bg-red-500/15 text-red-400'
                      : 'bg-amber-500/15 text-amber-400'
                  }`}>
                    {f.review_status}
                  </span>
                </div>
                <h3 className="text-base font-bold">{f.title}</h3>
              </div>

              {canReview && f.review_status === 'Pending Review' && (
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleReview(f.id, 'Approved')}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium"
                  >
                    <CheckCircle className="w-3.5 h-3.5" /> Approve
                  </button>
                  <button
                    onClick={() => handleReview(f.id, 'Rejected')}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-red-600 text-white text-xs font-medium"
                  >
                    <XCircle className="w-3.5 h-3.5" /> Reject
                  </button>
                </div>
              )}
            </div>

            <p className="text-xs text-slate-600 dark:text-slate-300">{f.description}</p>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
                <div className="font-semibold text-slate-400 mb-1">Affected System & Probable Root Cause</div>
                <div><strong>System:</strong> {f.affected_system}</div>
                <div className="mt-1"><strong>Root Cause:</strong> {f.probable_root_cause}</div>
              </div>
              <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60">
                <div className="font-semibold text-slate-400 mb-1">Operational & Business Impact</div>
                <div><strong>Operational:</strong> {f.operational_impact}</div>
                <div className="mt-1"><strong>Business:</strong> {f.business_impact}</div>
              </div>
            </div>

            <div className="text-xs">
              <div className="font-semibold text-slate-400 mb-1">Supporting Evidence:</div>
              <ul className="list-disc list-inside space-y-0.5 text-slate-600 dark:text-slate-300">
                {f.evidence.map((ev: string, i: number) => (
                  <li key={i}>{ev}</li>
                ))}
              </ul>
            </div>

            <div className="p-3 rounded-lg border border-amber-500/30 bg-amber-500/5 text-xs flex items-start gap-2">
              <ShieldAlert className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
              <div>
                <div><strong>Recommended Action:</strong> {f.recommended_action}</div>
                <div className="text-amber-400 mt-0.5"><strong>Required Human Validation:</strong> {f.required_human_validation}</div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
