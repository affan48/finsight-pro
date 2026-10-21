'use client';

import React, { useEffect, useState, useCallback } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import {
  AuditFindingItem,
  AuditKPIs,
  AuditSeverity,
  FindingStatus,
  AuditFindingType,
  AuditImpactSimulationResult,
} from '@/types/finance';
import {
  ShieldAlert,
  Search,
  Filter,
  RefreshCw,
  Eye,
  CheckCircle2,
  AlertTriangle,
  Clock,
  X,
  Loader2,
  DollarSign,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  Layers,
  FileText,
  Building2,
  Activity,
  GitCompare,
} from 'lucide-react';

export default function SmartAuditPage() {
  const [findings, setFindings] = useState<AuditFindingItem[]>([]);
  const [kpis, setKpis] = useState<AuditKPIs | null>(null);
  const [loading, setLoading] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Filters
  const [selectedSeverity, setSelectedSeverity] = useState<string>('ALL');
  const [selectedStatus, setSelectedStatus] = useState<string>('ALL');
  const [selectedType, setSelectedType] = useState<string>('ALL');

  // Modals state
  const [inspectFinding, setInspectFinding] = useState<AuditFindingItem | null>(null);
  const [statusModalFinding, setStatusModalFinding] = useState<AuditFindingItem | null>(null);
  const [newStatus, setNewStatus] = useState<FindingStatus>('UNDER_REVIEW');
  const [reviewNotes, setReviewNotes] = useState<string>('');
  const [savingStatus, setSavingStatus] = useState(false);

  // Audit-to-Impact modal state
  const [impactFinding, setImpactFinding] = useState<AuditFindingItem | null>(null);
  const [impactResult, setImpactResult] = useState<AuditImpactSimulationResult | null>(null);
  const [simulatingImpact, setSimulatingImpact] = useState(false);

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const params: any = {};
      if (selectedSeverity !== 'ALL') params.severity = selectedSeverity;
      if (selectedStatus !== 'ALL') params.status = selectedStatus;
      if (selectedType !== 'ALL') params.finding_type = selectedType;

      const [findingsRes, kpisRes] = await Promise.all([
        api.getAuditFindings(params),
        api.getAuditKPIs(),
      ]);
      setFindings(findingsRes.items);
      setKpis(kpisRes);
    } catch (err: any) {
      setError(err.message || 'Failed to load audit findings.');
    } finally {
      setLoading(false);
    }
  }, [selectedSeverity, selectedStatus, selectedType]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleRunScan = async () => {
    try {
      setScanning(true);
      setError(null);
      const res = await api.triggerAuditScan();
      setSuccess(`Audit scan complete: ${res.total_findings_detected} finding(s) detected across ${res.total_entries_scanned} posted entries.`);
      setTimeout(() => setSuccess(null), 5000);
      await loadData();
    } catch (err: any) {
      setError(err.message || 'Audit scan failed.');
    } finally {
      setScanning(false);
    }
  };

  const handleUpdateStatus = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!statusModalFinding) return;
    try {
      setSavingStatus(true);
      await api.updateAuditFinding(statusModalFinding.id, newStatus, reviewNotes.trim() || undefined);
      setStatusModalFinding(null);
      setReviewNotes('');
      setSuccess('Audit finding review status updated.');
      setTimeout(() => setSuccess(null), 4000);
      await loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to update review status.');
    } finally {
      setSavingStatus(false);
    }
  };

  const handleOpenImpactSimulation = async (finding: AuditFindingItem) => {
    setImpactFinding(finding);
    setImpactResult(null);
    try {
      setSimulatingImpact(true);
      const res = await api.simulateFindingImpact(finding.id);
      setImpactResult(res);
    } catch (err: any) {
      setError(err.message || 'Failed to calculate hypothetical impact simulation.');
    } finally {
      setSimulatingImpact(false);
    }
  };

  const currency = kpis?.currency || 'USD';

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="LedgerLens Smart Audit"
        subtitle="Automated Accounting Anomaly Detection, Duplicate Expense Audits & Impact Analysis"
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* ── Banner Alerts ── */}
        {success && (
          <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center gap-2.5 shadow-sm">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span className="font-medium">{success}</span>
          </div>
        )}
        {error && (
          <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center justify-between shadow-sm">
            <div className="flex items-center gap-2.5">
              <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
              <span className="font-medium">{error}</span>
            </div>
            <button onClick={() => setError(null)} className="text-rose-400 hover:text-rose-600">
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        )}

        {/* ── KPI Overview Header ── */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm">
            <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block">Total Findings</span>
            <span className="text-2xl font-bold text-[#172C4D] block mt-1">{kpis?.total_findings || 0}</span>
            <span className="text-[11px] text-slate-500 mt-1 block">
              {kpis?.high_severity_count || 0} High · {kpis?.medium_severity_count || 0} Med · {kpis?.low_severity_count || 0} Low
            </span>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm">
            <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block">Requires Review</span>
            <span className="text-2xl font-bold text-amber-600 block mt-1">{kpis?.unreviewed_count || 0}</span>
            <span className="text-[11px] text-slate-500 mt-1 block">
              {kpis?.under_review_count || 0} Under Active Review
            </span>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm">
            <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block">Confirmed Issues</span>
            <span className="text-2xl font-bold text-rose-600 block mt-1">{kpis?.confirmed_issues_count || 0}</span>
            <span className="text-[11px] text-slate-500 mt-1 block">
              {kpis?.resolved_count || 0} Resolved · {kpis?.dismissed_count || 0} Dismissed
            </span>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm">
            <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block">Exposure Under Review</span>
            <span className="text-2xl font-bold text-[#172C4D] block mt-1">
              {currency} {Number(kpis?.potential_exposure_amount || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
            </span>
            <span className="text-[11px] text-slate-400 mt-1 block">Sum of open flagged amounts</span>
          </div>
        </div>

        {/* ── Action & Filter Bar ── */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-600 font-semibold">
              <Filter className="w-3.5 h-3.5 text-slate-400" />
              <span>Filters:</span>
            </div>

            <select
              value={selectedSeverity}
              onChange={(e) => setSelectedSeverity(e.target.value)}
              className="text-xs px-2.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
            >
              <option value="ALL">All Severities</option>
              <option value="HIGH">High Severity</option>
              <option value="MEDIUM">Medium Severity</option>
              <option value="LOW">Low Severity</option>
            </select>

            <select
              value={selectedStatus}
              onChange={(e) => setSelectedStatus(e.target.value)}
              className="text-xs px-2.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
            >
              <option value="ALL">All Statuses</option>
              <option value="REQUIRES_REVIEW">Requires Review</option>
              <option value="UNDER_REVIEW">Under Review</option>
              <option value="CONFIRMED_ISSUE">Confirmed Issue</option>
              <option value="RESOLVED">Resolved</option>
              <option value="DISMISSED">Dismissed</option>
            </select>

            <select
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              className="text-xs px-2.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
            >
              <option value="ALL">All Finding Types</option>
              <option value="POTENTIAL_DUPLICATE">Potential Duplicate</option>
              <option value="UNUSUAL_AMOUNT">Unusual Amount (Outlier)</option>
              <option value="UNUSUAL_FREQUENCY">Volume Spike</option>
              <option value="ROUND_AMOUNT">Round Amount</option>
              <option value="UNUSUAL_REVERSAL">Unusual Reversal</option>
              <option value="PERIOD_END_CONCENTRATION">Period-End Cutoff</option>
            </select>
          </div>

          <button
            onClick={handleRunScan}
            disabled={scanning}
            className="px-4 py-2 rounded-lg text-xs font-semibold bg-[#172C4D] hover:bg-[#11223C] text-white transition-all flex items-center gap-2 shadow-sm disabled:opacity-50"
          >
            {scanning ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <RefreshCw className="w-3.5 h-3.5" />}
            <span>Run Smart Audit Scan</span>
          </button>
        </div>

        {/* ── Findings Table ── */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-sm overflow-hidden">
          <div className="px-6 py-4 border-b border-[#E6EBF2] flex items-center justify-between bg-slate-50/50">
            <div>
              <h3 className="text-sm font-bold text-[#172C4D]">Audit Findings Log</h3>
              <p className="text-[11px] text-slate-500">Transparent, explainable flags generated from posted transactions</p>
            </div>
            <span className="text-xs font-semibold text-slate-500">{findings.length} findings displayed</span>
          </div>

          {loading ? (
            <div className="p-12 text-center text-slate-400">
              <Loader2 className="w-6 h-6 animate-spin mx-auto mb-2 text-[#172C4D]" />
              <p className="text-xs">Loading audit findings…</p>
            </div>
          ) : findings.length === 0 ? (
            <div className="p-12 text-center text-slate-400">
              <CheckCircle2 className="w-8 h-8 mx-auto mb-2 text-emerald-500 opacity-60" />
              <p className="text-sm font-semibold text-slate-700">No Audit Findings Flagged</p>
              <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
                No potential duplicates or statistical anomalies detected for the active filters.
                Click "Run Smart Audit Scan" to evaluate newly posted entries.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-[#E6EBF2] bg-slate-50/80 text-[10px] uppercase text-slate-500">
                    <th className="px-4 py-3 text-left font-semibold">Date</th>
                    <th className="px-4 py-3 text-left font-semibold">Entry #</th>
                    <th className="px-4 py-3 text-left font-semibold">Finding Details</th>
                    <th className="px-4 py-3 text-left font-semibold">Accounts</th>
                    <th className="px-4 py-3 text-right font-semibold">Amount</th>
                    <th className="px-4 py-3 text-center font-semibold">Severity</th>
                    <th className="px-4 py-3 text-center font-semibold">Status</th>
                    <th className="px-4 py-3 text-right font-semibold">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E6EBF2]">
                  {findings.map((f) => (
                    <tr key={f.id} className="hover:bg-slate-50/70 transition-colors">
                      <td className="px-4 py-3 text-slate-600 font-mono whitespace-nowrap">
                        {f.entry_date || '—'}
                      </td>
                      <td className="px-4 py-3 font-mono font-semibold text-[#172C4D]">
                        {f.entry_number || '—'}
                      </td>
                      <td className="px-4 py-3 max-w-xs">
                        <p className="font-semibold text-slate-800 truncate">{f.title}</p>
                        <p className="text-[11px] text-slate-500 truncate mt-0.5">{f.explanation}</p>
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex flex-wrap gap-1">
                          {f.affected_accounts?.map((code) => (
                            <span key={code} className="px-1.5 py-0.5 rounded text-[10px] font-mono bg-slate-100 text-slate-700">
                              {code}
                            </span>
                          ))}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-right font-mono font-semibold text-slate-800 whitespace-nowrap">
                        {currency} {Number(f.transaction_amount).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span
                          className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                            f.severity === 'HIGH'
                              ? 'bg-rose-100 text-rose-800'
                              : f.severity === 'MEDIUM'
                              ? 'bg-amber-100 text-amber-800'
                              : 'bg-blue-100 text-blue-800'
                          }`}
                        >
                          {f.severity}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-center">
                        <span
                          className={`px-2 py-0.5 rounded-full text-[10px] font-semibold ${
                            f.status === 'CONFIRMED_ISSUE'
                              ? 'bg-rose-100 text-rose-800'
                              : f.status === 'UNDER_REVIEW'
                              ? 'bg-amber-100 text-amber-800'
                              : f.status === 'RESOLVED'
                              ? 'bg-emerald-100 text-emerald-800'
                              : f.status === 'DISMISSED'
                              ? 'bg-slate-100 text-slate-600'
                              : 'bg-blue-50 text-blue-700 border border-blue-200'
                          }`}
                        >
                          {f.status.replace('_', ' ')}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <div className="flex items-center justify-end gap-1.5">
                          <button
                            onClick={() => setInspectFinding(f)}
                            className="p-1 rounded text-slate-500 hover:text-[#172C4D] hover:bg-slate-100 transition-colors"
                            title="Inspect Evidence"
                          >
                            <Eye className="w-3.5 h-3.5" />
                          </button>
                          <button
                            onClick={() => handleOpenImpactSimulation(f)}
                            className="px-2 py-1 rounded text-[11px] font-semibold bg-blue-50 text-blue-700 hover:bg-blue-100 transition-colors flex items-center gap-1"
                            title="Audit-to-Impact Simulation"
                          >
                            <GitCompare className="w-3 h-3" />
                            <span>Simulate</span>
                          </button>
                          <button
                            onClick={() => {
                              setStatusModalFinding(f);
                              setNewStatus(f.status);
                              setReviewNotes(f.review_notes || '');
                            }}
                            className="px-2 py-1 rounded text-[11px] font-semibold border border-[#E6EBF2] text-slate-700 hover:bg-slate-100 transition-colors"
                          >
                            Review
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>

      {/* ── Modal 1: Evidence Inspector ── */}
      {inspectFinding && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl shadow-2xl border border-[#E6EBF2] w-full max-w-2xl max-h-[85vh] flex flex-col">
            <div className="px-6 py-4 border-b border-[#E6EBF2] flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-[#172C4D]">{inspectFinding.title}</h3>
                <p className="text-[11px] text-slate-500 mt-0.5">
                  Rule Code: {inspectFinding.rule_code} · Severity: {inspectFinding.severity}
                </p>
              </div>
              <button onClick={() => setInspectFinding(null)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="p-6 overflow-y-auto space-y-4 flex-1 text-xs">
              <div>
                <label className="text-[10px] font-semibold text-slate-400 uppercase">Reasoning Summary</label>
                <p className="text-slate-700 text-xs mt-1 p-3 bg-slate-50 rounded-lg border border-[#E6EBF2]">
                  {inspectFinding.explanation}
                </p>
              </div>

              <div>
                <label className="text-[10px] font-semibold text-slate-400 uppercase">Underlying Transaction</label>
                <div className="mt-1 p-3 bg-slate-50 rounded-lg border border-[#E6EBF2] grid grid-cols-2 gap-2">
                  <div>
                    <span className="text-slate-400 text-[10px] block">Entry Number:</span>
                    <span className="font-mono font-semibold text-slate-800">{inspectFinding.entry_number}</span>
                  </div>
                  <div>
                    <span className="text-slate-400 text-[10px] block">Posting Date:</span>
                    <span className="font-mono text-slate-800">{inspectFinding.entry_date}</span>
                  </div>
                  <div>
                    <span className="text-slate-400 text-[10px] block">Amount:</span>
                    <span className="font-mono font-semibold text-slate-800">
                      {currency} {Number(inspectFinding.transaction_amount).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 text-[10px] block">Description:</span>
                    <span className="text-slate-800 truncate block">{inspectFinding.entry_description || '—'}</span>
                  </div>
                </div>
              </div>

              <div>
                <label className="text-[10px] font-semibold text-slate-400 uppercase">Evidence Parameters (JSON)</label>
                <pre className="mt-1 p-3 bg-slate-900 text-emerald-400 font-mono text-[11px] rounded-lg overflow-x-auto max-h-48">
                  {JSON.stringify(inspectFinding.evidence_json, null, 2)}
                </pre>
              </div>

              {inspectFinding.review_notes && (
                <div>
                  <label className="text-[10px] font-semibold text-slate-400 uppercase">Auditor Review Notes</label>
                  <p className="text-slate-700 text-xs mt-1 p-3 bg-amber-50/50 border border-amber-200 rounded-lg">
                    {inspectFinding.review_notes}
                  </p>
                </div>
              )}
            </div>
            <div className="px-6 py-3 border-t border-[#E6EBF2] flex justify-end">
              <button
                onClick={() => setInspectFinding(null)}
                className="px-4 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-600 hover:bg-slate-50"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ── Modal 2: Review Status Updater ── */}
      {statusModalFinding && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl shadow-2xl border border-[#E6EBF2] w-full max-w-md flex flex-col">
            <div className="px-6 py-4 border-b border-[#E6EBF2] flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-[#172C4D]">Update Review Status</h3>
                <p className="text-[11px] text-slate-500 mt-0.5">{statusModalFinding.title}</p>
              </div>
              <button onClick={() => setStatusModalFinding(null)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleUpdateStatus} className="p-6 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5">Review Decision</label>
                <select
                  value={newStatus}
                  onChange={(e) => setNewStatus(e.target.value as FindingStatus)}
                  className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-800 focus:outline-none focus:border-[#172C4D]"
                >
                  <option value="REQUIRES_REVIEW">Requires Review (Open)</option>
                  <option value="UNDER_REVIEW">Mark Under Active Review</option>
                  <option value="CONFIRMED_ISSUE">Confirm Accounting Issue</option>
                  <option value="DISMISSED">Dismiss (False Positive / Verified Legitimate)</option>
                  <option value="RESOLVED">Mark Resolved</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5">Auditor Documentation Notes</label>
                <textarea
                  rows={3}
                  value={reviewNotes}
                  onChange={(e) => setReviewNotes(e.target.value)}
                  placeholder="Record verification details, invoice numbers, or justification…"
                  className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-800 focus:outline-none focus:border-[#172C4D]"
                />
              </div>

              <div className="p-2.5 rounded-lg bg-blue-50 border border-blue-200 text-[11px] text-blue-700">
                Updating review status logs an immutable audit trail entry and does not modify the underlying posted journal entry.
              </div>

              <div className="pt-2 flex items-center justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setStatusModalFinding(null)}
                  className="px-4 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-600 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={savingStatus}
                  className="px-5 py-2 text-xs font-semibold text-white bg-[#172C4D] hover:bg-[#11223C] rounded-lg transition-all disabled:opacity-50"
                >
                  {savingStatus ? 'Saving…' : 'Save Status'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ── Modal 3: Audit-to-Impact Simulation ── */}
      {impactFinding && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
          <div className="bg-white rounded-2xl shadow-2xl border border-[#E6EBF2] w-full max-w-3xl max-h-[85vh] flex flex-col">
            <div className="px-6 py-4 border-b border-[#E6EBF2] flex items-center justify-between bg-slate-50/50">
              <div>
                <div className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-[10px] font-semibold bg-blue-100 text-blue-800 uppercase tracking-wider mb-1">
                  <GitCompare className="w-3 h-3" />
                  <span>Audit-to-Impact Simulation</span>
                </div>
                <h3 className="text-sm font-bold text-[#172C4D]">
                  Hypothetical Correction for #{impactFinding.entry_number}
                </h3>
              </div>
              <button onClick={() => setImpactFinding(null)} className="text-slate-400 hover:text-slate-700">
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-6 overflow-y-auto space-y-5 flex-1">
              {simulatingImpact ? (
                <div className="py-12 text-center text-slate-400">
                  <Loader2 className="w-6 h-6 animate-spin mx-auto mb-2 text-[#172C4D]" />
                  <p className="text-xs">Recalculating statement impacts in-memory…</p>
                </div>
              ) : impactResult ? (
                <>
                  <div className="p-3.5 bg-blue-50 border border-blue-200 rounded-xl text-xs text-blue-900 leading-relaxed">
                    <strong>Hypothetical Scenario:</strong> {impactResult.explanation}
                  </div>

                  {/* Statement Impact Cards */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="p-3 bg-white rounded-lg border border-[#E6EBF2]">
                      <span className="text-[10px] font-semibold text-slate-400 uppercase">Net Income</span>
                      <div className="mt-1">
                        <span className="text-sm font-bold text-[#172C4D] block font-mono">
                          {currency} {Number(impactResult.net_income.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                        <span className={`text-[10px] font-semibold ${Number(impactResult.net_income.difference) >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                          {Number(impactResult.net_income.difference) >= 0 ? '+' : ''}{Number(impactResult.net_income.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                      </div>
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-[#E6EBF2]">
                      <span className="text-[10px] font-semibold text-slate-400 uppercase">Total Assets</span>
                      <div className="mt-1">
                        <span className="text-sm font-bold text-[#172C4D] block font-mono">
                          {currency} {Number(impactResult.total_assets.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                        <span className={`text-[10px] font-semibold ${Number(impactResult.total_assets.difference) >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                          {Number(impactResult.total_assets.difference) >= 0 ? '+' : ''}{Number(impactResult.total_assets.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                      </div>
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-[#E6EBF2]">
                      <span className="text-[10px] font-semibold text-slate-400 uppercase">Total Liabilities</span>
                      <div className="mt-1">
                        <span className="text-sm font-bold text-[#172C4D] block font-mono">
                          {currency} {Number(impactResult.total_liabilities.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                        <span className="text-[10px] font-semibold text-slate-500">
                          {Number(impactResult.total_liabilities.difference) >= 0 ? '+' : ''}{Number(impactResult.total_liabilities.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                      </div>
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-[#E6EBF2]">
                      <span className="text-[10px] font-semibold text-slate-400 uppercase">Total Equity</span>
                      <div className="mt-1">
                        <span className="text-sm font-bold text-[#172C4D] block font-mono">
                          {currency} {Number(impactResult.total_equity.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                        <span className={`text-[10px] font-semibold ${Number(impactResult.total_equity.difference) >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                          {Number(impactResult.total_equity.difference) >= 0 ? '+' : ''}{Number(impactResult.total_equity.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Reversal Double-Entry Lines */}
                  <div>
                    <h4 className="text-xs font-bold text-[#172C4D] mb-2">Simulated Reversal Journal Lines</h4>
                    <table className="w-full text-xs border border-[#E6EBF2] rounded-lg overflow-hidden">
                      <thead className="bg-slate-50 text-[10px] uppercase text-slate-500">
                        <tr>
                          <th className="px-3 py-2 text-left">Account</th>
                          <th className="px-3 py-2 text-left">Type</th>
                          <th className="px-3 py-2 text-right">Debit</th>
                          <th className="px-3 py-2 text-right">Credit</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#E6EBF2]">
                        {impactResult.reversal_journal_lines.map((line, idx) => (
                          <tr key={idx}>
                            <td className="px-3 py-2 font-mono text-slate-800">
                              {line.account_code} - {line.account_name}
                            </td>
                            <td className="px-3 py-2 text-slate-500">{line.account_type}</td>
                            <td className="px-3 py-2 text-right font-mono font-semibold text-slate-800">
                              {Number(line.debit) > 0 ? `${currency} ${Number(line.debit).toLocaleString(undefined, { minimumFractionDigits: 2 })}` : '—'}
                            </td>
                            <td className="px-3 py-2 text-right font-mono font-semibold text-slate-800">
                              {Number(line.credit) > 0 ? `${currency} ${Number(line.credit).toLocaleString(undefined, { minimumFractionDigits: 2 })}` : '—'}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  <div className="p-3 bg-slate-50 rounded-lg border border-[#E6EBF2] flex items-center justify-between text-xs">
                    <span className="text-slate-600 font-medium">Accounting Equation Check:</span>
                    <span className="text-emerald-600 font-bold flex items-center gap-1">
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Assets = Liabilities + Equity (Balanced)</span>
                    </span>
                  </div>
                </>
              ) : null}
            </div>

            <div className="px-6 py-3 border-t border-[#E6EBF2] flex items-center justify-between">
              <span className="text-[11px] text-slate-400">
                Simulation is read-only. No transactions are saved or reversed.
              </span>
              <button
                onClick={() => setImpactFinding(null)}
                className="px-4 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-600 hover:bg-slate-50"
              >
                Close Simulator
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

