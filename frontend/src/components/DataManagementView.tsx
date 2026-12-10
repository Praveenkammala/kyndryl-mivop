import React, { useEffect, useState } from 'react';
import { Database, Upload } from 'lucide-react';
import { apiFetch } from '../api/client';

export const DataManagementView: React.FC<{ tenantId: string; permissions: string[] }> = ({ tenantId, permissions }) => {
  const [history, setHistory] = useState<any[]>([]);
  const [datasetType, setDatasetType] = useState('incidents');
  const [uploadRes, setUploadRes] = useState<any>(null);
  const [err, setErr] = useState('');

  const canWrite = permissions.includes('*') || permissions.includes('write:data');

  const loadHistory = () => {
    apiFetch('/ingestion/history', {}, tenantId).then((r) => setHistory(r.items || []));
  };

  useEffect(() => {
    loadHistory();
  }, [tenantId]);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setErr('');
    setUploadRes(null);
    const fd = new FormData();
    fd.append('file', file);
    fd.append('dataset_type', datasetType);
    fd.append('is_simulated', 'true');
    try {
      const res = await apiFetch('/ingestion/upload', { method: 'POST', body: fd }, tenantId);
      setUploadRes(res);
      loadHistory();
    } catch (ex: any) {
      setErr(ex.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold flex items-center gap-2">
          <Database className="w-5 h-5 text-sky-400" />
          Data Management, Validation & Quality Scoring
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Ingest CSV, JSON, TXT, or Mainframe SYSOUT/log files with schema validation, deduplication, and lineage tracking.
        </p>
      </div>

      {canWrite && (
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 flex flex-wrap items-center gap-4">
          <select
            value={datasetType}
            onChange={(e) => setDatasetType(e.target.value)}
            className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2"
          >
            <option value="incidents">Incidents (CSV / JSON / LOG)</option>
            <option value="infrastructure_metrics">Infrastructure Metrics (CSV / JSON)</option>
          </select>

          <label className="cursor-pointer flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold">
            <Upload className="w-4 h-4" />
            <span>Upload Operational Dataset</span>
            <input type="file" accept=".csv,.json,.txt,.log" onChange={handleUpload} className="hidden" />
          </label>

          {uploadRes && (
            <div className="text-xs text-emerald-400">
              Imported <strong>{uploadRes.filename}</strong> — Valid: {uploadRes.valid_rows}/{uploadRes.total_rows} | Duplicates: {uploadRes.duplicate_rows} | Quality Score: <strong>{uploadRes.quality_score}%</strong>
            </div>
          )}
          {err && <div className="text-xs text-red-400">{err}</div>}
        </div>
      )}

      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl overflow-x-auto">
        <table className="w-full text-xs text-left">
          <thead className="bg-slate-100 dark:bg-slate-800/80 text-slate-500 dark:text-slate-300 uppercase">
            <tr>
              <th className="p-3">File</th>
              <th className="p-3">Dataset</th>
              <th className="p-3">Valid / Total</th>
              <th className="p-3">Duplicates</th>
              <th className="p-3">Quality Score</th>
              <th className="p-3">Uploaded By</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
            {history.length === 0 ? (
              <tr>
                <td colSpan={6} className="p-4 text-center text-slate-400">No external files uploaded yet (seed data loaded directly).</td>
              </tr>
            ) : history.map((h) => (
              <tr key={h.id}>
                <td className="p-3 font-semibold">{h.filename}</td>
                <td className="p-3">{h.dataset_type}</td>
                <td className="p-3">{h.valid_rows} / {h.total_rows}</td>
                <td className="p-3">{h.duplicate_rows}</td>
                <td className="p-3 font-bold text-emerald-500">{h.quality_score}%</td>
                <td className="p-3 text-slate-400">{h.uploaded_by}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
