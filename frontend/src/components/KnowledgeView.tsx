import React, { useEffect, useState } from 'react';
import { BookOpen, Send, Upload } from 'lucide-react';
import { apiFetch } from '../api/client';

export const KnowledgeView: React.FC<{ tenantId: string }> = ({ tenantId }) => {
  const [docs, setDocs] = useState<any[]>([]);
  const [question, setQuestion] = useState('How should we troubleshoot an S0C7 or S322 batch ABEND in JES2/DB2?');
  const [domain, setDomain] = useState('');
  const [response, setResponse] = useState<any>(null);
  const [asking, setAsking] = useState(false);
  const [uploadMsg, setUploadMsg] = useState('');

  const loadDocs = () => {
    apiFetch('/knowledge/documents', {}, tenantId).then((r) => setDocs(r.items || []));
  };

  useEffect(() => {
    loadDocs();
  }, [tenantId]);

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;
    setAsking(true);
    try {
      const res = await apiFetch('/knowledge/query', {
        method: 'POST',
        body: JSON.stringify({ question, domain_filter: domain || null, top_k: 4 }),
      }, tenantId);
      setResponse(res);
    } finally {
      setAsking(false);
    }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('domain_tag', domain || 'z/OS');
    try {
      const res = await apiFetch('/knowledge/documents', { method: 'POST', body: fd }, tenantId);
      setUploadMsg(`Indexed '${res.filename}' (${res.chunk_count} chunks).`);
      loadDocs();
    } catch (err: any) {
      setUploadMsg(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold flex items-center gap-2">
          <BookOpen className="w-5 h-5 text-sky-400" />
          AI Knowledge & Research Assistant (RAG)
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400">
          Grounded retrieval over approved Mainframe runbooks (z/OS, JES2, JCL, DB2, CICS, RACF, SMF). Prompt-injection protected.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <form onSubmit={handleAsk} className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 space-y-3">
            <div className="flex gap-2">
              <select
                value={domain}
                onChange={(e) => setDomain(e.target.value)}
                className="text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-2.5 py-2"
              >
                <option value="">All Domains</option>
                <option value="JES2">JES2</option>
                <option value="DB2">DB2</option>
                <option value="SMF">SMF</option>
                <option value="RACF">RACF</option>
                <option value="z/OS">z/OS</option>
              </select>
              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ask a grounded Mainframe operations question..."
                className="flex-1 text-xs rounded-lg border border-slate-300 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2"
              />
              <button
                type="submit"
                disabled={asking}
                className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-brand-600 hover:bg-brand-500 text-white text-xs font-semibold"
              >
                <Send className="w-3.5 h-3.5" />
                {asking ? 'Searching...' : 'Ask'}
              </button>
            </div>
          </form>

          {response && (
            <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 space-y-4">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-sky-400">
                  Confidence: {response.confidence} • Provider: {response.provider}
                </span>
                <span className={`px-2 py-0.5 rounded font-semibold ${response.grounded ? 'bg-emerald-500/15 text-emerald-400' : 'bg-amber-500/15 text-amber-400'}`}>
                  {response.grounded ? 'Document-Grounded' : 'Insufficient Evidence'}
                </span>
              </div>
              <div className="text-xs whitespace-pre-line leading-relaxed">{response.answer}</div>
              {response.citations?.length > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-200 dark:border-slate-800">
                  <div className="text-xs font-semibold text-slate-400">Source Citations:</div>
                  {response.citations.map((c: any) => (
                    <div key={c.chunk_id} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800/60 text-[11px]">
                      <div className="font-semibold text-sky-400">{c.filename} ({c.domain}) — Relevance {c.similarity_score}</div>
                      <div className="text-slate-400 mt-1">{c.excerpt}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Document Library */}
        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold">Indexed Documents ({docs.length})</h3>
            <label className="cursor-pointer flex items-center gap-1 px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-xs text-white">
              <Upload className="w-3.5 h-3.5" />
              <span>Upload</span>
              <input type="file" accept=".pdf,.txt,.md,.docx,.csv" onChange={handleUpload} className="hidden" />
            </label>
          </div>
          {uploadMsg && <div className="text-[11px] text-emerald-400">{uploadMsg}</div>}
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {docs.map((d) => (
              <div key={d.id} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800/60 text-xs">
                <div className="font-semibold truncate">{d.filename}</div>
                <div className="text-[11px] text-slate-400">{d.domain_tag} • {d.chunk_count} chunks • {d.doc_type.toUpperCase()}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
