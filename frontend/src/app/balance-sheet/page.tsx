'use client';

import React, { useEffect, useState } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import { BalanceSheetReport, BalanceSheetItem } from '@/types/finance';
import {
  Landmark,
  Calendar,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  AlertTriangle,
  Layers,
  ArrowRight,
  TrendingUp,
  Download,
  FileSpreadsheet,
} from 'lucide-react';
import Link from 'next/link';

export default function BalanceSheetPage() {
  const [report, setReport] = useState<BalanceSheetReport | null>(null);
  const [asOfDate, setAsOfDate] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [exportingPdf, setExportingPdf] = useState<boolean>(false);
  const [exportingExcel, setExportingExcel] = useState<boolean>(false);

  const handleExport = async (type: 'pdf' | 'excel') => {
    try {
      if (type === 'pdf') setExportingPdf(true);
      else setExportingExcel(true);
      const query = new URLSearchParams();
      if (asOfDate) query.set('as_of_date', asOfDate);
      const qs = query.toString() ? `?${query.toString()}` : '';
      await api.downloadFile(
        `/exports/balance-sheet/${type}${qs}`,
        `Balance_Sheet_${asOfDate || 'current'}.${type === 'pdf' ? 'pdf' : 'xlsx'}`
      );
    } catch (err: any) {
      alert(err.message || `Failed to export ${type.toUpperCase()}`);
    } finally {
      if (type === 'pdf') setExportingPdf(false);
      else setExportingExcel(false);
    }
  };

  const fetchReport = async (dateVal?: string) => {
    try {
      setLoading(true);
      setError(null);
      const res = await api.getBalanceSheet({
        as_of_date: dateVal || undefined,
      });
      setReport(res);
      if (!asOfDate && res.as_of_date) {
        setAsOfDate(res.as_of_date);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch Balance Sheet report');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReport();
  }, []);

  const handleDateChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const val = e.target.value;
    setAsOfDate(val);
    fetchReport(val);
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

  const renderSectionItems = (items: BalanceSheetItem[], curr: string) => {
    if (items.length === 0) {
      return (
        <tr>
          <td colSpan={2} className="py-2.5 px-6 text-xs text-slate-400 italic">
            No accounts with balances in this section.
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
          {formatMoney(item.balance, curr)}
        </td>
      </tr>
    ));
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC] min-h-screen">
      <Header
        title="Balance Sheet"
        subtitle="Statement of Financial Position: Assets = Liabilities + Stockholders' Equity"
      />

      <main className="p-8 space-y-6 max-w-5xl mx-auto w-full">
        {/* Date Filter & Action Bar */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 bg-[#F6F8FC] px-3 py-2 rounded-lg border border-[#E6EBF2]">
              <Calendar className="w-4 h-4 text-slate-500" />
              <label htmlFor="asOfDate" className="text-xs font-semibold text-slate-600">
                As of Date:
              </label>
              <input
                id="asOfDate"
                type="date"
                value={asOfDate}
                onChange={handleDateChange}
                className="bg-transparent text-xs font-semibold text-[#172C4D] focus:outline-none cursor-pointer"
              />
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => handleExport('pdf')}
              disabled={exportingPdf || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-rose-700 hover:bg-rose-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Balance Sheet as PDF"
            >
              <Download className={`w-3.5 h-3.5 ${exportingPdf ? 'animate-bounce' : ''}`} />
              <span>{exportingPdf ? 'Exporting...' : 'Export PDF'}</span>
            </button>
            <button
              onClick={() => handleExport('excel')}
              disabled={exportingExcel || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-emerald-700 hover:bg-emerald-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Balance Sheet as Excel Spreadsheet"
            >
              <FileSpreadsheet className={`w-3.5 h-3.5 ${exportingExcel ? 'animate-bounce' : ''}`} />
              <span>{exportingExcel ? 'Exporting...' : 'Export Excel'}</span>
            </button>
            <button
              onClick={() => fetchReport(asOfDate)}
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
              <h4 className="text-xs font-bold text-rose-800">Error Loading Balance Sheet</h4>
              <p className="text-xs text-rose-700">{error}</p>
            </div>
          </div>
        )}

        {/* Accounting Equation Verification Banner */}
        {report && (
          <div
            className={`rounded-xl border p-4 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4 transition-all ${
              report.is_balanced
                ? 'bg-emerald-50/70 border-emerald-200 text-emerald-950'
                : 'bg-rose-50 border-rose-300 text-rose-950'
            }`}
          >
            <div className="flex items-center gap-3">
              <div
                className={`w-10 h-10 rounded-xl flex items-center justify-center ${
                  report.is_balanced ? 'bg-emerald-100 text-emerald-700' : 'bg-rose-100 text-rose-700'
                }`}
              >
                {report.is_balanced ? (
                  <CheckCircle2 className="w-5 h-5" />
                ) : (
                  <AlertTriangle className="w-5 h-5" />
                )}
              </div>
              <div>
                <h3 className="text-sm font-bold flex items-center gap-2">
                  <span>
                    {report.is_balanced
                      ? 'Accounting Equation Balanced'
                      : 'Accounting Equation Out of Balance'}
                  </span>
                  <span
                    className={`text-[10px] font-extrabold uppercase px-2 py-0.5 rounded-full ${
                      report.is_balanced
                        ? 'bg-emerald-200 text-emerald-800'
                        : 'bg-rose-200 text-rose-800'
                    }`}
                  >
                    Assets = Liab + Equity
                  </span>
                </h3>
                <p className="text-xs opacity-80">
                  {report.is_balanced
                    ? 'Total Assets exactly equal Total Liabilities + Stockholders’ Equity.'
                    : report.reconciliation_note ||
                      `Discrepancy: ${formatMoney(report.difference, report.currency)}`}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-6 text-xs">
              <div>
                <span className="block text-[10px] uppercase font-bold text-slate-500">
                  Total Assets
                </span>
                <span className="font-mono font-bold text-[#172C4D]">
                  {formatMoney(report.total_assets, report.currency)}
                </span>
              </div>
              <div>
                <span className="block text-[10px] uppercase font-bold text-slate-500">
                  Liab + Equity
                </span>
                <span className="font-mono font-bold text-[#172C4D]">
                  {formatMoney(report.total_liabilities_and_equity, report.currency)}
                </span>
              </div>
            </div>
          </div>
        )}

        {/* Formal Balance Sheet Card */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-sm overflow-hidden">
          {/* Card Header */}
          <div className="px-6 py-5 border-b border-[#E6EBF2] flex flex-col md:flex-row md:items-center justify-between gap-2 bg-[#F8FAFC]">
            <div>
              <h2 className="text-base font-bold text-[#172C4D]">
                {report?.company_name || 'FinSight Pro'} - Statement of Financial Position
              </h2>
              <p className="text-xs text-slate-500">
                As of <span className="font-semibold text-slate-700">{report?.as_of_date || '—'}</span> (Fiscal
                Year Start: {report?.fiscal_year_start || '—'})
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
                  Array.from({ length: 10 }).map((_, i) => (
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
                      No balance sheet data available.
                    </td>
                  </tr>
                ) : (
                  <>
                    {/* ========================================================= */}
                    {/* SECTION 1: ASSETS */}
                    {/* ========================================================= */}
                    <tr className="bg-indigo-50/60 font-bold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-3 px-6 uppercase tracking-wider text-indigo-900">
                        Assets
                      </td>
                    </tr>

                    {/* Current Assets */}
                    <tr className="bg-slate-50/70 font-semibold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-2.5 px-6 pl-8 uppercase tracking-wider text-slate-600">
                        Current Assets
                      </td>
                    </tr>
                    {renderSectionItems(report.current_assets.items, report.currency)}
                    <tr className="bg-slate-50/30 font-semibold text-xs text-[#172C4D] border-t border-slate-200">
                      <td className="py-2 px-6 pl-8 font-medium text-slate-600">Total Current Assets</td>
                      <td className="py-2 px-6 text-right font-mono font-semibold text-slate-800">
                        {formatMoney(report.current_assets.total, report.currency)}
                      </td>
                    </tr>

                    {/* Non-Current Assets */}
                    <tr className="bg-slate-50/70 font-semibold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-2.5 px-6 pl-8 uppercase tracking-wider text-slate-600">
                        Non-Current & Fixed Assets
                      </td>
                    </tr>
                    {renderSectionItems(report.non_current_assets.items, report.currency)}
                    <tr className="bg-slate-50/30 font-semibold text-xs text-[#172C4D] border-t border-slate-200">
                      <td className="py-2 px-6 pl-8 font-medium text-slate-600">
                        Total Non-Current & Fixed Assets
                      </td>
                      <td className="py-2 px-6 text-right font-mono font-semibold text-slate-800">
                        {formatMoney(report.non_current_assets.total, report.currency)}
                      </td>
                    </tr>

                    {/* TOTAL ASSETS ROW */}
                    <tr className="bg-slate-100 font-extrabold text-xs text-[#172C4D] border-y-2 border-[#172C4D]">
                      <td className="py-3.5 px-6 uppercase tracking-wider">Total Assets</td>
                      <td className="py-3.5 px-6 text-right font-mono text-sm underline decoration-double decoration-slate-600">
                        {formatMoney(report.total_assets, report.currency)}
                      </td>
                    </tr>

                    {/* ========================================================= */}
                    {/* SECTION 2: LIABILITIES */}
                    {/* ========================================================= */}
                    <tr className="bg-amber-50/60 font-bold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-3 px-6 uppercase tracking-wider text-amber-900">
                        Liabilities
                      </td>
                    </tr>

                    {/* Current Liabilities */}
                    <tr className="bg-slate-50/70 font-semibold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-2.5 px-6 pl-8 uppercase tracking-wider text-slate-600">
                        Current Liabilities
                      </td>
                    </tr>
                    {renderSectionItems(report.current_liabilities.items, report.currency)}
                    <tr className="bg-slate-50/30 font-semibold text-xs text-[#172C4D] border-t border-slate-200">
                      <td className="py-2 px-6 pl-8 font-medium text-slate-600">Total Current Liabilities</td>
                      <td className="py-2 px-6 text-right font-mono font-semibold text-slate-800">
                        {formatMoney(report.current_liabilities.total, report.currency)}
                      </td>
                    </tr>

                    {/* Long-Term Liabilities */}
                    <tr className="bg-slate-50/70 font-semibold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-2.5 px-6 pl-8 uppercase tracking-wider text-slate-600">
                        Long-Term Liabilities
                      </td>
                    </tr>
                    {renderSectionItems(report.long_term_liabilities.items, report.currency)}
                    <tr className="bg-slate-50/30 font-semibold text-xs text-[#172C4D] border-t border-slate-200">
                      <td className="py-2 px-6 pl-8 font-medium text-slate-600">Total Long-Term Liabilities</td>
                      <td className="py-2 px-6 text-right font-mono font-semibold text-slate-800">
                        {formatMoney(report.long_term_liabilities.total, report.currency)}
                      </td>
                    </tr>

                    {/* TOTAL LIABILITIES ROW */}
                    <tr className="bg-slate-50 font-bold text-xs text-[#172C4D] border-y border-slate-300">
                      <td className="py-3 px-6 uppercase tracking-wider">Total Liabilities</td>
                      <td className="py-3 px-6 text-right font-mono text-xs font-bold text-slate-800">
                        {formatMoney(report.total_liabilities, report.currency)}
                      </td>
                    </tr>

                    {/* ========================================================= */}
                    {/* SECTION 3: STOCKHOLDERS' EQUITY */}
                    {/* ========================================================= */}
                    <tr className="bg-purple-50/60 font-bold text-xs text-[#172C4D]">
                      <td colSpan={2} className="py-3 px-6 uppercase tracking-wider text-purple-900">
                        Stockholders&apos; Equity
                      </td>
                    </tr>
                    {renderSectionItems(report.equity_accounts.items, report.currency)}

                    {/* Retained Earnings & Current Period Earnings */}
                    {Number(report.prior_unclosed_earnings) !== 0 && (
                      <tr className="hover:bg-slate-50 transition-colors">
                        <td className="py-2.5 px-6 text-xs text-[#172C4D] font-medium">
                          Prior Period Accumulated Earnings / (Loss)
                        </td>
                        <td className="py-2.5 px-6 text-right font-mono text-xs text-slate-700 font-medium">
                          {formatMoney(report.prior_unclosed_earnings, report.currency)}
                        </td>
                      </tr>
                    )}

                    <tr className="hover:bg-slate-50 transition-colors">
                      <td className="py-2.5 px-6 text-xs text-[#172C4D] font-medium">
                        Current Fiscal Year Net Income / (Loss)
                      </td>
                      <td className="py-2.5 px-6 text-right font-mono text-xs text-slate-700 font-medium">
                        {formatMoney(report.current_period_earnings, report.currency)}
                      </td>
                    </tr>

                    {/* TOTAL EQUITY ROW */}
                    <tr className="bg-slate-50 font-bold text-xs text-[#172C4D] border-y border-slate-300">
                      <td className="py-3 px-6 uppercase tracking-wider">Total Stockholders&apos; Equity</td>
                      <td className="py-3 px-6 text-right font-mono text-xs font-bold text-slate-800">
                        {formatMoney(report.total_equity, report.currency)}
                      </td>
                    </tr>

                    {/* TOTAL LIABILITIES & EQUITY ROW */}
                    <tr className="bg-slate-100 font-extrabold text-xs text-[#172C4D] border-y-2 border-[#172C4D]">
                      <td className="py-4 px-6 uppercase tracking-wider">
                        Total Liabilities and Stockholders&apos; Equity
                      </td>
                      <td className="py-4 px-6 text-right font-mono text-sm underline decoration-double decoration-slate-600">
                        {formatMoney(report.total_liabilities_and_equity, report.currency)}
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
