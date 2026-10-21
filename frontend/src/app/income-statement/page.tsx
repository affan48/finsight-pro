'use client';

import React, { useEffect, useState } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import { IncomeStatementReport, IncomeStatementItem } from '@/types/finance';
import {
  TrendingUp,
  TrendingDown,
  Calendar,
  RefreshCw,
  AlertCircle,
  Layers,
  ArrowRight,
  PieChart,
  Download,
  FileSpreadsheet,
} from 'lucide-react';
import Link from 'next/link';

export default function IncomeStatementPage() {
  const [report, setReport] = useState<IncomeStatementReport | null>(null);
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [exportingPdf, setExportingPdf] = useState<boolean>(false);
  const [exportingExcel, setExportingExcel] = useState<boolean>(false);

  const handleExport = async (type: 'pdf' | 'excel') => {
    try {
      if (type === 'pdf') setExportingPdf(true);
      else setExportingExcel(true);
      const query = new URLSearchParams();
      if (startDate) query.set('start_date', startDate);
      if (endDate) query.set('end_date', endDate);
      const qs = query.toString() ? `?${query.toString()}` : '';
      await api.downloadFile(
        `/exports/income-statement/${type}${qs}`,
        `Income_Statement_${startDate || 'period'}_to_${endDate || 'period'}.${type === 'pdf' ? 'pdf' : 'xlsx'}`
      );
    } catch (err: any) {
      alert(err.message || `Failed to export ${type.toUpperCase()}`);
    } finally {
      if (type === 'pdf') setExportingPdf(false);
      else setExportingExcel(false);
    }
  };

  const fetchReport = async (sDate?: string, eDate?: string) => {
    try {
      setLoading(true);
      setError(null);
      const res = await api.getIncomeStatement({
        start_date: sDate || undefined,
        end_date: eDate || undefined,
      });
      setReport(res);
      if (!startDate && res.start_date) setStartDate(res.start_date);
      if (!endDate && res.end_date) setEndDate(res.end_date);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch Income Statement report');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReport();
  }, []);

  const handleApplyDates = () => {
    if (startDate && endDate && startDate > endDate) {
      setError('Start date cannot be after end date.');
      return;
    }
    fetchReport(startDate, endDate);
  };

  const formatMoney = (val: string | number, curr: string = 'USD') => {
    const num = Number(val);
    if (isNaN(num)) return '$0.00';
    if (num < 0) {
      const absFormatted = new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: curr,
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      }).format(Math.abs(num));
      return `(${absFormatted})`;
    }
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: curr,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(num);
  };

  const renderSectionRows = (items: IncomeStatementItem[], curr: string) => {
    if (items.length === 0) {
      return (
        <tr>
          <td colSpan={2} className="py-3 px-6 text-xs text-slate-400 italic">
            No activity recorded in this category for the period.
          </td>
        </tr>
      );
    }
    return items.map((item) => (
      <tr key={item.account_id} className="hover:bg-slate-50 transition-colors">
        <td className="py-2.5 px-6 text-xs">
          <div className="flex items-center gap-2">
            <span className="font-mono text-slate-500 font-semibold">{item.account_code}</span>
            <span className="text-[#172C4D] font-medium">{item.account_name}</span>
          </div>
        </td>
        <td className="py-2.5 px-6 text-right font-mono text-xs text-slate-700 font-medium">
          {formatMoney(item.amount, curr)}
        </td>
      </tr>
    ));
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC] min-h-screen">
      <Header
        title="Income Statement"
        subtitle="Statement of Profit and Loss: Operating Revenues, Cost of Goods Sold, and Net Income"
      />

      <main className="p-8 space-y-6 max-w-5xl mx-auto w-full">
        {/* Date Filter & Controls */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4">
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
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => handleExport('pdf')}
              disabled={exportingPdf || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-rose-700 hover:bg-rose-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Income Statement as PDF"
            >
              <Download className={`w-3.5 h-3.5 ${exportingPdf ? 'animate-bounce' : ''}`} />
              <span>{exportingPdf ? 'Exporting...' : 'Export PDF'}</span>
            </button>
            <button
              onClick={() => handleExport('excel')}
              disabled={exportingExcel || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-emerald-700 hover:bg-emerald-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Income Statement as Excel Spreadsheet"
            >
              <FileSpreadsheet className={`w-3.5 h-3.5 ${exportingExcel ? 'animate-bounce' : ''}`} />
              <span>{exportingExcel ? 'Exporting...' : 'Export Excel'}</span>
            </button>
            <button
              onClick={() => fetchReport(startDate, endDate)}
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
              <h4 className="text-xs font-bold text-rose-800">Error Loading Income Statement</h4>
              <p className="text-xs text-rose-700">{error}</p>
            </div>
          </div>
        )}

        {/* Profit / Loss KPI Summary Banner */}
        {report && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Total Revenue Card */}
            <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                Total Operating Revenue
              </span>
              <div className="text-2xl font-bold font-mono text-emerald-700">
                {formatMoney(report.total_revenue, report.currency)}
              </div>
              <span className="text-[10px] text-slate-400">
                {report.revenue.items.length} revenue stream(s)
              </span>
            </div>

            {/* Total Expenses Card */}
            <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm space-y-1">
              <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                Total Operating Expenses
              </span>
              <div className="text-2xl font-bold font-mono text-slate-800">
                {formatMoney(report.total_expenses, report.currency)}
              </div>
              <span className="text-[10px] text-slate-400">
                COGS + SG&A expenditures
              </span>
            </div>

            {/* Net Income / Net Loss Card */}
            <div
              className={`rounded-xl border p-5 shadow-sm space-y-1 ${
                report.is_profit
                  ? 'bg-emerald-50/70 border-emerald-200 text-emerald-950'
                  : 'bg-rose-50/80 border-rose-200 text-rose-950'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-bold uppercase tracking-wider opacity-80">
                  {report.is_profit ? 'Net Income (Profit)' : 'Net Loss'}
                </span>
                {report.is_profit ? (
                  <TrendingUp className="w-5 h-5 text-emerald-600" />
                ) : (
                  <TrendingDown className="w-5 h-5 text-rose-600" />
                )}
              </div>
              <div className="text-2xl font-bold font-mono">
                {formatMoney(report.net_income, report.currency)}
              </div>
              <span className="text-[10px] opacity-70">
                Period: {report.start_date} to {report.end_date}
              </span>
            </div>
          </div>
        )}

        {/* Statement Formal Card */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-sm overflow-hidden">
          {/* Header */}
          <div className="px-6 py-5 border-b border-[#E6EBF2] flex flex-col md:flex-row md:items-center justify-between gap-2 bg-[#F8FAFC]">
            <div>
              <h2 className="text-base font-bold text-[#172C4D]">
                {report?.company_name || 'FinSight Pro'} - Income Statement
              </h2>
              <p className="text-xs text-slate-500">
                For the period from{' '}
                <span className="font-semibold text-slate-700">{report?.start_date || '—'}</span> to{' '}
                <span className="font-semibold text-slate-700">{report?.end_date || '—'}</span>
              </p>
            </div>
            <span className="text-xs font-mono font-semibold text-slate-500">
              Currency: {report?.currency || 'USD'}
            </span>
          </div>

          {/* Statement Table */}
          <div className="p-0">
            <table className="w-full text-left border-collapse">
              <tbody className="divide-y divide-slate-100">
                {loading && !report ? (
                  Array.from({ length: 8 }).map((_, i) => (
                    <tr key={i} className="animate-pulse">
                      <td className="py-3 px-6">
                        <div className="h-4 bg-slate-200 rounded w-64" />
                      </td>
                      <td className="py-3 px-6 text-right">
                        <div className="h-4 bg-slate-200 rounded w-24 ml-auto" />
                      </td>
                    </tr>
                  ))
                ) : !report ? (
                  <tr>
                    <td colSpan={2} className="py-12 text-center text-xs text-slate-500">
                      No income statement data available.
                    </td>
                  </tr>
                ) : (
                  <>
                    {/* SECTION: OPERATING REVENUE */}
                    <tr className="bg-slate-50/80 font-bold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-3 px-6 uppercase tracking-wider">
                        1. Operating Revenue
                      </td>
                    </tr>
                    {renderSectionRows(report.revenue.items, report.currency)}
                    <tr className="bg-slate-50/40 font-semibold text-xs text-[#172C4D] border-t border-slate-200">
                      <td className="py-2.5 px-6 font-bold">Total Operating Revenue</td>
                      <td className="py-2.5 px-6 text-right font-mono font-bold text-emerald-700">
                        {formatMoney(report.revenue.total, report.currency)}
                      </td>
                    </tr>

                    {/* SECTION: COST OF GOODS SOLD (if applicable) */}
                    {report.cogs && (
                      <>
                        <tr className="bg-slate-50/80 font-bold text-xs text-[#172C4D]">
                          <td colSpan={2} className="py-3 px-6 uppercase tracking-wider">
                            2. Cost of Goods Sold (COGS)
                          </td>
                        </tr>
                        {renderSectionRows(report.cogs.items, report.currency)}
                        <tr className="bg-slate-50/40 font-semibold text-xs text-[#172C4D] border-t border-slate-200">
                          <td className="py-2.5 px-6 font-bold">Total Cost of Goods Sold</td>
                          <td className="py-2.5 px-6 text-right font-mono font-bold text-slate-800">
                            {formatMoney(report.cogs.total, report.currency)}
                          </td>
                        </tr>

                        {/* GROSS PROFIT ROW */}
                        <tr className="bg-indigo-50/50 font-bold text-xs text-[#172C4D] border-y border-indigo-200">
                          <td className="py-3 px-6 uppercase tracking-wider">Gross Profit (Margin)</td>
                          <td className="py-3 px-6 text-right font-mono text-sm font-extrabold text-indigo-900">
                            {formatMoney(report.gross_profit || 0, report.currency)}
                          </td>
                        </tr>
                      </>
                    )}

                    {/* SECTION: OPERATING EXPENSES */}
                    <tr className="bg-slate-50/80 font-bold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-3 px-6 uppercase tracking-wider">
                        {report.cogs ? '3. Operating Expenses (OPEX)' : '2. Operating Expenses'}
                      </td>
                    </tr>
                    {renderSectionRows(report.operating_expenses.items, report.currency)}
                    <tr className="bg-slate-50/40 font-semibold text-xs text-[#172C4D] border-t border-slate-200">
                      <td className="py-2.5 px-6 font-bold">Total Operating Expenses</td>
                      <td className="py-2.5 px-6 text-right font-mono font-bold text-slate-800">
                        {formatMoney(report.operating_expenses.total, report.currency)}
                      </td>
                    </tr>

                    {/* OPERATING INCOME (EBIT) ROW (if cogs was present) */}
                    {report.cogs && report.operating_income !== null && (
                      <tr className="bg-slate-100/70 font-semibold text-xs text-[#172C4D] border-t border-slate-300">
                        <td className="py-2.5 px-6 font-bold">Operating Income (EBIT)</td>
                        <td className="py-2.5 px-6 text-right font-mono font-bold">
                          {formatMoney(report.operating_income ?? 0, report.currency)}
                        </td>
                      </tr>
                    )}


                    {/* NET INCOME / NET LOSS ROW */}
                    <tr
                      className={`font-bold text-sm border-t-2 border-[#172C4D] ${
                        report.is_profit ? 'bg-emerald-50 text-emerald-950' : 'bg-rose-50 text-rose-950'
                      }`}
                    >
                      <td className="py-4 px-6 uppercase tracking-wider font-extrabold">
                        {report.is_profit ? 'Net Income (Profit)' : 'Net Loss'}
                      </td>
                      <td className="py-4 px-6 text-right font-mono text-base font-extrabold underline decoration-double decoration-slate-600">
                        {formatMoney(report.net_income, report.currency)}
                      </td>
                    </tr>
                  </>
                )}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  );
}
