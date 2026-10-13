'use client';

import React, { useEffect, useState, useMemo } from 'react';
import Header from '@/components/Header';
import { AccountTypeBadge } from '@/components/Badge';
import JournalDetailModal from '@/components/JournalDetailModal';
import { api } from '@/lib/api';
import {
  Account,
  AccountLedgerReport,
  LedgerAccountSummaryItem,
  JournalEntry,
} from '@/types/finance';
import {
  FileSpreadsheet,
  Search,
  Calendar,
  Layers,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  RefreshCw,
  AlertCircle,
  ExternalLink,
  BookOpen,
  Filter,
  CheckCircle2,
  ChevronRight,
  List,
  Sparkles,
  PieChart,
} from 'lucide-react';
import Link from 'next/link';

export default function LedgerPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [selectedAccountId, setSelectedAccountId] = useState<string>('');
  const [report, setReport] = useState<AccountLedgerReport | null>(null);
  const [summaryList, setSummaryList] = useState<LedgerAccountSummaryItem[]>([]);
  const [activeTab, setActiveTab] = useState<'individual' | 'summary'>('individual');

  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Date filters
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');

  // Search in accounts dropdown
  const [accountSearch, setAccountSearch] = useState<string>('');

  // Journal detail modal (when clicking an entry from the ledger)
  const [selectedJournal, setSelectedJournal] = useState<JournalEntry | null>(null);
  const [journalModalLoading, setJournalModalLoading] = useState(false);

  // Initial load: get accounts & ledger summary
  const loadInitial = async () => {
    try {
      setInitialLoading(true);
      setError(null);
      const [acctRes, sumRes] = await Promise.all([
        api.getAccounts({ is_postable: true, is_active: true }),
        api.getLedgerSummary(),
      ]);
      setAccounts(acctRes);
      setSummaryList(sumRes);

      // Default select the first account with transactions or simply the first account
      if (acctRes.length > 0) {
        const foundWithTx = sumRes.find((s) => s.posted_lines_count > 0);
        const defaultId = foundWithTx ? foundWithTx.account_id : acctRes[0].id;
        setSelectedAccountId(defaultId);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to initialize General Ledger data');
    } finally {
      setInitialLoading(false);
    }
  };

  useEffect(() => {
    loadInitial();
  }, []);

  // Fetch report whenever account or date range changes
  const loadReport = async (acctId: string, sDate?: string, eDate?: string) => {
    if (!acctId) return;
    try {
      setLoading(true);
      setError(null);
      const res = await api.getAccountLedger(acctId, {
        start_date: sDate || undefined,
        end_date: eDate || undefined,
      });
      setReport(res);
    } catch (err: any) {
      setError(err.message || 'Failed to load account ledger report');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedAccountId) {
      loadReport(selectedAccountId, startDate, endDate);
    }
  }, [selectedAccountId, startDate, endDate]);

  // Date range presets
  const handleDatePreset = (preset: 'ALL' | 'THIS_MONTH' | 'THIS_YEAR' | 'Q1') => {
    const now = new Date();
    const year = now.getFullYear();

    if (preset === 'ALL') {
      setStartDate('');
      setEndDate('');
    } else if (preset === 'THIS_MONTH') {
      const month = String(now.getMonth() + 1).padStart(2, '0');
      const lastDay = new Date(year, now.getMonth() + 1, 0).getDate();
      setStartDate(`${year}-${month}-01`);
      setEndDate(`${year}-${month}-${lastDay}`);
    } else if (preset === 'THIS_YEAR') {
      setStartDate(`${year}-01-01`);
      setEndDate(`${year}-12-31`);
    } else if (preset === 'Q1') {
      setStartDate(`${year}-01-01`);
      setEndDate(`${year}-03-31`);
    }
  };

  // Open journal detail modal by ID
  const handleViewJournalEntry = async (journalId: string) => {
    try {
      setJournalModalLoading(true);
      const entry = await api.getJournalEntry(journalId);
      setSelectedJournal(entry);
    } catch (err: any) {
      setError(err.message || 'Failed to fetch journal entry details');
    } finally {
      setJournalModalLoading(false);
    }
  };

  const selectedAccount = useMemo(() => {
    return accounts.find((a) => a.id === selectedAccountId);
  }, [accounts, selectedAccountId]);

  // Filter accounts for selector
  const filteredAccounts = useMemo(() => {
    if (!accountSearch.trim()) return accounts;
    const q = accountSearch.toLowerCase().trim();
    return accounts.filter(
      (a) => a.code.toLowerCase().includes(q) || a.name.toLowerCase().includes(q)
    );
  }, [accounts, accountSearch]);

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="General Ledger"
        subtitle="Individual Account Running Balances and Master Activity Ledgers"
        actionButton={
          <div className="flex items-center gap-2.5">
            <Link
              href="/journal"
              className="px-3.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 flex items-center gap-1.5 shadow-sm transition-all"
            >
              <BookOpen className="w-3.5 h-3.5 text-blue-600" />
              <span>General Journal</span>
            </Link>
          </div>
        }
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Error Alert */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-start gap-3 shadow-sm">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
            <div className="flex-1">
              <span className="font-bold block">Error</span>
              <span>{error}</span>
            </div>
            <button
              onClick={() => setError(null)}
              className="text-xs font-semibold underline text-rose-700"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* View Mode Tabs: Individual Account vs Master Trial Balance Summary */}
        <div className="flex items-center justify-between border-b border-[#E6EBF2] pb-3">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setActiveTab('individual')}
              className={`px-4 py-2 rounded-lg text-xs font-bold transition-all flex items-center gap-2 ${
                activeTab === 'individual'
                  ? 'bg-[#172C4D] text-white shadow-sm'
                  : 'bg-white text-slate-600 hover:bg-slate-100 border border-[#E6EBF2]'
              }`}
            >
              <FileSpreadsheet className="w-3.5 h-3.5" />
              <span>Account Ledger Statement</span>
            </button>

            <button
              onClick={() => setActiveTab('summary')}
              className={`px-4 py-2 rounded-lg text-xs font-bold transition-all flex items-center gap-2 ${
                activeTab === 'summary'
                  ? 'bg-[#172C4D] text-white shadow-sm'
                  : 'bg-white text-slate-600 hover:bg-slate-100 border border-[#E6EBF2]'
              }`}
            >
              <List className="w-3.5 h-3.5" />
              <span>All Accounts Summary</span>
            </button>
          </div>

          <div className="flex items-center gap-2 text-xs text-slate-500 font-mono">
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
            <span>Strict Single Source of Truth (POSTED Lines Only)</span>
          </div>
        </div>

        {activeTab === 'individual' ? (
          <>
            {/* Account Selector & Date Range Toolbar */}
            <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card space-y-4">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-center">
                {/* Account Dropdown */}
                <div className="lg:col-span-5">
                  <label className="block text-xs font-bold text-[#172C4D] mb-1.5">
                    Select General Ledger Account
                  </label>
                  <select
                    value={selectedAccountId}
                    onChange={(e) => setSelectedAccountId(e.target.value)}
                    className="w-full px-3 py-2 text-xs font-semibold rounded-lg border border-[#E6EBF2] bg-white text-slate-800 focus:outline-none focus:border-[#172C4D]"
                  >
                    {accounts.map((acct) => (
                      <option key={acct.id} value={acct.id}>
                        {acct.code} — {acct.name} ({acct.type})
                      </option>
                    ))}
                  </select>
                </div>

                {/* Date Filters */}
                <div className="lg:col-span-4 flex items-center gap-2">
                  <div className="flex-1">
                    <label className="block text-[11px] font-semibold text-slate-500 mb-1">
                      Start Date
                    </label>
                    <input
                      type="date"
                      value={startDate}
                      onChange={(e) => setStartDate(e.target.value)}
                      className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
                    />
                  </div>
                  <div className="flex-1">
                    <label className="block text-[11px] font-semibold text-slate-500 mb-1">
                      End Date
                    </label>
                    <input
                      type="date"
                      value={endDate}
                      onChange={(e) => setEndDate(e.target.value)}
                      className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
                    />
                  </div>
                </div>

                {/* Quick Presets */}
                <div className="lg:col-span-3">
                  <label className="block text-[11px] font-semibold text-slate-500 mb-1">
                    Date Presets
                  </label>
                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={() => handleDatePreset('ALL')}
                      className={`px-2.5 py-1.5 text-[11px] font-semibold rounded border transition-colors ${
                        !startDate && !endDate
                          ? 'bg-[#172C4D] text-white border-[#172C4D]'
                          : 'bg-slate-50 text-slate-600 border-[#E6EBF2] hover:bg-slate-100'
                      }`}
                    >
                      All Time
                    </button>
                    <button
                      onClick={() => handleDatePreset('THIS_MONTH')}
                      className="px-2.5 py-1.5 text-[11px] font-semibold rounded border bg-slate-50 text-slate-600 border-[#E6EBF2] hover:bg-slate-100 transition-colors"
                    >
                      This Month
                    </button>
                    <button
                      onClick={() => handleDatePreset('THIS_YEAR')}
                      className="px-2.5 py-1.5 text-[11px] font-semibold rounded border bg-slate-50 text-slate-600 border-[#E6EBF2] hover:bg-slate-100 transition-colors"
                    >
                      This Year
                    </button>
                    <button
                      onClick={() => loadReport(selectedAccountId, startDate, endDate)}
                      className="p-1.5 rounded border border-[#E6EBF2] text-slate-500 hover:bg-slate-100 transition-colors"
                      title="Refresh statement"
                    >
                      <RefreshCw className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>
            </div>

            {/* Account Financial KPI Banner */}
            {report && (
              <div className="bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-card space-y-6">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-[#E6EBF2] pb-5">
                  <div className="space-y-1">
                    <div className="flex items-center gap-3">
                      <span className="font-mono text-xl font-bold text-[#172C4D]">
                        {report.account_code}
                      </span>
                      <span className="text-lg font-bold text-slate-800">
                        {report.account_name}
                      </span>
                      <AccountTypeBadge type={report.account_type} />
                    </div>
                    <div className="flex items-center gap-2 text-xs text-slate-500">
                      <span>Normal Balance: <strong className="text-slate-700">{report.normal_balance}</strong></span>
                      <span>•</span>
                      <span>
                        Reporting Period:{' '}
                        <strong className="text-slate-700 font-mono">
                          {report.start_date || 'Beginning'} — {report.end_date || 'Present'}
                        </strong>
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <div className="text-right">
                      <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block">
                        Net Closing Balance
                      </span>
                      <span className="font-mono text-xl font-bold text-[#172C4D]">
                        {report.closing_balance_formatted}
                      </span>
                    </div>
                  </div>
                </div>

                {/* 5-Card Financial Breakdown */}
                <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                  <div className="p-4 rounded-xl bg-slate-50 border border-[#E6EBF2] space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block">
                      Opening Balance
                    </span>
                    <span className="text-base font-bold font-mono text-slate-700 block">
                      ${Math.abs(Number(report.opening_balance)).toLocaleString(undefined, {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      })}{' '}
                      <span className="text-xs text-slate-500">{report.opening_balance_type}</span>
                    </span>
                    <span className="text-[10px] text-slate-400 block">
                      Prior to period start
                    </span>
                  </div>

                  <div className="p-4 rounded-xl bg-blue-50/50 border border-blue-100 space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-blue-700 block">
                      Total Debits (+)
                    </span>
                    <span className="text-base font-bold font-mono text-blue-900 block">
                      ${Number(report.total_debits).toLocaleString(undefined, {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      })}
                    </span>
                    <span className="text-[10px] text-blue-600 block">
                      Period debits added
                    </span>
                  </div>

                  <div className="p-4 rounded-xl bg-amber-50/50 border border-amber-100 space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-amber-700 block">
                      Total Credits (-)
                    </span>
                    <span className="text-base font-bold font-mono text-amber-900 block">
                      ${Number(report.total_credits).toLocaleString(undefined, {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      })}
                    </span>
                    <span className="text-[10px] text-amber-600 block">
                      Period credits offset
                    </span>
                  </div>

                  <div className="p-4 rounded-xl bg-slate-50 border border-[#E6EBF2] space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block">
                      Net Period Change
                    </span>
                    <span className="text-base font-bold font-mono text-slate-800 block">
                      ${Math.abs(Number(report.net_change)).toLocaleString(undefined, {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      })}{' '}
                      <span className="text-xs text-slate-500">
                        {Number(report.net_change) >= 0 ? 'Dr' : 'Cr'}
                      </span>
                    </span>
                    <span className="text-[10px] text-slate-400 block">
                      Debits minus Credits
                    </span>
                  </div>

                  <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-800 block">
                      Closing Balance
                    </span>
                    <span className="text-base font-bold font-mono text-emerald-950 block">
                      {report.closing_balance_formatted}
                    </span>
                    <span className="text-[10px] text-emerald-700 block">
                      Calculated running total
                    </span>
                  </div>
                </div>
              </div>
            )}

            {/* General Ledger Transactions Table */}
            <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-card overflow-hidden">
              <div className="p-4 border-b border-[#E6EBF2] flex items-center justify-between">
                <div>
                  <h3 className="text-sm font-bold text-[#172C4D]">
                    Account Running Ledger Transactions
                  </h3>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Immutable activity sequence strictly sourced from posted double-entry journals
                  </p>
                </div>

                <div className="text-xs font-mono font-semibold px-2.5 py-1 rounded bg-slate-100 text-slate-700">
                  {report?.transaction_count || 0} Transactions Recorded
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse text-xs">
                  <thead>
                    <tr className="border-b border-[#E6EBF2] text-[11px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-50/70">
                      <th className="py-3 px-4 w-28">Date</th>
                      <th className="py-3 px-4 w-36">Journal Entry #</th>
                      <th className="py-3 px-4 w-32">Reference</th>
                      <th className="py-3 px-4">Narration / Memo</th>
                      <th className="py-3 px-4 w-32 text-right">Debit ($)</th>
                      <th className="py-3 px-4 w-32 text-right">Credit ($)</th>
                      <th className="py-3 px-4 w-40 text-right">Running Balance</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#E6EBF2]">
                    {/* Opening Balance Row */}
                    {report && (
                      <tr className="bg-slate-50/50 font-semibold text-slate-600">
                        <td className="py-3 px-4 font-mono text-[11px]">
                          {report.start_date || 'Initial'}
                        </td>
                        <td className="py-3 px-4 font-mono text-[11px] text-slate-400">
                          —
                        </td>
                        <td className="py-3 px-4 text-slate-400">—</td>
                        <td className="py-3 px-4 italic text-slate-500">
                          Opening Balance Forward
                        </td>
                        <td className="py-3 px-4 text-right font-mono text-slate-400">—</td>
                        <td className="py-3 px-4 text-right font-mono text-slate-400">—</td>
                        <td className="py-3 px-4 text-right font-mono font-bold text-[#172C4D]">
                          ${Math.abs(Number(report.opening_balance)).toLocaleString(undefined, {
                            minimumFractionDigits: 2,
                            maximumFractionDigits: 2,
                          })}{' '}
                          <span className="text-[10px] text-slate-500">
                            {report.opening_balance_type}
                          </span>
                        </td>
                      </tr>
                    )}

                    {loading ? (
                      <tr>
                        <td colSpan={7} className="py-12 text-center text-slate-400">
                          Loading ledger activity from PostgreSQL...
                        </td>
                      </tr>
                    ) : report && report.transactions.length > 0 ? (
                      report.transactions.map((tx) => (
                        <tr
                          key={tx.line_id}
                          className="hover:bg-slate-50/80 transition-colors"
                        >
                          <td className="py-3 px-4 font-mono text-slate-700 whitespace-nowrap">
                            {tx.date}
                          </td>
                          <td className="py-3 px-4 whitespace-nowrap">
                            <button
                              onClick={() => handleViewJournalEntry(tx.journal_entry_id)}
                              className="font-mono font-bold text-blue-600 hover:text-blue-800 hover:underline flex items-center gap-1"
                              title="Inspect full journal entry"
                            >
                              <span>{tx.entry_number}</span>
                              <ExternalLink className="w-3 h-3 inline opacity-70" />
                            </button>
                          </td>
                          <td className="py-3 px-4 font-mono text-slate-500 text-[11px] whitespace-nowrap">
                            {tx.reference || <span className="text-slate-300 italic">—</span>}
                          </td>
                          <td className="py-3 px-4">
                            <div className="text-slate-800 line-clamp-1 max-w-md">
                              {tx.description}
                            </div>
                          </td>
                          <td className="py-3 px-4 text-right font-mono text-slate-800 whitespace-nowrap">
                            {Number(tx.debit) > 0 ? (
                              `$${Number(tx.debit).toLocaleString(undefined, {
                                minimumFractionDigits: 2,
                                maximumFractionDigits: 2,
                              })}`
                            ) : (
                              <span className="text-slate-300">—</span>
                            )}
                          </td>
                          <td className="py-3 px-4 text-right font-mono text-slate-800 whitespace-nowrap">
                            {Number(tx.credit) > 0 ? (
                              `$${Number(tx.credit).toLocaleString(undefined, {
                                minimumFractionDigits: 2,
                                maximumFractionDigits: 2,
                              })}`
                            ) : (
                              <span className="text-slate-300">—</span>
                            )}
                          </td>
                          <td className="py-3 px-4 text-right font-mono font-bold text-[#172C4D] whitespace-nowrap">
                            {tx.running_balance_formatted}
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan={7} className="py-12 text-center text-slate-400">
                          <p className="font-semibold text-slate-600">
                            No posted transactions found for this account in the specified date range.
                          </p>
                          <p className="text-[11px] text-slate-400 mt-1">
                            Only POSTED journal entries affect the General Ledger. Draft entries remain omitted.
                          </p>
                        </td>
                      </tr>
                    )}
                  </tbody>
                  {report && (
                    <tfoot>
                      <tr className="border-t-2 border-[#172C4D]/10 bg-slate-50 font-bold text-xs">
                        <td colSpan={4} className="py-3 px-4 text-right text-slate-600">
                          Period Totals & Ending Balance:
                        </td>
                        <td className="py-3 px-4 text-right font-mono text-blue-900">
                          ${Number(report.total_debits).toLocaleString(undefined, {
                            minimumFractionDigits: 2,
                            maximumFractionDigits: 2,
                          })}
                        </td>
                        <td className="py-3 px-4 text-right font-mono text-amber-900">
                          ${Number(report.total_credits).toLocaleString(undefined, {
                            minimumFractionDigits: 2,
                            maximumFractionDigits: 2,
                          })}
                        </td>
                        <td className="py-3 px-4 text-right font-mono text-emerald-950">
                          {report.closing_balance_formatted}
                        </td>
                      </tr>
                    </tfoot>
                  )}
                </table>
              </div>
            </div>
          </>
        ) : (
          /* All Accounts Summary View (Trial Balance Preview) */
          <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-card overflow-hidden">
            <div className="p-4 border-b border-[#E6EBF2] flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-[#172C4D]">
                  All Accounts Ledger Balance Overview
                </h3>
                <p className="text-xs text-slate-400 mt-0.5">
                  Real-time net balances for all active postable chart of accounts
                </p>
              </div>

              <div className="text-xs font-mono font-semibold px-2.5 py-1 rounded bg-slate-100 text-slate-700">
                {summaryList.length} Accounts
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#E6EBF2] text-[11px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-50/70">
                    <th className="py-3 px-4 w-28">Code</th>
                    <th className="py-3 px-4">Account Name</th>
                    <th className="py-3 px-4 w-32">Category</th>
                    <th className="py-3 px-4 w-28 text-center">Posted Lines</th>
                    <th className="py-3 px-4 w-36 text-right">Total Debits ($)</th>
                    <th className="py-3 px-4 w-36 text-right">Total Credits ($)</th>
                    <th className="py-3 px-4 w-40 text-right">Current Net Balance</th>
                    <th className="py-3 px-4 w-24 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E6EBF2]">
                  {summaryList.length > 0 ? (
                    summaryList.map((item) => (
                      <tr
                        key={item.account_id}
                        className="hover:bg-slate-50/80 transition-colors cursor-pointer"
                        onClick={() => {
                          setSelectedAccountId(item.account_id);
                          setActiveTab('individual');
                        }}
                      >
                        <td className="py-3 px-4 font-mono font-bold text-[#172C4D]">
                          {item.code}
                        </td>
                        <td className="py-3 px-4 font-medium text-slate-800">
                          {item.name}
                        </td>
                        <td className="py-3 px-4">
                          <AccountTypeBadge type={item.type} />
                        </td>
                        <td className="py-3 px-4 text-center font-mono text-slate-600">
                          {item.posted_lines_count}
                        </td>
                        <td className="py-3 px-4 text-right font-mono text-slate-800">
                          ${Number(item.total_debits).toLocaleString(undefined, {
                            minimumFractionDigits: 2,
                            maximumFractionDigits: 2,
                          })}
                        </td>
                        <td className="py-3 px-4 text-right font-mono text-slate-800">
                          ${Number(item.total_credits).toLocaleString(undefined, {
                            minimumFractionDigits: 2,
                            maximumFractionDigits: 2,
                          })}
                        </td>
                        <td className="py-3 px-4 text-right font-mono font-bold text-[#172C4D]">
                          {item.balance_formatted}
                        </td>
                        <td className="py-3 px-4 text-right" onClick={(e) => e.stopPropagation()}>
                          <button
                            onClick={() => {
                              setSelectedAccountId(item.account_id);
                              setActiveTab('individual');
                            }}
                            className="px-2 py-1 rounded border border-[#E6EBF2] bg-white text-slate-700 hover:bg-slate-50 font-semibold text-[11px] flex items-center gap-1 transition-all ml-auto"
                          >
                            <span>Ledger</span>
                            <ArrowRight className="w-3 h-3" />
                          </button>
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={8} className="py-12 text-center text-slate-400">
                        No accounts found.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>

      {/* Journal Entry Inspect Modal */}
      <JournalDetailModal
        isOpen={Boolean(selectedJournal)}
        onClose={() => setSelectedJournal(null)}
        entry={selectedJournal}
        onPostSuccess={() => {
          loadReport(selectedAccountId, startDate, endDate);
        }}
      />
    </div>
  );
}
