'use client';

import React, { useState, useEffect, useMemo } from 'react';
import { Account, JournalEntry, JournalLineInput } from '@/types/finance';
import { api } from '@/lib/api';
import {
  X,
  Plus,
  Trash2,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  ArrowRight,
  Sparkles,
  Lock,
} from 'lucide-react';

interface JournalEntryModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (entry: JournalEntry) => void;
  editingEntry?: JournalEntry | null;
  accounts: Account[];
}

interface FormLine {
  account_id: string;
  description: string;
  debit: string;
  credit: string;
}

export default function JournalEntryModal({
  isOpen,
  onClose,
  onSuccess,
  editingEntry,
  accounts,
}: JournalEntryModalProps) {
  const [date, setDate] = useState<string>(new Date().toISOString().split('T')[0]);
  const [reference, setReference] = useState<string>('');
  const [description, setDescription] = useState<string>('');
  const [lines, setLines] = useState<FormLine[]>([
    { account_id: '', description: '', debit: '', credit: '' },
    { account_id: '', description: '', debit: '', credit: '' },
  ]);

  const [savingDraft, setSavingDraft] = useState(false);
  const [postingEntry, setPostingEntry] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Filter to postable & active accounts
  const postableAccounts = useMemo(() => {
    return accounts.filter((a) => a.is_postable && a.is_active);
  }, [accounts]);

  useEffect(() => {
    if (editingEntry) {
      setDate(editingEntry.date);
      setReference(editingEntry.reference || '');
      setDescription(editingEntry.description);
      if (editingEntry.lines && editingEntry.lines.length >= 2) {
        setLines(
          editingEntry.lines.map((l) => ({
            account_id: l.account_id,
            description: l.description || '',
            debit: Number(l.debit) > 0 ? String(l.debit) : '',
            credit: Number(l.credit) > 0 ? String(l.credit) : '',
          }))
        );
      }
    } else {
      // Default reset
      setDate(new Date().toISOString().split('T')[0]);
      setReference('');
      setDescription('');
      setLines([
        { account_id: '', description: '', debit: '', credit: '' },
        { account_id: '', description: '', debit: '', credit: '' },
      ]);
    }
    setError(null);
  }, [editingEntry, isOpen]);

  // Real-time calculation of debits & credits
  const totals = useMemo(() => {
    let totDeb = 0;
    let totCred = 0;
    lines.forEach((l) => {
      const d = parseFloat(l.debit) || 0;
      const c = parseFloat(l.credit) || 0;
      totDeb += d;
      totCred += c;
    });

    const diff = Math.round((totDeb - totCred) * 10000) / 10000;
    const isBalanced = Math.abs(diff) < 0.0001 && totDeb > 0;
    return {
      totalDebit: totDeb,
      totalCredit: totCred,
      difference: diff,
      isBalanced,
    };
  }, [lines]);

  if (!isOpen) return null;

  const handleLineChange = (
    index: number,
    field: keyof FormLine,
    value: string
  ) => {
    setLines((prev) => {
      const updated = [...prev];
      const cur = { ...updated[index], [field]: value };

      // Mutual exclusivity: if debit typed, clear credit; if credit typed, clear debit
      if (field === 'debit' && value !== '' && parseFloat(value) > 0) {
        cur.credit = '';
      } else if (field === 'credit' && value !== '' && parseFloat(value) > 0) {
        cur.debit = '';
      }

      updated[index] = cur;
      return updated;
    });
  };

  const handleAddLine = () => {
    setLines((prev) => [
      ...prev,
      { account_id: '', description: '', debit: '', credit: '' },
    ]);
  };

  const handleRemoveLine = (index: number) => {
    if (lines.length <= 2) return;
    setLines((prev) => prev.filter((_, i) => i !== index));
  };

  const validateLinesForDraft = (): JournalLineInput[] | null => {
    if (!description.trim()) {
      setError('Transaction narration / memo is required.');
      return null;
    }
    if (lines.length < 2) {
      setError('At least two journal lines are required.');
      return null;
    }

    const payloadLines: JournalLineInput[] = [];
    for (let i = 0; i < lines.length; i++) {
      const l = lines[i];
      if (!l.account_id) {
        setError(`Please select an account for line #${i + 1}.`);
        return null;
      }
      const deb = parseFloat(l.debit) || 0;
      const cred = parseFloat(l.credit) || 0;
      if (deb === 0 && cred === 0) {
        setError(`Line #${i + 1} must have a non-zero debit or credit amount.`);
        return null;
      }
      if (deb < 0 || cred < 0) {
        setError(`Line #${i + 1} cannot have negative amounts.`);
        return null;
      }
      payloadLines.push({
        account_id: l.account_id,
        description: l.description.trim() || undefined,
        debit: deb.toFixed(4),
        credit: cred.toFixed(4),
        line_number: i + 1,
      });
    }

    return payloadLines;
  };

  const handleSaveDraft = async () => {
    setError(null);
    const validLines = validateLinesForDraft();
    if (!validLines) return;

    try {
      setSavingDraft(true);
      if (editingEntry) {
        const updated = await api.updateJournalEntry(editingEntry.id, {
          date,
          description: description.trim(),
          reference: reference.trim() || undefined,
          lines: validLines,
        });
        onSuccess(updated);
      } else {
        const created = await api.createJournalEntry({
          date,
          description: description.trim(),
          reference: reference.trim() || undefined,
          lines: validLines,
          auto_post: false,
        });
        onSuccess(created);
      }
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to save draft journal entry.');
    } finally {
      setSavingDraft(false);
    }
  };

  const handleSaveAndPost = async () => {
    setError(null);
    const validLines = validateLinesForDraft();
    if (!validLines) return;

    if (!totals.isBalanced) {
      setError(
        `Journal entry is out of balance. Total Debits ($${totals.totalDebit.toFixed(
          2
        )}) must equal Total Credits ($${totals.totalCredit.toFixed(2)}).`
      );
      return;
    }

    const confirmMsg =
      'Posting this journal entry will permanently commit it to the General Ledger. Posted transactions cannot be edited or deleted (only offset via reversal). Proceed with posting?';
    if (!window.confirm(confirmMsg)) return;

    try {
      setPostingEntry(true);
      if (editingEntry) {
        // Update first
        await api.updateJournalEntry(editingEntry.id, {
          date,
          description: description.trim(),
          reference: reference.trim() || undefined,
          lines: validLines,
        });
        // Then post
        const posted = await api.postJournalEntry(editingEntry.id, {
          posted_by: 'Authorized Accountant',
        });
        onSuccess(posted);
      } else {
        // Create and auto-post directly
        const posted = await api.createJournalEntry({
          date,
          description: description.trim(),
          reference: reference.trim() || undefined,
          lines: validLines,
          auto_post: true,
        });
        onSuccess(posted);
      }
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to post journal entry to ledger.');
    } finally {
      setPostingEntry(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-fade-in overflow-y-auto">
      <div className="bg-white rounded-2xl shadow-xl border border-[#E6EBF2] w-full max-w-4xl max-h-[92vh] flex flex-col overflow-hidden my-auto">
        {/* Modal Header */}
        <div className="p-6 border-b border-[#E6EBF2] flex items-center justify-between bg-slate-50/50">
          <div>
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-blue-100 text-[#172C4D] font-mono">
                Double-Entry Core
              </span>
              <span className="text-xs text-slate-400">•</span>
              <span className="text-xs text-slate-500 font-medium">
                {editingEntry ? `Editing Draft: ${editingEntry.entry_number}` : 'New Transaction'}
              </span>
            </div>
            <h2 className="text-lg font-bold text-[#172C4D] mt-1">
              {editingEntry ? 'Edit Journal Entry' : 'Create Journal Entry'}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 overflow-y-auto flex-1 space-y-6">
          {error && (
            <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-start gap-3 shadow-sm">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <div className="flex-1">
                <span className="font-bold block">Validation Error</span>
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

          {/* Header Metadata Inputs */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-bold text-[#172C4D] mb-1.5">
                Effective Date <span className="text-rose-500">*</span>
              </label>
              <input
                type="date"
                value={date}
                onChange={(e) => setDate(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-[#172C4D] mb-1.5">
                Reference / Document #
              </label>
              <input
                type="text"
                placeholder="e.g. INV-2026-0042, PO-109"
                value={reference}
                onChange={(e) => setReference(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-[#172C4D] mb-1.5">
                Transaction Narration / Memo <span className="text-rose-500">*</span>
              </label>
              <input
                type="text"
                placeholder="e.g. Monthly cloud hosting billing"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
              />
            </div>
          </div>

          {/* Multi-Line Double-Entry Table */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
                  Transaction Lines (Debit & Credit Distribution)
                </h3>
                <p className="text-[11px] text-slate-400">
                  Must contain at least 2 lines. Total Debits must equal Total Credits to post.
                </p>
              </div>
              <button
                type="button"
                onClick={handleAddLine}
                className="px-3 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 flex items-center gap-1.5 shadow-sm transition-all"
              >
                <Plus className="w-3.5 h-3.5 text-blue-600" />
                <span>Add Line</span>
              </button>
            </div>

            <div className="border border-[#E6EBF2] rounded-xl overflow-hidden shadow-sm">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#E6EBF2] text-[11px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-50/70">
                    <th className="py-2.5 px-3 w-8 text-center">#</th>
                    <th className="py-2.5 px-3 w-72">Account (Postable Only)</th>
                    <th className="py-2.5 px-3">Line Memo / Narration</th>
                    <th className="py-2.5 px-3 w-36 text-right">Debit ($)</th>
                    <th className="py-2.5 px-3 w-36 text-right">Credit ($)</th>
                    <th className="py-2.5 px-3 w-10 text-center"></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E6EBF2]">
                  {lines.map((line, index) => (
                    <tr key={index} className="hover:bg-slate-50/40 transition-colors">
                      <td className="py-2.5 px-3 text-center font-mono text-[11px] text-slate-400 font-semibold">
                        {index + 1}
                      </td>
                      <td className="py-2.5 px-3">
                        <select
                          value={line.account_id}
                          onChange={(e) =>
                            handleLineChange(index, 'account_id', e.target.value)
                          }
                          className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-800 focus:outline-none focus:border-[#172C4D]"
                        >
                          <option value="">Select postable account...</option>
                          {postableAccounts.map((acct) => (
                            <option key={acct.id} value={acct.id}>
                              {acct.code} - {acct.name} ({acct.type})
                            </option>
                          ))}
                        </select>
                      </td>
                      <td className="py-2.5 px-3">
                        <input
                          type="text"
                          placeholder="Optional line-specific note"
                          value={line.description}
                          onChange={(e) =>
                            handleLineChange(index, 'description', e.target.value)
                          }
                          className="w-full px-2.5 py-1.5 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
                        />
                      </td>
                      <td className="py-2.5 px-3 text-right">
                        <input
                          type="number"
                          step="0.01"
                          min="0"
                          placeholder="0.00"
                          value={line.debit}
                          onChange={(e) =>
                            handleLineChange(index, 'debit', e.target.value)
                          }
                          className="w-full px-2.5 py-1.5 text-xs text-right font-mono rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
                        />
                      </td>
                      <td className="py-2.5 px-3 text-right">
                        <input
                          type="number"
                          step="0.01"
                          min="0"
                          placeholder="0.00"
                          value={line.credit}
                          onChange={(e) =>
                            handleLineChange(index, 'credit', e.target.value)
                          }
                          className="w-full px-2.5 py-1.5 text-xs text-right font-mono rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
                        />
                      </td>
                      <td className="py-2.5 px-3 text-center">
                        <button
                          type="button"
                          disabled={lines.length <= 2}
                          onClick={() => handleRemoveLine(index)}
                          className={`p-1.5 rounded transition-colors ${
                            lines.length <= 2
                              ? 'text-slate-200 cursor-not-allowed'
                              : 'text-slate-400 hover:text-rose-600 hover:bg-rose-50'
                          }`}
                          title={
                            lines.length <= 2
                              ? 'Double-entry requires at least 2 lines'
                              : 'Remove line'
                          }
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr className="border-t-2 border-[#172C4D]/10 bg-slate-50/80 font-bold text-xs">
                    <td colSpan={3} className="py-3 px-4 text-right text-slate-600">
                      Totals:
                    </td>
                    <td className="py-3 px-3 text-right font-mono text-[#172C4D]">
                      ${totals.totalDebit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </td>
                    <td className="py-3 px-3 text-right font-mono text-[#172C4D]">
                      ${totals.totalCredit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </td>
                    <td></td>
                  </tr>
                </tfoot>
              </table>
            </div>

            {/* Balancing Status Bar */}
            <div className="flex flex-col sm:flex-row items-center justify-between gap-3 p-3.5 rounded-xl bg-slate-50 border border-[#E6EBF2]">
              <div className="flex items-center gap-2">
                {totals.isBalanced ? (
                  <div className="flex items-center gap-2 text-emerald-700 bg-emerald-50 px-3 py-1 rounded-lg border border-emerald-200 text-xs font-semibold">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                    <span>Double-Entry Balanced: Total Debits match Total Credits</span>
                  </div>
                ) : totals.totalDebit === 0 && totals.totalCredit === 0 ? (
                  <div className="flex items-center gap-2 text-amber-700 bg-amber-50 px-3 py-1 rounded-lg border border-amber-200 text-xs font-semibold">
                    <AlertCircle className="w-4 h-4 text-amber-600" />
                    <span>Enter monetary amounts to balance this transaction</span>
                  </div>
                ) : (
                  <div className="flex items-center gap-2 text-rose-700 bg-rose-50 px-3 py-1 rounded-lg border border-rose-200 text-xs font-semibold">
                    <AlertCircle className="w-4 h-4 text-rose-600" />
                    <span>
                      Out of Balance by ${Math.abs(totals.difference).toFixed(2)} (Debits:{' '}
                      ${totals.totalDebit.toFixed(2)}, Credits: ${totals.totalCredit.toFixed(2)})
                    </span>
                  </div>
                )}
              </div>

              <div className="text-[11px] text-slate-500 font-mono">
                {lines.length} lines configured
              </div>
            </div>
          </div>
        </div>

        {/* Modal Footer Actions */}
        <div className="p-4 px-6 border-t border-[#E6EBF2] bg-slate-50/50 flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-lg border border-[#E6EBF2] text-xs font-semibold text-slate-700 hover:bg-slate-100 transition-colors"
          >
            Cancel
          </button>

          <div className="flex items-center gap-2.5">
            <button
              type="button"
              disabled={savingDraft || postingEntry}
              onClick={handleSaveDraft}
              className="px-4 py-2 rounded-lg border border-slate-300 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-sm transition-all"
            >
              {savingDraft ? 'Saving Draft...' : 'Save as Draft'}
            </button>

            <button
              type="button"
              disabled={!totals.isBalanced || savingDraft || postingEntry}
              onClick={handleSaveAndPost}
              className={`px-5 py-2 rounded-lg text-xs font-semibold text-white flex items-center gap-2 shadow-sm transition-all ${
                totals.isBalanced && !savingDraft && !postingEntry
                  ? 'bg-[#172C4D] hover:bg-[#11223C]'
                  : 'bg-slate-400 cursor-not-allowed'
              }`}
            >
              <Lock className="w-3.5 h-3.5" />
              <span>{postingEntry ? 'Posting to Ledger...' : 'Save & Post to Ledger'}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

