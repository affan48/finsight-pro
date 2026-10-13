'use client';

import React, { useState, useEffect } from 'react';
import { X, AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';
import { Account, AccountCreateInput, AccountType } from '@/types/finance';

interface AccountModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (data: AccountCreateInput) => Promise<void>;
  initialAccount?: Account | null;
  availableParents: Account[];
}

const ACCOUNT_TYPES: { value: AccountType; label: string; desc: string }[] = [
  { value: 'ASSET', label: 'Asset (1000s)', desc: 'Economic resources owned (Cash, AR, Equipment)' },
  { value: 'LIABILITY', label: 'Liability (2000s)', desc: 'Obligations owed to third parties (AP, Loans)' },
  { value: 'EQUITY', label: 'Equity (3000s)', desc: 'Net worth & shareholder capital (Common Stock, Retained Earnings)' },
  { value: 'REVENUE', label: 'Revenue (4000s)', desc: 'Earnings from core operations (SaaS Subscriptions, Services)' },
  { value: 'EXPENSE', label: 'Expense (5000-6000s)', desc: 'Costs incurred in generating revenue (COGS, OPEX, Payroll)' },
];

export default function AccountModal({
  isOpen,
  onClose,
  onSave,
  initialAccount,
  availableParents,
}: AccountModalProps) {
  const isEditing = Boolean(initialAccount);

  const [code, setCode] = useState('');
  const [name, setName] = useState('');
  const [type, setType] = useState<AccountType>('ASSET');
  const [parentId, setParentId] = useState<string>('');
  const [isActive, setIsActive] = useState<boolean>(true);
  const [isPostable, setIsPostable] = useState<boolean>(true);
  const [description, setDescription] = useState('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    if (initialAccount) {
      setCode(initialAccount.code);
      setName(initialAccount.name);
      setType(initialAccount.type);
      setParentId(initialAccount.parent_id || '');
      setIsActive(initialAccount.is_active);
      setIsPostable(initialAccount.is_postable);
      setDescription(initialAccount.description || '');
    } else {
      setCode('');
      setName('');
      setType('ASSET');
      setParentId('');
      setIsActive(true);
      setIsPostable(true);
      setDescription('');
    }
    setError(null);
    setFieldErrors({});
  }, [initialAccount, isOpen]);

  if (!isOpen) return null;

  // Filter valid candidate parent accounts:
  // Must match the selected account type and cannot be self
  const eligibleParents = availableParents.filter(
    (p) => p.type === type && (!initialAccount || p.id !== initialAccount.id)
  );

  const validateForm = (): boolean => {
    const errs: Record<string, string> = {};
    if (!code.trim()) {
      errs.code = 'Account code is required (e.g. 1010).';
    } else if (code.trim().length > 50) {
      errs.code = 'Account code cannot exceed 50 characters.';
    }

    if (!name.trim()) {
      errs.name = 'Account name is required.';
    } else if (name.trim().length > 255) {
      errs.name = 'Account name cannot exceed 255 characters.';
    }

    setFieldErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateForm()) return;

    setLoading(true);
    setError(null);

    try {
      await onSave({
        code: code.trim(),
        name: name.trim(),
        type,
        parent_id: parentId ? parentId : null,
        is_active: isActive,
        is_postable: isPostable,
        description: description.trim() ? description.trim() : null,
      });
      onClose();
    } catch (err: any) {
      setError(err.message || 'An error occurred while saving the account.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm animate-fade-in">
      <div className="bg-white rounded-xl shadow-modal border border-[#E6EBF2] w-full max-w-xl overflow-hidden flex flex-col max-h-[90vh]">
        {/* Modal Header */}
        <div className="px-6 py-4 border-b border-[#E6EBF2] flex items-center justify-between bg-slate-50">
          <div>
            <h3 className="text-base font-bold text-[#172C4D]">
              {isEditing ? `Edit Account: ${initialAccount?.code} - ${initialAccount?.name}` : 'Create New Account'}
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              {isEditing
                ? 'Update ledger parameters and hierarchical grouping.'
                : 'Define a new financial account in the Chart of Accounts.'}
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded-md text-slate-400 hover:text-slate-600 hover:bg-slate-200 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Form */}
        <form onSubmit={handleSubmit} className="p-6 overflow-y-auto space-y-5 flex-1">
          {error && (
            <div className="p-3.5 rounded-lg bg-rose-50 border border-rose-200 flex items-start gap-3 text-rose-800 text-xs">
              <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
              <div className="flex-1">
                <span className="font-semibold block">Validation Error</span>
                <span>{error}</span>
              </div>
            </div>
          )}

          {/* Code & Name Row */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-1">
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Account Code <span className="text-rose-500">*</span>
              </label>
              <input
                type="text"
                placeholder="e.g. 1010"
                value={code}
                onChange={(e) => {
                  setCode(e.target.value);
                  if (fieldErrors.code) setFieldErrors({ ...fieldErrors, code: '' });
                }}
                className={`w-full px-3 py-2 text-sm rounded-lg border font-mono ${
                  fieldErrors.code ? 'border-rose-400 bg-rose-50/30' : 'border-[#E6EBF2] focus:border-[#172C4D]'
                } focus:outline-none transition-colors`}
              />
              {fieldErrors.code && (
                <p className="text-[11px] text-rose-600 mt-1">{fieldErrors.code}</p>
              )}
            </div>

            <div className="md:col-span-2">
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Account Name <span className="text-rose-500">*</span>
              </label>
              <input
                type="text"
                placeholder="e.g. Operating Checking Account"
                value={name}
                onChange={(e) => {
                  setName(e.target.value);
                  if (fieldErrors.name) setFieldErrors({ ...fieldErrors, name: '' });
                }}
                className={`w-full px-3 py-2 text-sm rounded-lg border ${
                  fieldErrors.name ? 'border-rose-400 bg-rose-50/30' : 'border-[#E6EBF2] focus:border-[#172C4D]'
                } focus:outline-none transition-colors`}
              />
              {fieldErrors.name && (
                <p className="text-[11px] text-rose-600 mt-1">{fieldErrors.name}</p>
              )}
            </div>
          </div>

          {/* Type Selection */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Account Category <span className="text-rose-500">*</span>
            </label>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-2">
              {ACCOUNT_TYPES.map((t) => (
                <button
                  type="button"
                  key={t.value}
                  onClick={() => {
                    setType(t.value);
                    // Reset parent if type changed and parent type doesn't match
                    setParentId('');
                  }}
                  className={`px-2.5 py-2 rounded-lg text-xs font-medium border text-center transition-all ${
                    type === t.value
                      ? 'bg-[#172C4D] text-white border-[#172C4D] shadow-sm font-semibold'
                      : 'bg-white text-slate-700 border-[#E6EBF2] hover:bg-slate-50'
                  }`}
                >
                  {t.value}
                </button>
              ))}
            </div>
            <p className="text-[11px] text-slate-500 mt-1.5">
              {ACCOUNT_TYPES.find((t) => t.value === type)?.desc}
            </p>
          </div>

          {/* Parent Account Selector */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Parent / Header Account <span className="text-slate-400 font-normal">(Optional Hierarchy)</span>
            </label>
            <select
              value={parentId}
              onChange={(e) => setParentId(e.target.value)}
              className="w-full px-3 py-2 text-sm rounded-lg border border-[#E6EBF2] bg-white text-slate-800 focus:outline-none focus:border-[#172C4D]"
            >
              <option value="">None (Top-Level Account)</option>
              {eligibleParents.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.code} - {p.name} {p.is_postable ? '' : '[Header Group]'}
                </option>
              ))}
            </select>
            <p className="text-[11px] text-slate-500 mt-1">
              Parent accounts must match the same account type ({type}).
            </p>
          </div>

          {/* Toggles: Active & Postable */}
          <div className="p-3.5 bg-slate-50 border border-[#E6EBF2] rounded-lg grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex items-start gap-2.5">
              <input
                id="is_postable"
                type="checkbox"
                checked={isPostable}
                onChange={(e) => setIsPostable(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
              />
              <label htmlFor="is_postable" className="text-xs cursor-pointer">
                <span className="font-semibold text-slate-800 block">Directly Postable</span>
                <span className="text-slate-500 text-[11px]">
                  Uncheck for summary / header group accounts that cannot receive journal lines.
                </span>
              </label>
            </div>

            <div className="flex items-start gap-2.5">
              <input
                id="is_active"
                type="checkbox"
                checked={isActive}
                onChange={(e) => setIsActive(e.target.checked)}
                className="mt-0.5 h-4 w-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
              />
              <label htmlFor="is_active" className="text-xs cursor-pointer">
                <span className="font-semibold text-slate-800 block">Active Status</span>
                <span className="text-slate-500 text-[11px]">
                  Inactive accounts cannot receive new journal transactions.
                </span>
              </label>
            </div>
          </div>

          {/* Description */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              Description & Accounting Notes <span className="text-slate-400 font-normal">(Optional)</span>
            </label>
            <textarea
              rows={2}
              placeholder="e.g. Primary checking account used for payroll and operational vendor settlements..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full px-3 py-2 text-sm rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] text-slate-800"
            />
          </div>

          {/* Modal Footer */}
          <div className="pt-4 border-t border-[#E6EBF2] flex items-center justify-end gap-3">
            <button
              type="button"
              onClick={onClose}
              disabled={loading}
              className="px-4 py-2 rounded-lg text-xs font-semibold text-slate-600 hover:bg-slate-100 transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-5 py-2 rounded-lg text-xs font-semibold text-white bg-[#172C4D] hover:bg-[#11223C] shadow-sm flex items-center gap-2 transition-all disabled:opacity-50"
            >
              {loading && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
              <span>{isEditing ? 'Save Changes' : 'Create Account'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

