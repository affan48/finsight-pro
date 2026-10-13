'use client';

import React, { useState, useEffect } from 'react';
import { JournalEntry } from '@/types/finance';
import { api } from '@/lib/api';
import {
  X,
  RotateCcw,
  AlertCircle,
  ShieldAlert,
  ArrowRight,
  Lock,
} from 'lucide-react';

interface JournalReversalModalProps {
  isOpen: boolean;
  onClose: () => void;
  entry: JournalEntry | null;
  onSuccess: (reversalEntry: JournalEntry) => void;
}

export default function JournalReversalModal({
  isOpen,
  onClose,
  entry,
  onSuccess,
}: JournalReversalModalProps) {
  const [reversalDate, setReversalDate] = useState<string>(
    new Date().toISOString().split('T')[0]
  );
  const [description, setDescription] = useState<string>('');
  const [postedBy, setPostedBy] = useState<string>('Authorized Accountant');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (entry) {
      setReversalDate(new Date().toISOString().split('T')[0]);
      setDescription(`Reversal of ${entry.entry_number}: ${entry.description}`);
      setPostedBy('Authorized Accountant');
      setError(null);
    }
  }, [entry, isOpen]);

  if (!isOpen || !entry) return null;

  const handleConfirmReversal = async () => {
    if (!description.trim()) {
      setError('Please provide a reason or memo for this reversal.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const res = await api.reverseJournalEntry(entry.id, {
        date: reversalDate,
        description: description.trim(),
        posted_by: postedBy.trim() || 'Authorized Accountant',
      });
      onSuccess(res);
      onClose();
    } catch (err: any) {
      setError(err.message || 'Failed to process transaction reversal.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-fade-in overflow-y-auto">
      <div className="bg-white rounded-2xl shadow-xl border border-[#E6EBF2] w-full max-w-lg overflow-hidden my-auto">
        {/* Header */}
        <div className="p-6 border-b border-[#E6EBF2] flex items-center justify-between bg-purple-50/50">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-purple-100 text-purple-700">
              <RotateCcw className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-[#172C4D]">
                Reverse Journal Entry
              </h2>
              <span className="text-xs text-purple-700 font-mono font-medium">
                {entry.entry_number}
              </span>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-5">
          {error && (
            <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-start gap-2.5 shadow-sm">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <div className="flex-1">{error}</div>
            </div>
          )}

          {/* Accounting Principle Explainer */}
          <div className="p-4 rounded-xl bg-slate-50 border border-[#E6EBF2] text-xs space-y-2">
            <div className="flex items-center gap-2 text-[#172C4D] font-bold">
              <ShieldAlert className="w-4 h-4 text-purple-600" />
              <span>Immutable Audit Trail Architecture</span>
            </div>
            <p className="text-slate-600 leading-relaxed text-[11px]">
              Under GAAP/IFRS rules, posted transactions are strictly immutable. Reversing this entry will create and immediately post a new mirror entry with inverted debits and credits, nullifying the financial balance while preserving the complete audit history.
            </p>
          </div>

          {/* Form Inputs */}
          <div className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-[#172C4D] mb-1.5">
                Reversal Effective Date <span className="text-rose-500">*</span>
              </label>
              <input
                type="date"
                value={reversalDate}
                onChange={(e) => setReversalDate(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-[#172C4D] mb-1.5">
                Reversal Memo / Narration <span className="text-rose-500">*</span>
              </label>
              <input
                type="text"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-[#172C4D] mb-1.5">
                Authorizer / Identifier
              </label>
              <input
                type="text"
                value={postedBy}
                onChange={(e) => setPostedBy(e.target.value)}
                className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D]"
              />
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="p-4 px-6 border-t border-[#E6EBF2] bg-slate-50/50 flex items-center justify-between">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 rounded-lg border border-[#E6EBF2] text-xs font-semibold text-slate-700 hover:bg-slate-100 transition-colors"
          >
            Cancel
          </button>

          <button
            type="button"
            disabled={loading}
            onClick={handleConfirmReversal}
            className="px-5 py-2 rounded-lg bg-purple-700 hover:bg-purple-800 text-white text-xs font-semibold flex items-center gap-2 shadow-sm transition-all"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>{loading ? 'Processing Reversal...' : 'Confirm & Post Reversal'}</span>
          </button>
        </div>
      </div>
    </div>
  );
}

