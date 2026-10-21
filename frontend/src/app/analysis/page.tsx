'use client';

import React, { useEffect, useState } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import {
  FinancialAnalysisSummaryReport,
  FinancialRatioReport,
  FinancialTrendsReport,
  PeriodComparisonReport,
  RatioItem,
} from '@/types/finance';
import {
  TrendingUp,
  TrendingDown,
  Calendar,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  AlertTriangle,
  Download,
  FileSpreadsheet,
  Activity,
  Layers,
  ArrowUpRight,
  ArrowDownRight,
  Minus,
  HelpCircle,
  DollarSign,
  PieChart as PieIcon,
  BarChart3,
  ShieldCheck,
  Percent,
} from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  LineChart,
  Line,
} from 'recharts';

export default function AnalysisPage() {
  const [mounted, setMounted] = useState(false);
  const [activeTab, setActiveTab] = useState<'trends' | 'ratios' | 'comparison'>('trends');
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const [summary, setSummary] = useState<FinancialAnalysisSummaryReport | null>(null);
  const [ratioReport, setRatioReport] = useState<FinancialRatioReport | null>(null);
  const [trends, setTrends] = useState<FinancialTrendsReport | null>(null);
  const [comparison, setComparison] = useState<PeriodComparisonReport | null>(null);

  const [exportingPdf, setExportingPdf] = useState(false);
  const [exportingExcel, setExportingExcel] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const fetchData = async (sDate?: string, eDate?: string) => {
    try {
      setLoading(true);
      setError(null);

      const [summaryRes, ratioRes, trendsRes, comparisonRes] = await Promise.all([
        api.getFinancialAnalysisSummary({ start_date: sDate, end_date: eDate }),
        api.getFinancialRatios({ period_start: sDate, period_end: eDate }),
        api.getFinancialTrends(6),
        api.getPeriodComparison({ current_start: sDate, current_end: eDate }),
      ]);

      setSummary(summaryRes);
      setRatioReport(ratioRes);
      setTrends(trendsRes);
      setComparison(comparisonRes);

      if (!startDate && summaryRes.period_start) {
        setStartDate(summaryRes.period_start);
      }
      if (!endDate && summaryRes.period_end) {
        setEndDate(summaryRes.period_end);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch financial analysis data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleApplyDates = () => {
    fetchData(startDate, endDate);
  };

  const handleQuickPreset = (preset: 'MTD' | 'QTD' | 'YTD' | '12M') => {
    const today = new Date();
    const y = today.getFullYear();
    const m = today.getMonth();
    const d = today.getDate();

    let start = new Date(y, m, 1);
    const end = today;

    if (preset === 'MTD') {
      start = new Date(y, m, 1);
    } else if (preset === 'QTD') {
      const qStartMonth = Math.floor(m / 3) * 3;
      start = new Date(y, qStartMonth, 1);
    } else if (preset === 'YTD') {
      start = new Date(y, 0, 1);
    } else if (preset === '12M') {
      start = new Date(y - 1, m, d);
    }

    const fmt = (dt: Date) => dt.toISOString().split('T')[0];
    const sStr = fmt(start);
    const eStr = fmt(end);

    setStartDate(sStr);
    setEndDate(eStr);
    fetchData(sStr, eStr);
  };

  const handleExport = async (type: 'pdf' | 'excel') => {
    try {
      if (type === 'pdf') setExportingPdf(true);
      else setExportingExcel(true);

      const query = new URLSearchParams();
      if (startDate) query.set('period_start', startDate);
      if (endDate) query.set('period_end', endDate);
      const qs = query.toString() ? `?${query.toString()}` : '';

      await api.downloadFile(
        `/exports/ratios/${type}${qs}`,
        `Financial_Ratios_${endDate || 'period'}.${type === 'pdf' ? 'pdf' : 'xlsx'}`
      );
    } catch (err: any) {
      alert(err.message || `Failed to export ${type.toUpperCase()}`);
    } finally {
      if (type === 'pdf') setExportingPdf(false);
      else setExportingExcel(false);
    }
  };

  const formatMoney = (val: string | number, curr: string = 'USD') => {
    const num = Number(val);
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: curr,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(isNaN(num) ? 0 : num);
  };

  const renderHealthBadge = (status: string) => {
    switch (status) {
      case 'FAVORABLE':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <CheckCircle2 className="w-3.5 h-3.5" />
            <span>Favorable</span>
          </span>
        );
      case 'CAUTION':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
            <AlertTriangle className="w-3.5 h-3.5" />
            <span>Caution</span>
          </span>
        );
      case 'UNFAVORABLE':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
            <AlertCircle className="w-3.5 h-3.5" />
            <span>Unfavorable</span>
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-600 border border-slate-200">
            <HelpCircle className="w-3.5 h-3.5" />
            <span>Insufficient Data</span>
          </span>
        );
    }
  };

  const renderRatioStatusBadge = (status: string, label?: string | null) => {
    const text = label || status;
    if (status === 'AVAILABLE') {
      return (
        <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
          {text}
        </span>
      );
    }
    if (status === 'WARNING') {
      return (
        <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-rose-50 text-rose-700 border border-rose-200">
          {text}
        </span>
      );
    }
    return (
      <span className="px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-100 text-slate-500 border border-slate-200">
        {text}
      </span>
    );
  };

  const currency = summary?.currency || 'USD';

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC] min-h-screen">
      <Header
        title="Financial Analysis & Performance"
        subtitle="Executive Ratios, Period Comparative Statements, Health Indicators, and Trend Analytics"
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Date Filter & Control Bar */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm flex flex-col lg:flex-row items-stretch lg:items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2 bg-[#F6F8FC] px-3 py-2 rounded-lg border border-[#E6EBF2]">
              <Calendar className="w-4 h-4 text-slate-500" />
              <label htmlFor="startDate" className="text-xs font-semibold text-slate-600">
                From:
              </label>
              <input
                id="startDate"
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="bg-transparent text-xs font-semibold text-[#172C4D] focus:outline-none cursor-pointer"
              />
            </div>

            <div className="flex items-center gap-2 bg-[#F6F8FC] px-3 py-2 rounded-lg border border-[#E6EBF2]">
              <Calendar className="w-4 h-4 text-slate-500" />
              <label htmlFor="endDate" className="text-xs font-semibold text-slate-600">
                To:
              </label>
              <input
                id="endDate"
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                className="bg-transparent text-xs font-semibold text-[#172C4D] focus:outline-none cursor-pointer"
              />
            </div>

            <button
              onClick={handleApplyDates}
              className="px-4 py-2 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] transition-all shadow-sm"
            >
              Apply Filter
            </button>

            {/* Quick Presets */}
            <div className="flex items-center gap-1 border-l border-[#E6EBF2] pl-3 ml-1">
              {(['MTD', 'QTD', 'YTD', '12M'] as const).map((p) => (
                <button
                  key={p}
                  onClick={() => handleQuickPreset(p)}
                  className="px-2.5 py-1.5 rounded text-xs font-medium text-slate-600 hover:text-[#172C4D] hover:bg-slate-100 transition-colors"
                >
                  {p}
                </button>
              ))}
            </div>
          </div>

          {/* Export & Refresh Actions */}
          <div className="flex items-center gap-2">
            <button
              onClick={() => handleExport('pdf')}
              disabled={exportingPdf || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-rose-700 hover:bg-rose-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Ratio Analysis as PDF"
            >
              <Download className={`w-3.5 h-3.5 ${exportingPdf ? 'animate-bounce' : ''}`} />
              <span>{exportingPdf ? 'Exporting...' : 'Export PDF'}</span>
            </button>
            <button
              onClick={() => handleExport('excel')}
              disabled={exportingExcel || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-emerald-700 hover:bg-emerald-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Ratio Analysis as Excel"
            >
              <FileSpreadsheet className={`w-3.5 h-3.5 ${exportingExcel ? 'animate-bounce' : ''}`} />
              <span>{exportingExcel ? 'Exporting...' : 'Export Excel'}</span>
            </button>
            <button
              onClick={() => fetchData(startDate, endDate)}
              disabled={loading}
              className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-sm transition-all"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="bg-rose-50 border border-rose-200 rounded-xl p-4 flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-rose-600 flex-shrink-0 mt-0.5" />
            <div className="space-y-1">
              <h4 className="text-xs font-bold text-rose-800">Error Loading Financial Analysis</h4>
              <p className="text-xs text-rose-700">{error}</p>
            </div>
          </div>
        )}

        {/* Executive KPI Metric Cards */}
        {summary && (
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
            <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm space-y-1">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                Operating Revenue
              </span>
              <div className="text-base font-bold text-slate-900 truncate">
                {formatMoney(summary.kpis.total_revenue, currency)}
              </div>
              <div className="text-[11px] text-slate-400">P&L Nominal Flow</div>
            </div>

            <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm space-y-1">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                Total Expenses
              </span>
              <div className="text-base font-bold text-slate-900 truncate">
                {formatMoney(summary.kpis.total_expenses, currency)}
              </div>
              <div className="text-[11px] text-slate-400">COGS & Operating</div>
            </div>

            <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm space-y-1">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                Net Income
              </span>
              <div
                className={`text-base font-bold truncate ${
                  summary.kpis.net_income >= 0 ? 'text-emerald-700' : 'text-rose-700'
                }`}
              >
                {formatMoney(summary.kpis.net_income, currency)}
              </div>
              <div className="text-[11px] font-semibold text-slate-500">
                {summary.kpis.profit_margin !== null ? `${summary.kpis.profit_margin}% Margin` : '0.00% Margin'}
              </div>
            </div>

            <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm space-y-1">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                Total Assets
              </span>
              <div className="text-base font-bold text-slate-900 truncate">
                {formatMoney(summary.kpis.total_assets, currency)}
              </div>
              <div className="text-[11px] text-slate-400">Current & Fixed</div>
            </div>

            <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm space-y-1">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                Total Liabilities
              </span>
              <div className="text-base font-bold text-slate-900 truncate">
                {formatMoney(summary.kpis.total_liabilities, currency)}
              </div>
              <div className="text-[11px] text-slate-400">Current & Long Term</div>
            </div>

            <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm space-y-1">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                Stockholders' Equity
              </span>
              <div
                className={`text-base font-bold truncate ${
                  summary.kpis.total_equity >= 0 ? 'text-[#172C4D]' : 'text-rose-700'
                }`}
              >
                {formatMoney(summary.kpis.total_equity, currency)}
              </div>
              <div className="text-[11px] text-slate-400">Net Book Value</div>
            </div>
          </div>
        )}

        {/* Rule-Based Financial Health Indicators Banner */}
        {summary && summary.health_indicators.length > 0 && (
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-5 h-5 text-sky-700" />
                <h3 className="text-sm font-bold text-[#172C4D]">Rule-Based Financial Health Indicators</h3>
              </div>
              <span className="text-[11px] font-medium text-slate-500 bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
                Transparent Deterministic Rules (No AI / ML)
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {summary.health_indicators.map((ind) => (
                <div
                  key={ind.id}
                  className="bg-[#F8FAFC] rounded-lg border border-[#E2E8F0] p-3.5 space-y-2 flex flex-col justify-between"
                >
                  <div className="space-y-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-bold text-slate-800">{ind.title}</span>
                      {renderHealthBadge(ind.status)}
                    </div>
                    <div className="text-xs font-semibold text-slate-600">
                      Metric: <span className="text-[#172C4D]">{ind.metric}</span>
                    </div>
                    <p className="text-[11px] text-slate-500 leading-relaxed">{ind.description}</p>
                  </div>
                  <div className="pt-2 border-t border-slate-200/60 text-[10px] text-slate-400 italic">
                    Criteria: {ind.rule}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Navigation Tabs */}
        <div className="flex items-center border-b border-[#E6EBF2] gap-6">
          <button
            onClick={() => setActiveTab('trends')}
            className={`pb-3 text-xs font-bold transition-all relative flex items-center gap-2 ${
              activeTab === 'trends'
                ? 'text-[#172C4D] border-b-2 border-[#172C4D]'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            <BarChart3 className="w-4 h-4" />
            <span>Performance Trends & Charts</span>
          </button>

          <button
            onClick={() => setActiveTab('ratios')}
            className={`pb-3 text-xs font-bold transition-all relative flex items-center gap-2 ${
              activeTab === 'ratios'
                ? 'text-[#172C4D] border-b-2 border-[#172C4D]'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            <Percent className="w-4 h-4" />
            <span>Financial Ratio Analysis</span>
          </button>

          <button
            onClick={() => setActiveTab('comparison')}
            className={`pb-3 text-xs font-bold transition-all relative flex items-center gap-2 ${
              activeTab === 'comparison'
                ? 'text-[#172C4D] border-b-2 border-[#172C4D]'
                : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            <Layers className="w-4 h-4" />
            <span>Period Comparison</span>
          </button>
        </div>

        {/* TAB CONTENT 1: TRENDS & CHARTS */}
        {activeTab === 'trends' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Chart 1: Revenue vs Expenses vs Net Income */}
              <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-xs font-bold text-[#172C4D] uppercase tracking-wider">
                      Operating Performance Trend
                    </h4>
                    <p className="text-[11px] text-slate-500">Monthly Revenue, Expenses & Net Profit Flow</p>
                  </div>
                </div>

                {mounted && trends && trends.points.length > 0 ? (
                  <div className="h-72 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={trends.points} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
                        <XAxis dataKey="label" stroke="#64748B" fontSize={11} tickLine={false} />
                        <YAxis
                          stroke="#64748B"
                          fontSize={11}
                          tickLine={false}
                          tickFormatter={(v) => `${currency} ${(v / 1000).toFixed(0)}k`}
                        />
                        <Tooltip
                          formatter={(value: any) => [formatMoney(value, currency), '']}
                          contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #E2E8F0' }}
                        />
                        <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                        <Bar dataKey="revenue" name="Revenue" fill="#0284C7" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="expenses" name="Expenses" fill="#94A3B8" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="net_income" name="Net Income" fill="#10B981" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <div className="h-72 flex items-center justify-center text-xs text-slate-400">
                    No trend data available for current period
                  </div>
                )}
              </div>

              {/* Chart 2: Capital Structure & Solvency Trend */}
              <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-xs font-bold text-[#172C4D] uppercase tracking-wider">
                      Capital Structure Trend
                    </h4>
                    <p className="text-[11px] text-slate-500">Balance Sheet Cumulative Positions</p>
                  </div>
                </div>

                {mounted && trends && trends.points.length > 0 ? (
                  <div className="h-72 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={trends.points} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                        <defs>
                          <linearGradient id="colorAssets" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.2} />
                            <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                          </linearGradient>
                          <linearGradient id="colorEquity" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#10B981" stopOpacity={0.2} />
                            <stop offset="95%" stopColor="#10B981" stopOpacity={0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
                        <XAxis dataKey="label" stroke="#64748B" fontSize={11} tickLine={false} />
                        <YAxis
                          stroke="#64748B"
                          fontSize={11}
                          tickLine={false}
                          tickFormatter={(v) => `${currency} ${(v / 1000).toFixed(0)}k`}
                        />
                        <Tooltip
                          formatter={(value: any) => [formatMoney(value, currency), '']}
                          contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #E2E8F0' }}
                        />
                        <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                        <Area
                          type="monotone"
                          dataKey="assets"
                          name="Total Assets"
                          stroke="#3B82F6"
                          strokeWidth={2}
                          fillOpacity={1}
                          fill="url(#colorAssets)"
                        />
                        <Area
                          type="monotone"
                          dataKey="equity"
                          name="Stockholders' Equity"
                          stroke="#10B981"
                          strokeWidth={2}
                          fillOpacity={1}
                          fill="url(#colorEquity)"
                        />
                        <Line
                          type="monotone"
                          dataKey="liabilities"
                          name="Total Liabilities"
                          stroke="#EF4444"
                          strokeWidth={2}
                          dot={{ r: 3 }}
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <div className="h-72 flex items-center justify-center text-xs text-slate-400">
                    No capital trend data available
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* TAB CONTENT 2: FINANCIAL RATIOS */}
        {activeTab === 'ratios' && ratioReport && (
          <div className="space-y-6">
            {ratioReport.categories.map((cat) => (
              <div key={cat.category} className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm space-y-4">
                <div className="border-b border-slate-100 pb-3">
                  <h3 className="text-sm font-bold text-[#172C4D]">{cat.title}</h3>
                  <p className="text-xs text-slate-500">{cat.description}</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
                  {cat.ratios.map((ratio) => (
                    <div
                      key={ratio.id}
                      className="bg-[#F8FAFC] rounded-lg border border-[#E2E8F0] p-4 space-y-3 flex flex-col justify-between"
                    >
                      <div>
                        <div className="flex items-center justify-between gap-2 mb-1.5">
                          <span className="text-xs font-bold text-slate-800">{ratio.name}</span>
                          {renderRatioStatusBadge(ratio.status, ratio.status_label)}
                        </div>
                        <div className="text-2xl font-black text-[#172C4D] tracking-tight">
                          {ratio.formatted_value}
                        </div>
                      </div>

                      <div className="space-y-1.5 pt-2 border-t border-slate-200/60">
                        <div className="text-[10px] font-mono text-slate-500 bg-white px-2 py-1 rounded border border-slate-200">
                          {ratio.formula}
                        </div>
                        <p className="text-[11px] text-slate-600 leading-snug">{ratio.explanation}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* TAB CONTENT 3: PERIOD COMPARISON */}
        {activeTab === 'comparison' && comparison && (
          <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-sm overflow-hidden">
            <div className="p-4 border-b border-[#E6EBF2] bg-slate-50/50 flex items-center justify-between">
              <div>
                <h3 className="text-xs font-bold text-[#172C4D] uppercase tracking-wider">
                  Comparative Accounting Statement
                </h3>
                <p className="text-[11px] text-slate-500">
                  Current Period ({comparison.current_period_label}) vs Prior Period (
                  {comparison.previous_period_label})
                </p>
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-[#E6EBF2] bg-[#F8FAFC] text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    <th className="py-3 px-4">Financial Metric</th>
                    <th className="py-3 px-4">Category</th>
                    <th className="py-3 px-4 text-right">Current Period</th>
                    <th className="py-3 px-4 text-right">Previous Period</th>
                    <th className="py-3 px-4 text-right">Variance ($)</th>
                    <th className="py-3 px-4 text-right">Variance (%)</th>
                    <th className="py-3 px-4 text-center">Trend</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E6EBF2] text-xs">
                  {comparison.items.map((item) => {
                    const isFav = item.is_favorable;
                    return (
                      <tr key={item.metric_id} className="hover:bg-slate-50/60 transition-colors">
                        <td className="py-3 px-4 font-semibold text-slate-900">{item.name}</td>
                        <td className="py-3 px-4">
                          <span
                            className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                              item.category === 'INCOME_STATEMENT'
                                ? 'bg-indigo-50 text-indigo-700'
                                : 'bg-sky-50 text-sky-700'
                            }`}
                          >
                            {item.category === 'INCOME_STATEMENT' ? 'P&L Flow' : 'Balance Sheet'}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-right font-medium text-slate-900">
                          {formatMoney(item.current_value, currency)}
                        </td>
                        <td className="py-3 px-4 text-right text-slate-600">
                          {formatMoney(item.previous_value, currency)}
                        </td>
                        <td
                          className={`py-3 px-4 text-right font-semibold ${
                            item.absolute_change > 0
                              ? 'text-emerald-700'
                              : item.absolute_change < 0
                              ? 'text-rose-700'
                              : 'text-slate-600'
                          }`}
                        >
                          {formatMoney(item.absolute_change, currency)}
                        </td>
                        <td className="py-3 px-4 text-right font-semibold">
                          <span
                            className={`inline-flex items-center gap-1 ${
                              isFav === true
                                ? 'text-emerald-700'
                                : isFav === false
                                ? 'text-rose-700'
                                : 'text-slate-600'
                            }`}
                          >
                            {item.trend === 'UP' && <ArrowUpRight className="w-3.5 h-3.5" />}
                            {item.trend === 'DOWN' && <ArrowDownRight className="w-3.5 h-3.5" />}
                            {item.trend === 'FLAT' && <Minus className="w-3.5 h-3.5" />}
                            {item.formatted_change}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-center">
                          {isFav === true && (
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                              Favorable
                            </span>
                          )}
                          {isFav === false && (
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-50 text-rose-700 border border-rose-200">
                              Unfavorable
                            </span>
                          )}
                          {isFav === null && (
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-500 border border-slate-200">
                              Neutral
                            </span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
