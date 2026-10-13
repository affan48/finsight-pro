'use client';

import React from 'react';
import Header from '@/components/Header';
import Link from 'next/link';
import { Scale, ArrowRight } from 'lucide-react';

export default function TrialBalancePage() {
  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Trial Balance"
        subtitle="Verification of Equal Debits and Credits Across All Ledger Accounts"
      />

      <main className="p-8 space-y-6 max-w-5xl mx-auto w-full">
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-8 shadow-card text-center space-y-4">
          <div className="w-14 h-14 rounded-2xl bg-indigo-50 text-indigo-700 flex items-center justify-center mx-auto">
            <Scale className="w-7 h-7" />
          </div>

          <div className="space-y-2 max-w-xl mx-auto">
            <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200">
              Scheduled for Day 3: Financial Reporting
            </span>
            <h2 className="text-xl font-bold text-[#172C4D]">Trial Balance Verification</h2>
            <p className="text-xs text-slate-500 leading-relaxed">
              The Trial Balance aggregates all postable account balances into unadjusted debit and credit columns.
              It will automatically compute once journal entries are posted in Day 2.
            </p>
          </div>

          <div className="pt-4">
            <Link
              href="/accounts"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] shadow-sm transition-all"
            >
              <span>View Configured Accounts</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}

