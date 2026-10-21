'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import { AIInsightsOverview } from '@/types/finance';
import {
  Sparkles,
  ShieldAlert,
  GitCompare,
  MessageSquare,
  AlertTriangle,
  CheckCircle2,
  Clock,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  Loader2,
  DollarSign,
  Activity,
  Layers,
  ChevronRight,
} from 'lucide-react';

export default function AIInsightsPage() {
  const [data, setData] = useState<AIInsightsOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        setLoading(true);
        const res = await api.getAIInsightsOverview();
        setData(res);
      } catch (err: any) {
        setError(err.message || 'Failed to load AI Insights overview.');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="flex-1 flex flex-col bg-[#F6F8FC]">
        <Header title="AI Financial Intelligence" subtitle="Intelligent Auditing, Anomaly Detection & What-If Simulations" />
        <main className="p-8 flex items-center justify-center">
          <div className="flex items-center gap-2 text-slate-500">
            <Loader2 className="w-5 h-5 animate-spin text-[#172C4D]" />
            <span className="text-sm">Synthesizing real-time financial intelligence…</span>
          </div>
        </main>
      </div>
    );
  }

  const kpis = data?.audit_kpis;
  const currency = data?.currency || 'USD';

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="AI Financial Intelligence Platform"
        subtitle="Explainable Financial Auditing, What-If Impact Simulations & Conversational Analysis"
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* ── Top Hero Banner ── */}
        <div className="rounded-2xl bg-gradient-to-r from-[#172C4D] via-[#1E3A67] to-[#172C4D] p-6 text-white shadow-md relative overflow-hidden">
          <div className="relative z-10 max-w-2xl">
            <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-blue-500/20 text-blue-300 text-[10px] font-semibold uppercase tracking-wider mb-3">
              <Sparkles className="w-3 h-3" />
              <span>Phase 2 Intelligence Engine</span>
            </div>
            <h2 className="text-xl font-bold tracking-tight text-white">
              Explainable Decision Support for {data?.company_name}
            </h2>
            <p className="text-xs text-slate-300 mt-1 leading-relaxed">
              LedgerLens analyzes posted double-entry journals, identifies statistical anomalies, simulates hypothetical
              reversal impacts, and models future business decisions without mutating your General Ledger.
            </p>
            <div className="flex items-center gap-3 mt-4">
              <Link
                href="/smart-audit"
                className="px-4 py-2 rounded-lg text-xs font-semibold bg-white text-[#172C4D] hover:bg-slate-100 transition-colors flex items-center gap-1.5 shadow-sm"
              >
                <ShieldAlert className="w-3.5 h-3.5" />
                <span>Open Smart Audit</span>
              </Link>
              <Link
                href="/financial-twin"
                className="px-4 py-2 rounded-lg text-xs font-semibold bg-blue-600 hover:bg-blue-500 text-white transition-colors flex items-center gap-1.5 shadow-sm"
              >
                <GitCompare className="w-3.5 h-3.5" />
                <span>Simulate What-If</span>
              </Link>
              <Link
                href="/ask-finsight"
                className="px-4 py-2 rounded-lg text-xs font-semibold bg-[#101F37] hover:bg-[#152847] border border-blue-400/30 text-blue-200 transition-colors flex items-center gap-1.5"
              >
                <MessageSquare className="w-3.5 h-3.5" />
                <span>Ask FinSight</span>
              </Link>
            </div>
          </div>
        </div>

        {/* ── KPI Cards ── */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Total Audit Flags</span>
              <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
                <ShieldAlert className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold text-[#172C4D]">{kpis?.total_findings || 0}</span>
              <span className="text-[10px] text-slate-400">flagged items</span>
            </div>
            <p className="text-[11px] text-slate-500 mt-1">
              {kpis?.high_severity_count || 0} high · {kpis?.medium_severity_count || 0} medium severity
            </p>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Review Queue</span>
              <div className="w-8 h-8 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center">
                <Clock className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold text-amber-600">{kpis?.unreviewed_count || 0}</span>
              <span className="text-[10px] text-slate-400">pending audit review</span>
            </div>
            <p className="text-[11px] text-slate-500 mt-1">
              {kpis?.under_review_count || 0} currently under investigation
            </p>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Exposure Under Review</span>
              <div className="w-8 h-8 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center">
                <DollarSign className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold text-[#172C4D]">
                {currency} {Number(kpis?.potential_exposure_amount || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </span>
            </div>
            <p className="text-[11px] text-slate-400 mt-1">Estimated conditional value of open flags</p>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm">
            <div className="flex items-center justify-between">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Digital Twin Models</span>
              <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
                <GitCompare className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold text-emerald-600">
                {data?.recent_simulations?.length || 0}
              </span>
              <span className="text-[10px] text-slate-400">scenarios evaluated</span>
            </div>
            <p className="text-[11px] text-slate-500 mt-1">Zero real ledger mutation guaranteed</p>
          </div>
        </div>

        {/* ── Feature Cards Grid ── */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Card 1: LedgerLens Smart Audit */}
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-sm flex flex-col justify-between">
            <div>
              <div className="w-10 h-10 rounded-xl bg-blue-50 text-blue-700 flex items-center justify-center mb-4">
                <ShieldAlert className="w-5 h-5" />
              </div>
              <h3 className="text-sm font-bold text-[#172C4D]">LedgerLens Smart Audit</h3>
              <p className="text-xs text-slate-500 mt-1.5 leading-relaxed">
                Automated detection of duplicate transactions, statistical expense outliers (IQR & MAD),
                unusual reversals, and period-end cutoff concentrations.
              </p>
              <div className="mt-4 p-3 rounded-lg bg-slate-50 border border-[#E6EBF2] space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-500">Unreviewed:</span>
                  <span className="font-semibold text-slate-800">{kpis?.unreviewed_count || 0}</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-500">Confirmed Issues:</span>
                  <span className="font-semibold text-rose-600">{kpis?.confirmed_issues_count || 0}</span>
                </div>
              </div>
            </div>
            <Link
              href="/smart-audit"
              className="mt-5 text-xs font-semibold text-blue-600 hover:text-blue-700 flex items-center gap-1 group"
            >
              <span>Launch Smart Audit Workspace</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
            </Link>
          </div>

          {/* Card 2: Financial Digital Twin */}
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-sm flex flex-col justify-between">
            <div>
              <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-700 flex items-center justify-center mb-4">
                <GitCompare className="w-5 h-5" />
              </div>
              <h3 className="text-sm font-bold text-[#172C4D]">Financial Digital Twin</h3>
              <p className="text-xs text-slate-500 mt-1.5 leading-relaxed">
                Interactive What-If simulation engine. Test capital purchases, debt financing, revenue shifts,
                and cost reductions with immediate balance sheet and ratio impact analysis.
              </p>
              <div className="mt-4 p-3 rounded-lg bg-slate-50 border border-[#E6EBF2] space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-500">Supported Scenarios:</span>
                  <span className="font-semibold text-slate-800">10 Pre-built models</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-500">Equation Verification:</span>
                  <span className="font-semibold text-emerald-600">Assets = Liab + Equity</span>
                </div>
              </div>
            </div>
            <Link
              href="/financial-twin"
              className="mt-5 text-xs font-semibold text-blue-600 hover:text-blue-700 flex items-center gap-1 group"
            >
              <span>Explore What-If Scenarios</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
            </Link>
          </div>

          {/* Card 3: Ask FinSight AI */}
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-sm flex flex-col justify-between">
            <div>
              <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-700 flex items-center justify-center mb-4">
                <MessageSquare className="w-5 h-5" />
              </div>
              <h3 className="text-sm font-bold text-[#172C4D]">Ask FinSight AI</h3>
              <p className="text-xs text-slate-500 mt-1.5 leading-relaxed">
                Natural financial query engine supporting English & Roman Urdu. Ask about profit changes,
                top expense drivers, cash liquidity, and audit status with full report citations.
              </p>
              <div className="mt-4 p-3 rounded-lg bg-slate-50 border border-[#E6EBF2] space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-500">Language Support:</span>
                  <span className="font-semibold text-slate-800">English + Roman Urdu</span>
                </div>
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-500">Security Architecture:</span>
                  <span className="font-semibold text-emerald-600">Company-Scoped Tools</span>
                </div>
              </div>
            </div>
            <Link
              href="/ask-finsight"
              className="mt-5 text-xs font-semibold text-blue-600 hover:text-blue-700 flex items-center gap-1 group"
            >
              <span>Open Financial Assistant</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
            </Link>
          </div>
        </div>

        {/* ── Financial Health Rules Checklist ── */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4 border-b border-[#E6EBF2] pb-3">
            <div>
              <h3 className="text-sm font-bold text-[#172C4D]">Rule-Based Financial Health Indicators</h3>
              <p className="text-xs text-slate-500">Deterministic checks evaluated against current financial performance</p>
            </div>
            <span className="px-2.5 py-1 rounded-full text-[10px] font-semibold bg-slate-100 text-slate-700">
              {data?.health_indicators?.length || 0} Active Checks
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {data?.health_indicators?.map((item) => (
              <div
                key={item.id}
                className="p-3.5 rounded-lg border border-[#E6EBF2] flex items-start gap-3 bg-slate-50/50"
              >
                <div className="mt-0.5 shrink-0">
                  {item.status === 'FAVORABLE' ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                  ) : item.status === 'CAUTION' ? (
                    <AlertTriangle className="w-4 h-4 text-amber-500" />
                  ) : item.status === 'UNFAVORABLE' ? (
                    <AlertTriangle className="w-4 h-4 text-rose-500" />
                  ) : (
                    <Activity className="w-4 h-4 text-slate-400" />
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <h4 className="text-xs font-bold text-[#172C4D] truncate">{item.title}</h4>
                    <span
                      className={`text-[9px] px-1.5 py-0.5 rounded font-semibold ${
                        item.status === 'FAVORABLE'
                          ? 'bg-emerald-100 text-emerald-800'
                          : item.status === 'CAUTION'
                          ? 'bg-amber-100 text-amber-800'
                          : item.status === 'UNFAVORABLE'
                          ? 'bg-rose-100 text-rose-800'
                          : 'bg-slate-200 text-slate-700'
                      }`}
                    >
                      {item.status}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-600 mt-1 leading-snug">{item.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}

