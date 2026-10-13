'use client';

import React, { useEffect, useState } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import { Company } from '@/types/finance';
import {
  Building2,
  DollarSign,
  Calendar,
  Clock,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Save,
} from 'lucide-react';

export default function SettingsPage() {
  const [company, setCompany] = useState<Company | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Form fields
  const [name, setName] = useState('');
  const [legalName, setLegalName] = useState('');
  const [currency, setCurrency] = useState('USD');
  const [fiscalYearMonth, setFiscalYearMonth] = useState(1);
  const [taxId, setTaxId] = useState('');
  const [timezone, setTimezone] = useState('America/New_York');

  useEffect(() => {
    async function loadCompany() {
      try {
        setLoading(true);
        const data = await api.getCurrentCompany();
        setCompany(data);
        setName(data.name);
        setLegalName(data.legal_name || '');
        setCurrency(data.currency);
        setFiscalYearMonth(data.fiscal_year_start_month);
        setTaxId(data.tax_id || '');
        setTimezone(data.timezone || 'America/New_York');
      } catch (err: any) {
        setError(err.message || 'Failed to load company settings');
      } finally {
        setLoading(false);
      }
    }
    loadCompany();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setSuccess(null);

    try {
      const updated = await api.updateCurrentCompany({
        name: name.trim(),
        legal_name: legalName.trim() || null,
        currency: currency.trim().toUpperCase(),
        fiscal_year_start_month: Number(fiscalYearMonth),
        tax_id: taxId.trim() || null,
        timezone: timezone.trim(),
      });
      setCompany(updated);
      setSuccess('Company configuration saved successfully to PostgreSQL database.');
      setTimeout(() => setSuccess(null), 4000);
    } catch (err: any) {
      setError(err.message || 'Failed to update company configuration.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Company Settings"
        subtitle="Entity Legal Profile, Fiscal Calendar, and Accounting Parameters"
      />

      <main className="p-8 space-y-6 max-w-4xl mx-auto w-full">
        {success && (
          <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center gap-2.5 shadow-sm">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span className="font-medium">{success}</span>
          </div>
        )}

        {error && (
          <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2.5 shadow-sm">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
            <span className="font-medium">{error}</span>
          </div>
        )}

        <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-card overflow-hidden">
          <div className="p-6 border-b border-[#E6EBF2] bg-slate-50/50 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-[#172C4D] text-white flex items-center justify-center">
                <Building2 className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-[#172C4D]">Accounting Entity Profile</h3>
                <p className="text-xs text-slate-500">Day 1 Single-Company Core Parameters</p>
              </div>
            </div>

            <div className="text-right">
              <span className="text-[10px] font-mono text-slate-400 block">Company ID</span>
              <span className="text-xs font-mono font-semibold text-slate-700">
                {company?.id ? company.id.slice(0, 13) + '...' : 'Loading...'}
              </span>
            </div>
          </div>

          <form onSubmit={handleSave} className="p-6 space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                  Operating Trading Name <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Apex Technologies Inc."
                  className="w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] text-slate-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                  Registered Legal Name
                </label>
                <input
                  type="text"
                  value={legalName}
                  onChange={(e) => setLegalName(e.target.value)}
                  placeholder="e.g. Apex Technologies, Inc. (Delaware)"
                  className="w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] text-slate-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 flex items-center gap-1">
                  <DollarSign className="w-3.5 h-3.5 text-emerald-600" />
                  Base Currency Code (3 letters) <span className="text-rose-500">*</span>
                </label>
                <input
                  type="text"
                  maxLength={3}
                  required
                  value={currency}
                  onChange={(e) => setCurrency(e.target.value)}
                  placeholder="USD"
                  className="w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] font-mono text-slate-800 uppercase"
                />
                <p className="text-[11px] text-slate-400 mt-1">Standard currency for all ledger postings.</p>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 flex items-center gap-1">
                  <Calendar className="w-3.5 h-3.5 text-blue-600" />
                  Fiscal Year Start Month <span className="text-rose-500">*</span>
                </label>
                <select
                  value={fiscalYearMonth}
                  onChange={(e) => setFiscalYearMonth(Number(e.target.value))}
                  className="w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] bg-white focus:outline-none focus:border-[#172C4D] text-slate-800"
                >
                  <option value={1}>January (Calendar Year)</option>
                  <option value={2}>February</option>
                  <option value={3}>March</option>
                  <option value={4}>April (UK / Commonwealth Standard)</option>
                  <option value={7}>July (US State / Mid-Year)</option>
                  <option value={10}>October (US Federal Standard)</option>
                </select>
                <p className="text-[11px] text-slate-400 mt-1">Month that defines Period 1 for financial closes.</p>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5">
                  Tax Identification Number (EIN)
                </label>
                <input
                  type="text"
                  value={taxId}
                  onChange={(e) => setTaxId(e.target.value)}
                  placeholder="e.g. 12-3456789"
                  className="w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] text-slate-800"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1.5 flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5 text-slate-500" />
                  Operational Timezone
                </label>
                <select
                  value={timezone}
                  onChange={(e) => setTimezone(e.target.value)}
                  className="w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] bg-white focus:outline-none focus:border-[#172C4D] text-slate-800"
                >
                  <option value="America/New_York">America/New_York (Eastern Time)</option>
                  <option value="America/Chicago">America/Chicago (Central Time)</option>
                  <option value="America/Los_Angeles">America/Los_Angeles (Pacific Time)</option>
                  <option value="Europe/London">Europe/London (GMT/BST)</option>
                  <option value="UTC">UTC (Universal Coordinated Time)</option>
                </select>
              </div>
            </div>

            <div className="pt-4 border-t border-[#E6EBF2] flex items-center justify-between">
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <ShieldCheck className="w-4 h-4 text-emerald-600" />
                <span>Changes are audited and stored in PostgreSQL.</span>
              </div>

              <button
                type="submit"
                disabled={saving || loading}
                className="px-6 py-2.5 rounded-lg text-xs font-semibold text-white bg-[#172C4D] hover:bg-[#11223C] shadow-sm flex items-center gap-2 transition-all disabled:opacity-50"
              >
                {saving ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Save className="w-3.5 h-3.5" />
                )}
                <span>Save Company Configuration</span>
              </button>
            </div>
          </form>
        </div>
      </main>
    </div>
  );
}

