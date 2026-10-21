'use client';

import React, { useEffect, useState } from 'react';
import Header from '@/components/Header';
import { AccountTypeBadge } from '@/components/Badge';
import { api } from '@/lib/api';
import { TrialBalanceReport } from '@/types/finance';
import {
  Scale,
  Calendar,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  Filter,
  Layers,
  Download,
  FileSpreadsheet,
} from 'lucide-react';
import Link from 'next/link';

export default function TrialBalancePage() {
  const [report, setReport] = useState<TrialBalanceReport | null>(null);
  const [asOfDate, setAsOfDate] = useState<string>('');
  const [includeZero, setIncludeZero] = useState<boolean>(false);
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
      if (includeZero) query.set('include_zero_balances', 'true');
      const qs = query.toString() ? `?${query.toString()}` : '';
      await api.downloadFile(
        `/exports/trial-balance/${type}${qs}`,
        `Trial_Balance_${asOfDate || 'current'}.${type === 'pdf' ? 'pdf' : 'xlsx'}`
      );
    } catch (err: any) {
      alert(err.message || `Failed to export ${type.toUpperCase()}`);
    } finally {
      if (type === 'pdf') setExportingPdf(false);
      else setExportingExcel(false);
    }
  };

  const fetchReport = async (dateVal?: string, zeroVal?: boolean) => {
    try {
      setLoading(true);
      setError(null);
      const res = await api.getTrialBalance({
        as_of_date: dateVal || undefined,
        include_zero_balances: zeroVal !== undefined ? zeroVal : includeZero,
      });
      setReport(res);
      if (!asOfDate && res.as_of_date) {
        setAsOfDate(res.as_of_date);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch Trial Balance report');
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
    fetchReport(val, includeZero);
  };

  const handleToggleZero = () => {
    const nextVal = !includeZero;
    setIncludeZero(nextVal);
    fetchReport(asOfDate, nextVal);
  };

  const formatMoney = (val: string | number, curr: string = 'USD') => {
    const num = Number(val);
    if (isNaN(num) || num === 0) return '—';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: curr,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(num);
  };

  const formatTotalMoney = (val: string | number, curr: string = 'USD') => {
    const num = Number(val);
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: curr,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(isNaN(num) ? 0 : num);
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC] min-h-screen">
      <Header
        title="Trial Balance"
        subtitle="Verification of Equal Debits and Credits Across All Ledger Accounts"
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Controls Bar */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-sm flex flex-col md:flex-row items-stretch md:items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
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

            <button
              onClick={handleToggleZero}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-semibold border transition-all ${
                includeZero
                  ? 'bg-indigo-50 border-indigo-200 text-indigo-700'
                  : 'bg-white border-[#E6EBF2] text-slate-600 hover:bg-slate-50'
              }`}
            >
              <Filter className="w-3.5 h-3.5" />
              <span>{includeZero ? 'Zero Balances Shown' : 'Zero Balances Hidden'}</span>
            </button>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => handleExport('pdf')}
              disabled={exportingPdf || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-rose-700 hover:bg-rose-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Trial Balance as PDF"
            >
              <Download className={`w-3.5 h-3.5 ${exportingPdf ? 'animate-bounce' : ''}`} />
              <span>{exportingPdf ? 'Exporting...' : 'Export PDF'}</span>
            </button>
            <button
              onClick={() => handleExport('excel')}
              disabled={exportingExcel || loading}
              className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-white border border-[#E6EBF2] text-xs font-semibold text-emerald-700 hover:bg-emerald-50 shadow-sm transition-all disabled:opacity-50"
              title="Export Trial Balance as Excel Spreadsheet"
            >
              <FileSpreadsheet className={`w-3.5 h-3.5 ${exportingExcel ? 'animate-bounce' : ''}`} />
              <span>{exportingExcel ? 'Exporting...' : 'Export Excel'}</span>
            </button>
            <button
              onClick={() => fetchReport(asOfDate, includeZero)}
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
              <h4 className="text-xs font-bold text-rose-800">Error Loading Trial Balance</h4>
              <p className="text-xs text-rose-700">{error}</p>
            </div>
          </div>
        )}

        {/* Balance Status Banner */}
        {report && (
          <div
            className={`rounded-xl border p-4 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4 transition-all ${
              report.is_balanced
                ? 'bg-emerald-50/70 border-emerald-200 text-emerald-900'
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
                    {report.is_balanced ? 'Trial Balance Reconciled' : 'Trial Balance Out of Balance'}
                  </span>
                  <span
                    className={`text-[10px] font-extrabold uppercase px-2 py-0.5 rounded-full ${
                      report.is_balanced
                        ? 'bg-emerald-200 text-emerald-800'
                        : 'bg-rose-200 text-rose-800'
                    }`}
                  >
                    {report.is_balanced ? 'Balanced' : 'Discrepancy'}
                  </span>
                </h3>
                <p className="text-xs opacity-80">
                  {report.is_balanced
                    ? 'Total debits exactly match total credits across all active ledger accounts.'
                    : `Debits and credits do not match. Discrepancy amount: ${formatTotalMoney(
                        report.difference,
                        report.currency
                      )}`}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-6 text-xs">
              <div>
                <span className="block text-[10px] uppercase font-bold text-slate-500">
                  Reporting Company
                </span>
                <span className="font-semibold text-[#172C4D]">{report.company_name}</span>
              </div>
              <div>
                <span className="block text-[10px] uppercase font-bold text-slate-500">As of Date</span>
                <span className="font-semibold text-[#172C4D]">{report.as_of_date}</span>
              </div>
            </div>
          </div>
        )}

        {/* Report Table Card */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-sm overflow-hidden">
          {/* Card Header */}
          <div className="px-6 py-4 border-b border-[#E6EBF2] flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Scale className="w-4 h-4 text-indigo-600" />
              <h2 className="text-xs font-bold text-[#172C4D] uppercase tracking-wider">
                Unadjusted Ledger Balances
              </h2>
            </div>
            {report && (
              <span className="text-xs text-slate-500">
                {report.accounts.length} {report.accounts.length === 1 ? 'account' : 'accounts'} with balances
              </span>
            )}
          </div>

          {/* Table */}
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-[#F8FAFC] border-b border-[#E6EBF2] text-[11px] font-bold text-slate-500 uppercase tracking-wider">
                  <th className="py-3 px-4 w-28">Account Code</th>
                  <th className="py-3 px-4">Account Name</th>
                  <th className="py-3 px-4 w-32">Type</th>
                  <th className="py-3 px-4 text-right w-44">Debit ({report?.currency || 'USD'})</th>
                  <th className="py-3 px-4 text-right w-44">Credit ({report?.currency || 'USD'})</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E6EBF2] text-xs text-slate-700">
                {loading && !report ? (
                  Array.from({ length: 6 }).map((_, i) => (
                    <tr key={i} className="animate-pulse">
                      <td className="py-3.5 px-4">
                        <div className="h-4 bg-slate-200 rounded w-16" />
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="h-4 bg-slate-200 rounded w-48" />
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="h-4 bg-slate-200 rounded w-20" />
                      </td>
                      <td className="py-3.5 px-4 text-right">
                        <div className="h-4 bg-slate-200 rounded w-24 ml-auto" />
                      </td>
                      <td className="py-3.5 px-4 text-right">
                        <div className="h-4 bg-slate-200 rounded w-24 ml-auto" />
                      </td>
                    </tr>
                  ))
                ) : !report || report.accounts.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="py-12 text-center">
                      <div className="max-w-sm mx-auto space-y-3">
                        <div className="w-12 h-12 rounded-full bg-slate-100 text-slate-400 flex items-center justify-center mx-auto">
                          <Layers className="w-6 h-6" />
                        </div>
                        <h4 className="text-xs font-bold text-[#172C4D]">No Account Balances Found</h4>
                        <p className="text-xs text-slate-500">
                          No posted journal activity found up to {asOfDate || 'the selected date'}. Post journal
                          entries in the General Journal to generate balances.
                        </p>
                        <div className="pt-2">
                          <Link
                            href="/journal"
                            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] transition-all"
                          >
                            <span>Open General Journal</span>
                            <ArrowRight className="w-3.5 h-3.5" />
                          </Link>
                        </div>
                      </div>
                    </td>
                  </tr>
                ) : (
                  report.accounts.map((row) => (
                    <tr key={row.account_id} className="hover:bg-slate-50 transition-colors">
                      <td className="py-3 px-4 font-mono font-semibold text-[#172C4D]">
                        <Link
                          href={`/ledger?account=${row.account_id}`}
                          className="hover:underline hover:text-indigo-600 transition-colors"
                        >
                          {row.account_code}
                        </Link>
                      </td>
                      <td className="py-3 px-4">
                        <div className="font-semibold text-[#172C4D]">{row.account_name}</div>
                        {row.parent_name && (
                          <div className="text-[10px] text-slate-400">
                            {row.parent_code ? `${row.parent_code} - ` : ''}
                            {row.parent_name}
                          </div>
                        )}
                      </td>
                      <td className="py-3 px-4">
                        <AccountTypeBadge type={row.account_type} />
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800 font-medium">
                        {formatMoney(row.debit_balance, report.currency)}
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800 font-medium">
                        {formatMoney(row.credit_balance, report.currency)}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>

              {/* Total Footer Row */}
              {report && report.accounts.length > 0 && (
                <tfoot>
                  <tr className="bg-[#F8FAFC] border-t-2 border-[#172C4D] font-bold text-xs text-[#172C4D]">
                    <td colSpan={3} className="py-4 px-4 text-right uppercase tracking-wider">
                      Total Unadjusted Balances:
                    </td>
                    <td className="py-4 px-4 text-right font-mono text-sm underline decoration-double decoration-slate-400">
                      {formatTotalMoney(report.total_debits, report.currency)}
                    </td>
                    <td className="py-4 px-4 text-right font-mono text-sm underline decoration-double decoration-slate-400">
                      {formatTotalMoney(report.total_credits, report.currency)}
                    </td>
                  </tr>
                </tfoot>
              )}
            </table>
          </div>
        </div>
      </main>
    </div>
  );
}
