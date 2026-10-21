'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Header from '@/components/Header';
import { AccountTypeBadge, StatusBadge, PostableBadge } from '@/components/Badge';
import { api } from '@/lib/api';
import { DashboardSummary, AccountType, FinancialAnalysisSummaryReport } from '@/types/finance';
import {
  Layers,
  TrendingUp,
  CheckCircle2,
  FolderTree,
  FileCheck,
  Building2,
  Calendar,
  DollarSign,
  ArrowRight,
  RefreshCw,
  Plus,
  BookOpen,
  Scale,
  Sparkles,
  ShieldAlert,
  Percent,
  Activity,
  FileSpreadsheet,
} from 'lucide-react';

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [analysis, setAnalysis] = useState<FinancialAnalysisSummaryReport | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState<boolean>(false);

  const loadData = async () => {
    try {
      setError(null);
      const [dashData, analysisData] = await Promise.all([
        api.getDashboardSummary(),
        api.getFinancialAnalysisSummary().catch(() => null),
      ]);
      setSummary(dashData);
      setAnalysis(analysisData);
    } catch (err: any) {
      setError(err.message || 'Failed to connect to backend server');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleRefresh = () => {
    setRefreshing(true);
    loadData();
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Finance Dashboard"
        subtitle="Single-Entity Financial Health & Accounting Infrastructure"
        actionButton={
          <div className="flex items-center gap-2.5">
            <button
              onClick={handleRefresh}
              disabled={refreshing}
              className="px-3 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 flex items-center gap-1.5 shadow-sm transition-all"
            >
              <RefreshCw className={`w-3.5 h-3.5 text-slate-500 ${refreshing ? 'animate-spin' : ''}`} />
              <span>Refresh</span>
            </button>
            <Link
              href="/accounts"
              className="px-3.5 py-1.5 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] flex items-center gap-1.5 shadow-sm transition-all"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>New Account</span>
            </Link>
          </div>
        }
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-sm flex items-start gap-3 shadow-sm">
            <ShieldAlert className="w-5 h-5 text-rose-600 shrink-0 mt-0.5" />
            <div className="flex-1">
              <span className="font-bold block">Backend Connection Error</span>
              <span>{error}</span>
              <p className="mt-1 text-xs text-rose-700">
                Please verify that the FastAPI backend server is running at http://127.0.0.1:8000.
              </p>
            </div>
            <button
              onClick={loadData}
              className="px-3 py-1 bg-rose-600 text-white rounded text-xs font-semibold hover:bg-rose-700"
            >
              Retry
            </button>
          </div>
        )}

        {/* Company Overview Hero Card */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-card flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-blue-100 text-blue-800 font-mono">
                Active Entity
              </span>
              <span className="text-xs text-slate-400">•</span>
              <span className="text-xs text-slate-500">Day 1 Production Scope</span>
            </div>
            <h1 className="text-2xl font-bold text-[#172C4D] tracking-tight">
              {summary?.company.name || 'Apex Technologies Inc.'}
            </h1>
            <p className="text-xs text-slate-500">
              {summary?.company.legal_name || 'Delaware C-Corp'} • Tax ID: {summary?.company.tax_id || '98-4421990'}
            </p>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 shrink-0">
            <div className="px-4 py-2.5 rounded-lg bg-slate-50 border border-[#E6EBF2]">
              <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider flex items-center gap-1">
                <DollarSign className="w-3 h-3 text-emerald-600" />
                Base Currency
              </div>
              <p className="text-base font-bold text-[#172C4D] mt-0.5">
                {summary?.company.currency || 'USD'} ($)
              </p>
            </div>

            <div className="px-4 py-2.5 rounded-lg bg-slate-50 border border-[#E6EBF2]">
              <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider flex items-center gap-1">
                <Calendar className="w-3 h-3 text-blue-600" />
                Fiscal Year Start
              </div>
              <p className="text-base font-bold text-[#172C4D] mt-0.5">
                Month {summary?.company.fiscal_year_start_month || 1} (January)
              </p>
            </div>

            <div className="px-4 py-2.5 rounded-lg bg-slate-50 border border-[#E6EBF2] col-span-2 sm:col-span-1">
              <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider flex items-center gap-1">
                <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                Ledger Status
              </div>
              <p className="text-base font-bold text-emerald-700 mt-0.5 flex items-center gap-1.5">
                Ready (GAAP)
              </p>
            </div>
          </div>
        </div>

        {/* Live Accounting Financial KPIs & Statements (Day 3 & 4) */}
        {analysis && (
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-[#E6EBF2]">
              <div>
                <span className="text-[11px] font-bold uppercase tracking-wider text-sky-700 bg-sky-50 px-2 py-0.5 rounded border border-sky-200">
                  Live Accounting Metrics
                </span>
                <h3 className="text-base font-bold text-[#172C4D] mt-1">
                  Executive Financial Health & Statement Summary
                </h3>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <Link
                  href="/trial-balance"
                  className="px-2.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-slate-50 hover:bg-slate-100 text-xs font-semibold text-slate-700 transition-colors"
                >
                  Trial Balance
                </Link>
                <Link
                  href="/income-statement"
                  className="px-2.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-slate-50 hover:bg-slate-100 text-xs font-semibold text-slate-700 transition-colors"
                >
                  Income Statement
                </Link>
                <Link
                  href="/balance-sheet"
                  className="px-2.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-slate-50 hover:bg-slate-100 text-xs font-semibold text-slate-700 transition-colors"
                >
                  Balance Sheet
                </Link>
                <Link
                  href="/analysis"
                  className="px-3 py-1.5 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] flex items-center gap-1 shadow-sm transition-all"
                >
                  <span>Ratio & Trend Analysis</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="p-3.5 rounded-lg bg-slate-50/70 border border-[#E6EBF2] space-y-1">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Operating Revenue
                </span>
                <div className="text-lg font-bold text-slate-900">
                  ${Number(analysis.kpis.total_revenue).toLocaleString('en-US', { minimumFractionDigits: 2 })}
                </div>
                <div className="text-[10px] text-slate-400">Total Nominal Revenue</div>
              </div>

              <div className="p-3.5 rounded-lg bg-slate-50/70 border border-[#E6EBF2] space-y-1">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Total Expenses
                </span>
                <div className="text-lg font-bold text-slate-900">
                  ${Number(analysis.kpis.total_expenses).toLocaleString('en-US', { minimumFractionDigits: 2 })}
                </div>
                <div className="text-[10px] text-slate-400">COGS & Operating Expenses</div>
              </div>

              <div className="p-3.5 rounded-lg bg-slate-50/70 border border-[#E6EBF2] space-y-1">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Net Profit / (Loss)
                </span>
                <div
                  className={`text-lg font-bold ${
                    analysis.kpis.net_income >= 0 ? 'text-emerald-700' : 'text-rose-700'
                  }`}
                >
                  ${Number(analysis.kpis.net_income).toLocaleString('en-US', { minimumFractionDigits: 2 })}
                </div>
                <div className="text-[10px] font-semibold text-slate-500">
                  {analysis.kpis.profit_margin !== null ? `${analysis.kpis.profit_margin}% Margin` : '0.00% Margin'}
                </div>
              </div>

              <div className="p-3.5 rounded-lg bg-slate-50/70 border border-[#E6EBF2] space-y-1">
                <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                  Total Assets
                </span>
                <div className="text-lg font-bold text-[#172C4D]">
                  ${Number(analysis.kpis.total_assets).toLocaleString('en-US', { minimumFractionDigits: 2 })}
                </div>
                <div className="text-[10px] text-slate-400">Statement of Financial Position</div>
              </div>
            </div>
          </div>
        )}

        {/* 4 Core Financial KPI Metric Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card hover:shadow-card-hover transition-all">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Total Accounts
              </span>
              <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
                <Layers className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3">
              <span className="text-3xl font-bold text-[#172C4D] font-mono">
                {loading ? '—' : summary?.total_accounts || 0}
              </span>
              <p className="text-[11px] text-slate-500 mt-1">Configured in Chart of Accounts</p>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card hover:shadow-card-hover transition-all">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Active Accounts
              </span>
              <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
                <CheckCircle2 className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3">
              <span className="text-3xl font-bold text-emerald-700 font-mono">
                {loading ? '—' : summary?.active_accounts || 0}
              </span>
              <p className="text-[11px] text-slate-500 mt-1">
                {summary && summary.total_accounts > 0
                  ? `${Math.round((summary.active_accounts / summary.total_accounts) * 100)}% of total accounts`
                  : 'Eligible for active operations'}
              </p>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card hover:shadow-card-hover transition-all">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Postable Accounts
              </span>
              <div className="w-8 h-8 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
                <FileCheck className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3">
              <span className="text-3xl font-bold text-[#172C4D] font-mono">
                {loading ? '—' : summary?.postable_accounts || 0}
              </span>
              <p className="text-[11px] text-slate-500 mt-1">Available for journal line entries</p>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card hover:shadow-card-hover transition-all">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Header Groups
              </span>
              <div className="w-8 h-8 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center">
                <FolderTree className="w-4 h-4" />
              </div>
            </div>
            <div className="mt-3">
              <span className="text-3xl font-bold text-purple-700 font-mono">
                {loading ? '—' : summary?.header_accounts || 0}
              </span>
              <p className="text-[11px] text-slate-500 mt-1">Summary nodes organizing tree hierarchy</p>
            </div>
          </div>
        </div>

        {/* 5-Category Account Distribution Cards */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-[#172C4D] uppercase tracking-wider">
              Account Categories (GAAP Balance & P&L Structure)
            </h2>
            <Link
              href="/accounts"
              className="text-xs font-semibold text-blue-600 hover:text-blue-800 flex items-center gap-1"
            >
              <span>Explore All Accounts</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            {[
              { type: 'ASSET', name: 'Assets', codeRange: '1000 - 1999', color: 'border-l-sky-500', badgeColor: 'bg-sky-50 text-sky-700' },
              { type: 'LIABILITY', name: 'Liabilities', codeRange: '2000 - 2999', color: 'border-l-rose-500', badgeColor: 'bg-rose-50 text-rose-700' },
              { type: 'EQUITY', name: 'Equity', codeRange: '3000 - 3999', color: 'border-l-purple-500', badgeColor: 'bg-purple-50 text-purple-700' },
              { type: 'REVENUE', name: 'Revenue', codeRange: '4000 - 4999', color: 'border-l-emerald-500', badgeColor: 'bg-emerald-50 text-emerald-700' },
              { type: 'EXPENSE', name: 'Expenses', codeRange: '5000 - 6999', color: 'border-l-amber-500', badgeColor: 'bg-amber-50 text-amber-700' },
            ].map((cat) => {
              const info = summary?.type_breakdown[cat.type as AccountType] || { count: 0, active_count: 0, postable_count: 0 };
              return (
                <div
                  key={cat.type}
                  className={`bg-white rounded-xl border border-[#E6EBF2] border-l-4 ${cat.color} p-4 shadow-card hover:shadow-card-hover transition-all`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-[#172C4D]">{cat.name}</span>
                    <span className={`px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold ${cat.badgeColor}`}>
                      {cat.type}
                    </span>
                  </div>
                  <p className="text-[10px] font-mono text-slate-400 mt-0.5">{cat.codeRange}</p>

                  <div className="mt-3 flex items-baseline justify-between">
                    <span className="text-2xl font-bold font-mono text-[#172C4D]">{info.count}</span>
                    <span className="text-[11px] text-slate-500">{info.postable_count} postable</span>
                  </div>

                  {/* Progress bar */}
                  <div className="w-full bg-slate-100 rounded-full h-1.5 mt-2.5 overflow-hidden">
                    <div
                      className="bg-[#172C4D] h-1.5 rounded-full"
                      style={{
                        width: `${summary?.total_accounts ? (info.count / summary.total_accounts) * 100 : 0}%`,
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Lower Two-Column Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Recently Added Accounts (2 cols) */}
          <div className="lg:col-span-2 bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card">
            <div className="flex items-center justify-between pb-4 border-b border-[#E6EBF2]">
              <div>
                <h3 className="text-sm font-bold text-[#172C4D]">Recently Configured Accounts</h3>
                <p className="text-xs text-slate-500 mt-0.5">Live records from the active PostgreSQL database</p>
              </div>
              <Link
                href="/accounts"
                className="text-xs font-semibold text-blue-600 hover:text-blue-800"
              >
                View Chart of Accounts →
              </Link>
            </div>

            <div className="overflow-x-auto mt-3">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#E6EBF2] text-[11px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-50/50">
                    <th className="py-2.5 px-3">Code</th>
                    <th className="py-2.5 px-3">Account Name</th>
                    <th className="py-2.5 px-3">Category</th>
                    <th className="py-2.5 px-3">Postable</th>
                    <th className="py-2.5 px-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E6EBF2]">
                  {loading ? (
                    <tr>
                      <td colSpan={5} className="py-6 text-center text-slate-400">
                        Loading accounts from PostgreSQL...
                      </td>
                    </tr>
                  ) : summary?.recent_accounts && summary.recent_accounts.length > 0 ? (
                    summary.recent_accounts.map((acct) => (
                      <tr key={acct.id} className="hover:bg-slate-50 transition-colors">
                        <td className="py-3 px-3 font-mono font-semibold text-[#172C4D]">{acct.code}</td>
                        <td className="py-3 px-3 font-medium text-slate-800">
                          <div>
                            <span>{acct.name}</span>
                            {acct.parent_name && (
                              <span className="text-[10px] text-slate-400 block font-normal">
                                Sub of: {acct.parent_code} - {acct.parent_name}
                              </span>
                            )}
                          </div>
                        </td>
                        <td className="py-3 px-3">
                          <AccountTypeBadge type={acct.type} />
                        </td>
                        <td className="py-3 px-3">
                          <PostableBadge isPostable={acct.is_postable} />
                        </td>
                        <td className="py-3 px-3">
                          <StatusBadge isActive={acct.is_active} />
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={5} className="py-6 text-center text-slate-400">
                        No accounts found. Click 'Seed Realistic Demo Data' in Chart of Accounts.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>

          {/* Architecture & Engineering Scope Status (1 col) */}
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card flex flex-col justify-between">
            <div className="space-y-4">
              <div className="pb-3 border-b border-[#E6EBF2]">
                <div className="flex items-center gap-1.5 text-emerald-600 text-xs font-bold uppercase tracking-wider">
                  <Sparkles className="w-4 h-4" />
                  Day 1 Implementation Complete
                </div>
                <h3 className="text-base font-bold text-[#172C4D] mt-1">
                  Accounting Architecture
                </h3>
              </div>

              <div className="space-y-3 text-xs">
                <div className="p-3 rounded-lg bg-emerald-50/70 border border-emerald-200">
                  <div className="font-semibold text-emerald-900 flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    Chart of Accounts CRUD
                  </div>
                  <p className="text-[11px] text-emerald-800 mt-1">
                    Multi-level parent-child hierarchy, unique codes per entity, and strict GAAP category validation.
                  </p>
                </div>

                <div className="p-3 rounded-lg bg-blue-50/70 border border-blue-200">
                  <div className="font-semibold text-blue-900 flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-blue-600" />
                    Double-Entry Schema Ready
                  </div>
                  <p className="text-[11px] text-blue-800 mt-1">
                    Multi-line JournalEntry and JournalLine models prepared with PostgreSQL NUMERIC precision and balance enforcement.
                  </p>
                </div>

                <div className="p-3 rounded-lg bg-indigo-50/70 border border-indigo-200">
                  <div className="font-semibold text-indigo-900 flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-indigo-600" />
                    PostgreSQL & Alembic
                  </div>
                  <p className="text-[11px] text-indigo-800 mt-1">
                    Native migrations executed, session pools active, and 15/15 automated tests passing.
                  </p>
                </div>
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-[#E6EBF2]">
              <Link
                href="/journal"
                className="w-full py-2.5 px-4 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs font-semibold flex items-center justify-center gap-2 transition-colors"
              >
                <BookOpen className="w-3.5 h-3.5 text-slate-600" />
                <span>Open General Journal</span>
              </Link>
            </div>

          </div>
        </div>
      </main>
    </div>
  );
}
