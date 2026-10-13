'use client';

import React from 'react';
import Header from '@/components/Header';
import Link from 'next/link';
import { Landmark, ArrowRight } from 'lucide-react';

export default function BalanceSheetPage() {
  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Balance Sheet"
        subtitle="Statement of Financial Position: Assets = Liabilities + Stockholders' Equity"
      />

      <main className="p-8 space-y-6 max-w-5xl mx-auto w-full">
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-8 shadow-card text-center space-y-4">
          <div className="w-14 h-14 rounded-2xl bg-purple-50 text-purple-700 flex items-center justify-center mx-auto">
            <Landmark className="w-7 h-7" />
          </div>

          <div className="space-y-2 max-w-xl mx-auto">
            <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-purple-50 text-purple-700 border border-purple-200">
              Scheduled for Day 3: Financial Statements
            </span>
            <h2 className="text-xl font-bold text-[#172C4D]">Balance Sheet Statement Engine</h2>
            <p className="text-xs text-slate-500 leading-relaxed">
              Enforcing the core accounting equation: <span className="font-mono font-bold text-[#172C4D]">Assets = Liabilities + Equity</span>.
              The Chart of Accounts hierarchy created today provides the exact taxonomy for current vs non-current assets and liabilities.
            </p>
          </div>

          <div className="pt-4">
            <Link
              href="/accounts"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] shadow-sm transition-all"
            >
              <span>Inspect Balance Sheet Accounts</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}

