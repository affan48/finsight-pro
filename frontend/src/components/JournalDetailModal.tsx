'use client';

import React, { useState } from 'react';
import { JournalEntry } from '@/types/finance';
import { JournalStatusBadge, AccountTypeBadge } from '@/components/Badge';
import { api } from '@/lib/api';
import {
  X,
  Calendar,
  FileText,
  Clock,
  User,
  RotateCcw,
  CheckCircle2,
  AlertCircle,
  Trash2,
  Edit2,
  Lock,
  ArrowRight,
  ShieldCheck,
} from 'lucide-react';

interface JournalDetailModalProps {
  isOpen: boolean;
  onClose: () => void;
  entry: JournalEntry | null;
  onEditDraft?: (entry: JournalEntry) => void;
  onPostSuccess?: (entry: JournalEntry) => void;
  onDeleteSuccess?: (id: string) => void;
  onRequestReversal?: (entry: JournalEntry) => void;
}

export default function JournalDetailModal({
  isOpen,
  onClose,
  entry,
  onEditDraft,
  onPostSuccess,
  onDeleteSuccess,
  onRequestReversal,
}: JournalDetailModalProps) {
  const [posting, setPosting] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen || !entry) return null;

  const isReversalEntry = Boolean(entry.reversal_of_id);
  const isReversedEntry = Boolean(entry.is_reversed || entry.reversed_by_id);

  const handlePost = async () => {
    const confirmMsg = `Post ${entry.entry_number} to the General Ledger? Once posted, this transaction is locked and immutable for audit compliance.`;
    if (!window.confirm(confirmMsg)) return;

    try {
      setPosting(true);
      setError(null);
      const res = await api.postJournalEntry(entry.id, {
        posted_by: 'Authorized Accountant',
      });
      if (onPostSuccess) onPostSuccess(res);
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to post journal entry.');
    } finally {
      setPosting(false);
    }
  };

  const handleDelete = async () => {
    const confirmMsg = `Delete draft entry ${entry.entry_number}? This action cannot be undone.`;
    if (!window.confirm(confirmMsg)) return;

    try {
      setDeleting(true);
      setError(null);
      await api.deleteJournalEntry(entry.id);
      if (onDeleteSuccess) onDeleteSuccess(entry.id);
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to delete journal entry.');
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-fade-in overflow-y-auto">
      <div className="bg-white rounded-2xl shadow-xl border border-[#E6EBF2] w-full max-w-4xl max-h-[92vh] flex flex-col overflow-hidden my-auto">
        {/* Header */}
        <div className="p-6 border-b border-[#E6EBF2] flex items-center justify-between bg-slate-50/50">
          <div className="space-y-1">
            <div className="flex items-center gap-2.5">
              <span className="font-mono text-base font-bold text-[#172C4D]">
                {entry.entry_number}
              </span>
              <JournalStatusBadge
                status={entry.status}
                isReversed={isReversedEntry}
                isReversal={isReversalEntry}
              />
            </div>
            <p className="text-xs text-slate-500">
              Double-Entry General Journal Transaction Record
            </p>
          </div>

          <button
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto flex-1 space-y-6">
          {error && (
            <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-start gap-3 shadow-sm">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <div className="flex-1">
                <span className="font-bold block">Error</span>
                <span>{error}</span>
              </div>
              <button
                onClick={() => setError(null)}
                className="text-xs font-semibold text-rose-700 hover:underline"
              >
                Dismiss
              </button>
            </div>
          )}

          {/* Audit & Reversal Banners */}
          {isReversedEntry && (
            <div className="p-4 rounded-xl bg-purple-50 border border-purple-200 text-purple-900 text-xs flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <RotateCcw className="w-5 h-5 text-purple-600 shrink-0" />
                <div>
                  <span className="font-bold block">Transaction Reversed for Audit Compliance</span>
                  <span className="text-purple-700">
                    This entry was officially reversed by offsetting entry{' '}
                    <span className="font-mono font-bold">
                      {entry.reversal_entry_number || 'Reversal Entry'}
                    </span>
                    . Both transactions remain permanently preserved in the ledger.
                  </span>
                </div>
              </div>
            </div>
          )}

          {isReversalEntry && (
            <div className="p-4 rounded-xl bg-indigo-50 border border-indigo-200 text-indigo-900 text-xs flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <RotateCcw className="w-5 h-5 text-indigo-600 shrink-0" />
                <div>
                  <span className="font-bold block">Offsetting Reversal Entry</span>
                  <span className="text-indigo-700">
                    This is an automated reversing transaction linked to original entry{' '}
                    <span className="font-mono font-bold">
                      {entry.reversed_entry_number || 'Original Entry'}
                    </span>
                    .
                  </span>
                </div>
              </div>
            </div>
          )}

          {/* Transaction Metadata Grid */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 p-4 rounded-xl bg-slate-50 border border-[#E6EBF2] text-xs">
            <div>
              <span className="text-[11px] font-semibold text-slate-400 block uppercase tracking-wider">
                Transaction Date
              </span>
              <div className="flex items-center gap-1.5 mt-1 font-mono font-bold text-[#172C4D]">
                <Calendar className="w-3.5 h-3.5 text-slate-500" />
                <span>{entry.date}</span>
              </div>
            </div>

            <div>
              <span className="text-[11px] font-semibold text-slate-400 block uppercase tracking-wider">
                External Reference
              </span>
              <div className="flex items-center gap-1.5 mt-1 font-mono font-semibold text-slate-700">
                <FileText className="w-3.5 h-3.5 text-slate-400" />
                <span>{entry.reference || 'None (N/A)'}</span>
              </div>
            </div>

            <div>
              <span className="text-[11px] font-semibold text-slate-400 block uppercase tracking-wider">
                Posting Status
              </span>
              <div className="mt-1">
                <JournalStatusBadge
                  status={entry.status}
                  isReversed={isReversedEntry}
                  isReversal={isReversalEntry}
                />
              </div>
            </div>

            <div>
              <span className="text-[11px] font-semibold text-slate-400 block uppercase tracking-wider">
                Posting Audit
              </span>
              <div className="mt-1 text-slate-600">
                {entry.posted_at ? (
                  <div className="space-y-0.5">
                    <span className="font-semibold block text-[11px] text-slate-700">
                      {entry.posted_by || 'Accountant'}
                    </span>
                    <span className="text-[10px] text-slate-400 block">
                      {new Date(entry.posted_at).toLocaleString()}
                    </span>
                  </div>
                ) : (
                  <span className="text-slate-400 italic">Unposted Draft</span>
                )}
              </div>
            </div>
          </div>

          {/* Description / Memo */}
          <div className="space-y-1">
            <span className="text-[11px] font-bold text-[#172C4D] uppercase tracking-wider">
              Transaction Narration / Memo
            </span>
            <div className="p-3.5 rounded-lg bg-white border border-[#E6EBF2] text-xs text-slate-800 leading-relaxed">
              {entry.description}
            </div>
          </div>

          {/* Journal Lines Breakdown Table */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-[#172C4D] uppercase tracking-wider">
                Journal Lines ({entry.lines?.length || 0} distribution legs)
              </span>
              <span className="text-[11px] text-slate-400 font-mono">
                GAAP Immutability Enforced
              </span>
            </div>

            <div className="border border-[#E6EBF2] rounded-xl overflow-hidden shadow-sm">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#E6EBF2] text-[11px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-50/70">
                    <th className="py-2.5 px-3 w-8 text-center">#</th>
                    <th className="py-2.5 px-3 w-72">Account Code & Name</th>
                    <th className="py-2.5 px-3">Line Memo</th>
                    <th className="py-2.5 px-3 w-36 text-right">Debit ($)</th>
                    <th className="py-2.5 px-3 w-36 text-right">Credit ($)</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E6EBF2]">
                  {entry.lines && entry.lines.length > 0 ? (
                    entry.lines.map((line, idx) => (
                      <tr key={line.id || idx} className="hover:bg-slate-50/40 transition-colors">
                        <td className="py-2.5 px-3 text-center font-mono text-[11px] text-slate-400">
                          {line.line_number || idx + 1}
                        </td>
                        <td className="py-2.5 px-3">
                          <div className="flex items-center gap-2">
                            <span className="font-mono font-bold text-[#172C4D]">
                              {line.account_code || '—'}
                            </span>
                            <span className="text-slate-800 font-medium">
                              {line.account_name || 'Account'}
                            </span>
                            {line.account_type && (
                              <AccountTypeBadge type={line.account_type as any} />
                            )}
                          </div>
                        </td>
                        <td className="py-2.5 px-3 text-slate-600">
                          {line.description || (
                            <span className="text-slate-300 italic">—</span>
                          )}
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono font-semibold text-slate-800">
                          {Number(line.debit) > 0 ? (
                            `$${Number(line.debit).toLocaleString(undefined, {
                              minimumFractionDigits: 2,
                              maximumFractionDigits: 2,
                            })}`
                          ) : (
                            <span className="text-slate-300">—</span>
                          )}
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono font-semibold text-slate-800">
                          {Number(line.credit) > 0 ? (
                            `$${Number(line.credit).toLocaleString(undefined, {
                              minimumFractionDigits: 2,
                              maximumFractionDigits: 2,
                            })}`
                          ) : (
                            <span className="text-slate-300">—</span>
                          )}
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={5} className="py-8 text-center text-slate-400">
                        No lines recorded for this entry.
                      </td>
                    </tr>
                  )}
                </tbody>
                <tfoot>
                  <tr className="border-t-2 border-[#172C4D]/10 bg-slate-50 font-bold text-xs">
                    <td colSpan={3} className="py-3 px-4 text-right text-slate-600">
                      Total Transaction Amounts:
                    </td>
                    <td className="py-3 px-3 text-right font-mono text-[#172C4D]">
                      ${Number(entry.total_debit).toLocaleString(undefined, {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      })}
                    </td>
                    <td className="py-3 px-3 text-right font-mono text-[#172C4D]">
                      ${Number(entry.total_credit).toLocaleString(undefined, {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                      })}
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </div>
        </div>

        {/* Footer Actions */}
        <div className="p-4 px-6 border-t border-[#E6EBF2] bg-slate-50/50 flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-lg border border-[#E6EBF2] text-xs font-semibold text-slate-700 hover:bg-slate-100 transition-colors"
          >
            Close
          </button>

          <div className="flex items-center gap-2">
            {entry.status === 'DRAFT' && (
              <>
                <button
                  type="button"
                  disabled={deleting}
                  onClick={handleDelete}
                  className="px-3.5 py-2 rounded-lg border border-rose-200 text-rose-700 hover:bg-rose-50 text-xs font-semibold flex items-center gap-1.5 transition-colors"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                  <span>{deleting ? 'Deleting...' : 'Delete Draft'}</span>
                </button>

                <button
                  type="button"
                  onClick={() => {
                    onClose();
                    if (onEditDraft) onEditDraft(entry);
                  }}
                  className="px-3.5 py-2 rounded-lg border border-[#E6EBF2] text-slate-700 hover:bg-slate-100 text-xs font-semibold flex items-center gap-1.5 transition-colors"
                >
                  <Edit2 className="w-3.5 h-3.5" />
                  <span>Edit Draft</span>
                </button>

                <button
                  type="button"
                  disabled={posting}
                  onClick={handlePost}
                  className="px-5 py-2 rounded-lg bg-[#172C4D] text-white hover:bg-[#11223C] text-xs font-semibold flex items-center gap-2 shadow-sm transition-all"
                >
                  <Lock className="w-3.5 h-3.5" />
                  <span>{posting ? 'Posting to Ledger...' : 'Post Entry to Ledger'}</span>
                </button>
              </>
            )}

            {entry.status === 'POSTED' && !isReversedEntry && (
              <button
                type="button"
                onClick={() => {
                  onClose();
                  if (onRequestReversal) onRequestReversal(entry);
                }}
                className="px-4 py-2 rounded-lg border border-purple-300 bg-purple-50 text-purple-700 hover:bg-purple-100 text-xs font-semibold flex items-center gap-2 shadow-sm transition-all"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Reverse Transaction</span>
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

