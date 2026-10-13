'use client';

import React, { useEffect, useState, useMemo } from 'react';
import Header from '@/components/Header';
import { JournalStatusBadge } from '@/components/Badge';
import JournalEntryModal from '@/components/JournalEntryModal';
import JournalDetailModal from '@/components/JournalDetailModal';
import JournalReversalModal from '@/components/JournalReversalModal';
import { api } from '@/lib/api';
import { Account, JournalEntry } from '@/types/finance';
import {
  BookOpen,
  Plus,
  Search,
  Filter,
  CheckCircle2,
  AlertCircle,
  RotateCcw,
  Clock,
  Eye,
  Trash2,
  Edit2,
  Lock,
  RefreshCw,
  FileSpreadsheet,
  ArrowRight,
  TrendingUp,
  ShieldCheck,
  Calendar,
} from 'lucide-react';
import Link from 'next/link';

export default function JournalPage() {
  const [entries, setEntries] = useState<JournalEntry[]>([]);
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Filters
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('ALL');
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');

  // Modals
  const [isEntryModalOpen, setIsEntryModalOpen] = useState(false);
  const [editingEntry, setEditingEntry] = useState<JournalEntry | null>(null);
  const [detailEntry, setDetailEntry] = useState<JournalEntry | null>(null);
  const [reversalEntry, setReversalEntry] = useState<JournalEntry | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [entriesRes, accountsRes] = await Promise.all([
        api.getJournalEntries({
          status: statusFilter !== 'ALL' ? statusFilter : undefined,
          search: searchQuery.trim() || undefined,
          start_date: startDate || undefined,
          end_date: endDate || undefined,
        }),
        api.getAccounts(),
      ]);
      setEntries(entriesRes);
      setAccounts(accountsRes);
    } catch (err: any) {
      setError(err.message || 'Failed to load journal entries from API');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [statusFilter, startDate, endDate]);

  const showNotification = (msg: string) => {
    setSuccessMessage(msg);
    setTimeout(() => {
      setSuccessMessage(null);
    }, 4500);
  };

  // Filter entries in memory for quick search string matching
  const filteredEntries = useMemo(() => {
    if (!searchQuery.trim()) return entries;
    const q = searchQuery.toLowerCase().trim();
    return entries.filter(
      (e) =>
        e.entry_number.toLowerCase().includes(q) ||
        e.description.toLowerCase().includes(q) ||
        (e.reference && e.reference.toLowerCase().includes(q))
    );
  }, [entries, searchQuery]);

  // Aggregate Metrics
  const metrics = useMemo(() => {
    let postedCount = 0;
    let draftCount = 0;
    let postedVolume = 0;
    let reversedCount = 0;

    entries.forEach((e) => {
      if (e.status === 'POSTED') {
        postedCount++;
        postedVolume += Number(e.total_debit) || 0;
      } else if (e.status === 'DRAFT') {
        draftCount++;
      }
      if (e.is_reversed || e.reversal_of_id) {
        reversedCount++;
      }
    });

    return {
      total: entries.length,
      postedCount,
      draftCount,
      postedVolume,
      reversedCount,
    };
  }, [entries]);

  const handleQuickPost = async (entry: JournalEntry) => {
    const confirmMsg = `Post journal entry ${entry.entry_number} directly to the General Ledger? This transaction will become permanently immutable.`;
    if (!window.confirm(confirmMsg)) return;

    try {
      const posted = await api.postJournalEntry(entry.id, {
        posted_by: 'Authorized Accountant',
      });
      showNotification(`Journal entry ${posted.entry_number} posted successfully to the ledger.`);
      await loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to post entry.');
    }
  };

  const handleQuickDelete = async (entry: JournalEntry) => {
    const confirmMsg = `Delete draft entry ${entry.entry_number}? This cannot be undone.`;
    if (!window.confirm(confirmMsg)) return;

    try {
      await api.deleteJournalEntry(entry.id);
      showNotification(`Draft entry ${entry.entry_number} deleted.`);
      await loadData();
    } catch (err: any) {
      setError(err.message || 'Failed to delete draft entry.');
    }
  };

  const resetFilters = () => {
    setSearchQuery('');
    setStatusFilter('ALL');
    setStartDate('');
    setEndDate('');
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="General Journal"
        subtitle="Multi-Line Double-Entry Transaction Ledger & Posting Engine"
        actionButton={
          <div className="flex items-center gap-2.5">
            <Link
              href="/ledger"
              className="px-3.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 flex items-center gap-1.5 shadow-sm transition-all"
            >
              <FileSpreadsheet className="w-3.5 h-3.5 text-blue-600" />
              <span>View General Ledger</span>
            </Link>
            <button
              onClick={() => {
                setEditingEntry(null);
                setIsEntryModalOpen(true);
              }}
              className="px-4 py-1.5 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] flex items-center gap-1.5 shadow-sm transition-all"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>New Journal Entry</span>
            </button>
          </div>
        }
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Success Alert */}
        {successMessage && (
          <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center gap-2.5 shadow-sm animate-fade-in">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span className="font-medium">{successMessage}</span>
          </div>
        )}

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

        {/* Financial Metrics Row */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card space-y-1">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Total Recorded Entries
            </span>
            <div className="flex items-baseline justify-between pt-1">
              <span className="text-2xl font-bold font-mono text-[#172C4D]">
                {metrics.total}
              </span>
              <span className="text-[11px] text-slate-500 font-medium">All Batches</span>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card space-y-1">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Posted Ledger Volume
            </span>
            <div className="flex items-baseline justify-between pt-1">
              <span className="text-2xl font-bold font-mono text-emerald-700">
                ${metrics.postedVolume.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
              </span>
              <span className="text-[11px] text-emerald-600 font-medium">
                {metrics.postedCount} Posted
              </span>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card space-y-1">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Unposted Drafts
            </span>
            <div className="flex items-baseline justify-between pt-1">
              <span className="text-2xl font-bold font-mono text-amber-700">
                {metrics.draftCount}
              </span>
              <span className="text-[11px] text-amber-600 font-medium">Awaiting Posting</span>
            </div>
          </div>

          <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-card space-y-1">
            <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Reversal Audit Records
            </span>
            <div className="flex items-baseline justify-between pt-1">
              <span className="text-2xl font-bold font-mono text-purple-700">
                {metrics.reversedCount}
              </span>
              <span className="text-[11px] text-purple-600 font-medium">Offset Entries</span>
            </div>
          </div>
        </div>

        {/* Filter and Search Bar */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-card space-y-4">
          <div className="flex flex-col lg:flex-row items-stretch lg:items-center justify-between gap-3">
            {/* Search Input */}
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                placeholder="Search by entry #, reference, or narration..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-9 pr-4 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] transition-colors"
              />
            </div>

            {/* Status Pills */}
            <div className="flex items-center gap-1.5 overflow-x-auto pb-1 lg:pb-0">
              {[
                { id: 'ALL', label: 'All Entries' },
                { id: 'POSTED', label: 'Posted' },
                { id: 'DRAFT', label: 'Drafts' },
                { id: 'VOID', label: 'Voided' },
              ].map((pill) => (
                <button
                  key={pill.id}
                  onClick={() => setStatusFilter(pill.id)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap transition-all ${
                    statusFilter === pill.id
                      ? 'bg-[#172C4D] text-white shadow-sm'
                      : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                  }`}
                >
                  {pill.label}
                </button>
              ))}
            </div>

            {/* Date Range Pickers */}
            <div className="flex flex-wrap items-center gap-2">
              <div className="flex items-center gap-1.5 text-xs text-slate-600">
                <span className="text-slate-400 text-[11px]">From:</span>
                <input
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="px-2.5 py-1.5 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
                />
              </div>

              <div className="flex items-center gap-1.5 text-xs text-slate-600">
                <span className="text-slate-400 text-[11px]">To:</span>
                <input
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="px-2.5 py-1.5 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
                />
              </div>

              {(searchQuery || statusFilter !== 'ALL' || startDate || endDate) && (
                <button
                  onClick={resetFilters}
                  className="px-2.5 py-1.5 text-xs font-semibold text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg transition-colors"
                >
                  Reset
                </button>
              )}

              <button
                onClick={loadData}
                className="p-2 border border-[#E6EBF2] rounded-lg text-slate-500 hover:bg-slate-50 transition-colors"
                title="Refresh entries"
              >
                <RefreshCw className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        {/* Journal Entries Table */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-[#E6EBF2] text-[11px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-50/70">
                  <th className="py-3 px-4 w-32">Effective Date</th>
                  <th className="py-3 px-4 w-40">Entry #</th>
                  <th className="py-3 px-4 w-32">Reference</th>
                  <th className="py-3 px-4">Narration / Description</th>
                  <th className="py-3 px-4 w-28">Status</th>
                  <th className="py-3 px-4 w-36 text-right">Debit / Credit ($)</th>
                  <th className="py-3 px-4 text-right w-44">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E6EBF2]">
                {loading ? (
                  <tr>
                    <td colSpan={7} className="py-12 text-center text-slate-400">
                      Loading journal entries from PostgreSQL...
                    </td>
                  </tr>
                ) : filteredEntries.length > 0 ? (
                  filteredEntries.map((entry) => {
                    const isReversal = Boolean(entry.reversal_of_id);
                    const isReversed = Boolean(entry.is_reversed || entry.reversed_by_id);

                    return (
                      <tr
                        key={entry.id}
                        className="hover:bg-slate-50/80 transition-colors cursor-pointer"
                        onClick={() => setDetailEntry(entry)}
                      >
                        <td className="py-3.5 px-4 font-mono font-medium text-slate-700 whitespace-nowrap">
                          {entry.date}
                        </td>
                        <td className="py-3.5 px-4 whitespace-nowrap">
                          <div className="flex items-center gap-1.5">
                            <span className="font-mono font-bold text-[#172C4D]">
                              {entry.entry_number}
                            </span>
                            {isReversed && (
                              <span
                                className="p-0.5 rounded bg-purple-100 text-purple-700 text-[10px]"
                                title={`Reversed by ${entry.reversal_entry_number || 'offsetting entry'}`}
                              >
                                <RotateCcw className="w-3 h-3" />
                              </span>
                            )}
                            {isReversal && (
                              <span
                                className="p-0.5 rounded bg-indigo-100 text-indigo-700 text-[10px]"
                                title={`Reversal of ${entry.reversed_entry_number || 'original entry'}`}
                              >
                                <RotateCcw className="w-3 h-3" />
                              </span>
                            )}
                          </div>
                        </td>
                        <td className="py-3.5 px-4 font-mono text-slate-600 text-[11px] whitespace-nowrap">
                          {entry.reference || <span className="text-slate-300 italic">—</span>}
                        </td>
                        <td className="py-3.5 px-4">
                          <div className="text-slate-800 font-medium line-clamp-1 max-w-md">
                            {entry.description}
                          </div>
                          <div className="text-[10px] text-slate-400 mt-0.5 font-mono">
                            {entry.lines?.length || 0} line distributions
                          </div>
                        </td>
                        <td className="py-3.5 px-4 whitespace-nowrap">
                          <JournalStatusBadge
                            status={entry.status}
                            isReversed={isReversed}
                            isReversal={isReversal}
                          />
                        </td>
                        <td className="py-3.5 px-4 text-right font-mono font-bold text-[#172C4D] whitespace-nowrap">
                          ${Number(entry.total_debit).toLocaleString(undefined, {
                            minimumFractionDigits: 2,
                            maximumFractionDigits: 2,
                          })}
                        </td>
                        <td
                          className="py-3.5 px-4 text-right whitespace-nowrap"
                          onClick={(e) => e.stopPropagation()}
                        >
                          <div className="flex items-center justify-end gap-1">
                            <button
                              onClick={() => setDetailEntry(entry)}
                              className="p-1.5 rounded hover:bg-slate-100 text-slate-500 hover:text-[#172C4D] transition-colors"
                              title="View Details"
                            >
                              <Eye className="w-3.5 h-3.5" />
                            </button>

                            {entry.status === 'DRAFT' && (
                              <>
                                <button
                                  onClick={() => handleQuickPost(entry)}
                                  className="p-1.5 rounded hover:bg-emerald-50 text-emerald-600 transition-colors"
                                  title="Post to Ledger"
                                >
                                  <Lock className="w-3.5 h-3.5" />
                                </button>
                                <button
                                  onClick={() => {
                                    setEditingEntry(entry);
                                    setIsEntryModalOpen(true);
                                  }}
                                  className="p-1.5 rounded hover:bg-slate-100 text-slate-500 hover:text-[#172C4D] transition-colors"
                                  title="Edit Draft"
                                >
                                  <Edit2 className="w-3.5 h-3.5" />
                                </button>
                                <button
                                  onClick={() => handleQuickDelete(entry)}
                                  className="p-1.5 rounded hover:bg-rose-50 text-slate-400 hover:text-rose-600 transition-colors"
                                  title="Delete Draft"
                                >
                                  <Trash2 className="w-3.5 h-3.5" />
                                </button>
                              </>
                            )}

                            {entry.status === 'POSTED' && !isReversed && (
                              <button
                                onClick={() => setReversalEntry(entry)}
                                className="p-1.5 rounded hover:bg-purple-50 text-slate-400 hover:text-purple-700 transition-colors"
                                title="Reverse Entry"
                              >
                                <RotateCcw className="w-3.5 h-3.5" />
                              </button>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })
                ) : (
                  <tr>
                    <td colSpan={7} className="py-14 text-center">
                      <div className="w-12 h-12 rounded-full bg-slate-100 text-slate-400 flex items-center justify-center mx-auto mb-3">
                        <BookOpen className="w-6 h-6" />
                      </div>
                      <h4 className="text-sm font-bold text-[#172C4D]">No Journal Entries Found</h4>
                      <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
                        No transactions match your current search or date range filters. Create a new journal entry to begin recording transactions.
                      </p>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Footer Bar */}
          <div className="px-5 py-3 border-t border-[#E6EBF2] bg-slate-50/50 flex items-center justify-between text-xs text-slate-500">
            <span>
              Showing {filteredEntries.length} of {entries.length} entries
            </span>
            <span className="font-mono text-[11px]">
              GAAP Compliant Multi-Line Double-Entry Ledger
            </span>
          </div>
        </div>
      </main>

      {/* Create / Edit Modal */}
      <JournalEntryModal
        isOpen={isEntryModalOpen}
        onClose={() => {
          setIsEntryModalOpen(false);
          setEditingEntry(null);
        }}
        onSuccess={(saved) => {
          showNotification(
            `Journal entry ${saved.entry_number} ${saved.status === 'POSTED' ? 'posted' : 'saved as draft'}.`
          );
          loadData();
        }}
        editingEntry={editingEntry}
        accounts={accounts}
      />

      {/* Detail Modal */}
      <JournalDetailModal
        isOpen={Boolean(detailEntry)}
        onClose={() => setDetailEntry(null)}
        entry={detailEntry}
        onEditDraft={(entry) => {
          setEditingEntry(entry);
          setIsEntryModalOpen(true);
        }}
        onPostSuccess={(posted) => {
          showNotification(`Journal entry ${posted.entry_number} posted to ledger.`);
          loadData();
        }}
        onDeleteSuccess={(id) => {
          showNotification(`Draft entry deleted.`);
          loadData();
        }}
        onRequestReversal={(entry) => {
          setReversalEntry(entry);
        }}
      />

      {/* Reversal Confirmation Modal */}
      <JournalReversalModal
        isOpen={Boolean(reversalEntry)}
        onClose={() => setReversalEntry(null)}
        entry={reversalEntry}
        onSuccess={(reversed) => {
          showNotification(
            `Reversal entry ${reversed.entry_number} posted successfully, offsetting original transaction.`
          );
          loadData();
        }}
      />
    </div>
  );
}
