import React from 'react';
import { AccountType } from '@/types/finance';

interface BadgeProps {
  type?: AccountType;
  isActive?: boolean;
  isPostable?: boolean;
  customText?: string;
  variant?: 'type' | 'status' | 'postable' | 'default';
}

export function AccountTypeBadge({ type }: { type: AccountType }) {
  const styles: Record<AccountType, { bg: string; text: string; border: string }> = {
    ASSET: { bg: 'bg-sky-50', text: 'text-sky-700', border: 'border-sky-200' },
    LIABILITY: { bg: 'bg-rose-50', text: 'text-rose-700', border: 'border-rose-200' },
    EQUITY: { bg: 'bg-purple-50', text: 'text-purple-700', border: 'border-purple-200' },
    REVENUE: { bg: 'bg-emerald-50', text: 'text-emerald-700', border: 'border-emerald-200' },
    EXPENSE: { bg: 'bg-amber-50', text: 'text-amber-700', border: 'border-amber-200' },
  };

  const style = styles[type] || { bg: 'bg-slate-50', text: 'text-slate-700', border: 'border-slate-200' };

  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded text-[11px] font-semibold border tracking-wide uppercase font-mono ${style.bg} ${style.text} ${style.border}`}
    >
      {type}
    </span>
  );
}

export function StatusBadge({ isActive }: { isActive: boolean }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-medium border ${
        isActive
          ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
          : 'bg-slate-100 text-slate-500 border-slate-200'
      }`}
    >
      <span
        className={`w-1.5 h-1.5 rounded-full ${
          isActive ? 'bg-emerald-500' : 'bg-slate-400'
        }`}
      />
      {isActive ? 'Active' : 'Inactive'}
    </span>
  );
}

export function PostableBadge({ isPostable }: { isPostable: boolean }) {
  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded text-[11px] font-medium border ${
        isPostable
          ? 'bg-blue-50 text-blue-700 border-blue-200'
          : 'bg-slate-100 text-slate-600 border-slate-200 font-semibold'
      }`}
    >
      {isPostable ? 'Postable' : 'Header / Summary'}
    </span>
  );
}

export function JournalStatusBadge({
  status,
  isReversed,
  isReversal,
}: {
  status: 'DRAFT' | 'POSTED' | 'VOID';
  isReversed?: boolean;
  isReversal?: boolean;
}) {
  if (isReversed) {
    return (
      <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold border bg-purple-50 text-purple-700 border-purple-200">
        <span className="w-1.5 h-1.5 rounded-full bg-purple-500" />
        REVERSED
      </span>
    );
  }

  if (isReversal) {
    return (
      <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold border bg-indigo-50 text-indigo-700 border-indigo-200">
        <span className="w-1.5 h-1.5 rounded-full bg-indigo-500" />
        REVERSAL
      </span>
    );
  }

  switch (status) {
    case 'POSTED':
      return (
        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold border bg-emerald-50 text-emerald-700 border-emerald-200">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
          POSTED
        </span>
      );
    case 'DRAFT':
      return (
        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold border bg-amber-50 text-amber-700 border-amber-200">
          <span className="w-1.5 h-1.5 rounded-full bg-amber-500" />
          DRAFT
        </span>
      );
    case 'VOID':
      return (
        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold border bg-slate-100 text-slate-600 border-slate-300">
          <span className="w-1.5 h-1.5 rounded-full bg-slate-400" />
          VOID
        </span>
      );
    default:
      return (
        <span className="inline-flex items-center px-2 py-0.5 rounded text-[11px] font-mono border bg-slate-100 text-slate-700 border-slate-200">
          {status}
        </span>
      );
  }
}


