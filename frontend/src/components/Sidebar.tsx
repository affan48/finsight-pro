'use client';

import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  LayoutDashboard,
  Layers,
  BookOpen,
  FileSpreadsheet,
  Scale,
  TrendingUp,
  Landmark,
  LineChart,
  Settings,
  ShieldCheck,
  Building2,
  Sparkles,
  ShieldAlert,
  GitCompare,
  MessageSquare,
} from 'lucide-react';

interface SidebarProps {
  companyName?: string;
}

const navItems = [
  {
    group: 'Core',
    items: [
      { name: 'Dashboard', href: '/', icon: LayoutDashboard },
      { name: 'Chart of Accounts', href: '/accounts', icon: Layers },
    ],
  },
  {
    group: 'AI Intelligence',
    items: [
      { name: 'AI Insights', href: '/ai-insights', icon: Sparkles },
      { name: 'Smart Audit', href: '/smart-audit', icon: ShieldAlert },
      { name: 'Financial Twin', href: '/financial-twin', icon: GitCompare },
      { name: 'Ask FinSight', href: '/ask-finsight', icon: MessageSquare },
    ],
  },
  {
    group: 'General Accounting',
    items: [
      { name: 'General Journal', href: '/journal', icon: BookOpen },
      { name: 'General Ledger', href: '/ledger', icon: FileSpreadsheet },
      { name: 'Trial Balance', href: '/trial-balance', icon: Scale },
    ],
  },
  {
    group: 'Financial Statements',
    items: [
      { name: 'Income Statement', href: '/income-statement', icon: TrendingUp },
      { name: 'Balance Sheet', href: '/balance-sheet', icon: Landmark },
      { name: 'Financial Analysis', href: '/analysis', icon: LineChart },
    ],
  },
  {
    group: 'System',
    items: [
      { name: 'Settings', href: '/settings', icon: Settings },
    ],
  },
];

export default function Sidebar({ companyName = 'Apex Technologies Inc.' }: SidebarProps) {
  const pathname = usePathname();

  return (
    <aside className="w-64 bg-[#172C4D] text-white flex flex-col h-screen fixed left-0 top-0 z-30 select-none shadow-xl">
      {/* Brand & Company Banner */}
      <div className="p-5 border-b border-[#253E66] flex flex-col gap-3">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-md font-bold text-lg tracking-wider text-white">
            FP
          </div>
          <div>
            <h1 className="font-bold text-base tracking-tight text-white flex items-center gap-1.5">
              FinSight <span className="text-xs px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-300 font-semibold uppercase tracking-wider">Pro</span>
            </h1>
            <p className="text-[11px] text-slate-300">Enterprise Accounting</p>
          </div>
        </div>

        {/* Company Active Pill */}
        <div className="mt-1 px-3 py-2 rounded-md bg-[#101F37] border border-[#253E66] flex items-center gap-2">
          <Building2 className="w-4 h-4 text-blue-400 shrink-0" />
          <div className="truncate">
            <p className="text-xs font-medium text-white truncate">{companyName}</p>
            <p className="text-[10px] text-emerald-400 flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 inline-block animate-pulse"></span>
              Single-Entity GAAP
            </p>
          </div>
        </div>
      </div>

      {/* Navigation Sections */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-6">
        {navItems.map((group) => (
          <div key={group.group} className="space-y-1">
            <h3 className="px-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
              {group.group}
            </h3>
            <div className="space-y-0.5 mt-1">
              {group.items.map((item) => {
                const isActive = pathname === item.href;
                const Icon = item.icon;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-150 ${
                      isActive
                        ? 'bg-blue-600 text-white shadow-sm font-semibold'
                        : 'text-slate-300 hover:bg-[#253E66] hover:text-white'
                    }`}
                  >
                    <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-white' : 'text-slate-400'}`} />
                    <span>{item.name}</span>
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* Sidebar Footer */}
      <div className="p-4 border-t border-[#253E66] bg-[#101F37]/80 text-[11px] text-slate-400 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-emerald-400" />
          <span>Day 1 & 2 Core Live</span>
        </div>

        <span className="text-[10px] font-mono bg-slate-800 px-1.5 py-0.5 rounded text-slate-300">v1.0</span>
      </div>
    </aside>
  );
}

