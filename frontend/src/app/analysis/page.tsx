'use client';

import React from 'react';
import Header from '@/components/Header';
import Link from 'next/link';
import { LineChart, ArrowRight } from 'lucide-react';

export default function AnalysisPage() {
  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Financial Analysis"
        subtitle="Liquidity, Solvency, Profitability Ratios, and SaaS Unit Economics"
      />

      <main className="p-8 space-y-6 max-w-5xl mx-auto w-full">
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-8 shadow-card text-center space-y-4">
          <div className="w-14 h-14 rounded-2xl bg-sky-50 text-sky-700 flex items-center justify-center mx-auto">
            <LineChart className="w-7 h-7" />
          </div>

          <div className="space-y-2 max-w-xl mx-auto">
            <span className="px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider bg-sky-50 text-sky-700 border border-sky-200">
              Scheduled for Day 4: Advanced Financial Analytics
            </span>
            <h2 className="text-xl font-bold text-[#172C4D]">Executive Ratio & Trend Analytics</h2>
            <p className="text-xs text-slate-500 leading-relaxed">
              Provides automated calculation of Current Ratio, Quick Ratio, Debt-to-Equity, Gross Margin %,
              and Rule of 40 derived from periodic accounting closes.
            </p>
          </div>

          <div className="pt-4">
            <Link
              href="/"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] shadow-sm transition-all"
            >
              <span>Back to Dashboard</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      </main>
    </div>
  );
}

