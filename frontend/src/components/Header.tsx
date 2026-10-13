'use client';

import React from 'react';
import { Calendar, Database, Sparkles } from 'lucide-react';

interface HeaderProps {
  title: string;
  subtitle?: string;
  actionButton?: React.ReactNode;
}

export default function Header({ title, subtitle, actionButton }: HeaderProps) {
  return (
    <header className="h-16 bg-white border-b border-[#E6EBF2] px-8 flex items-center justify-between sticky top-0 z-20 shadow-[0_1px_2px_rgba(23,44,77,0.02)]">
      <div>
        <h2 className="text-xl font-bold text-[#172C4D] tracking-tight">{title}</h2>
        {subtitle && <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>}
      </div>

      <div className="flex items-center gap-4">
        {/* System Badges */}
        <div className="hidden md:flex items-center gap-2 text-xs">
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-slate-100 border border-[#E6EBF2] text-slate-600 font-medium">
            <Calendar className="w-3.5 h-3.5 text-slate-500" />
            <span>FY 2026 (Jan - Dec)</span>
          </div>

          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-700 font-medium">
            <Database className="w-3.5 h-3.5 text-emerald-600" />
            <span>PostgreSQL Connected</span>
          </div>
        </div>

        {actionButton}
      </div>
    </header>
  );
}

