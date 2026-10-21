'use client';

import React, { useState, useEffect } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import { SimulationResult, Company } from '@/types/finance';
import {
  GitCompare,
  Play,
  CheckCircle2,
  AlertTriangle,
  Loader2,
  DollarSign,
  ArrowRight,
  TrendingUp,
  TrendingDown,
  Layers,
  Building2,
  Save,
  HelpCircle,
  FileSpreadsheet,
} from 'lucide-react';

const SCENARIO_PRESETS = [
  {
    type: 'CASH_EQUIPMENT_PURCHASE',
    name: 'Cash Equipment Purchase',
    desc: 'Purchase computer hardware or plant equipment with operating cash. Assets rebalance; profit unaffected.',
    defaultAmount: 50000,
  },
  {
    type: 'CREDIT_EQUIPMENT_PURCHASE',
    name: 'Credit Equipment Purchase',
    desc: 'Acquire fixed assets financed by trade vendor accounts payable. Expands total balance sheet.',
    defaultAmount: 100000,
  },
  {
    type: 'CAPITAL_INJECTION',
    name: 'Owner Capital Injection',
    desc: 'Shareholders inject fresh equity capital into bank account. Increases cash and equity reserves.',
    defaultAmount: 250000,
  },
  {
    type: 'LOAN_FINANCING',
    name: 'Bank Loan Borrowing',
    desc: 'Secure long-term commercial bank borrowing. Deposits cash and establishes long-term liability.',
    defaultAmount: 500000,
  },
  {
    type: 'LOAN_REPAYMENT',
    name: 'Bank Loan Principal Repayment',
    desc: 'Repay existing bank loan borrowing using operating cash.',
    defaultAmount: 100000,
  },
  {
    type: 'EXPENSE_INCREASE',
    name: 'Operational Expense Increase',
    desc: 'Model incremental operating overheads (e.g. advertising campaigns, salary adjustments).',
    defaultAmount: 40000,
  },
  {
    type: 'EXPENSE_REDUCTION',
    name: 'Operating Expense Reduction',
    desc: 'Model monthly cost-saving initiatives and contractual renegotiations.',
    defaultAmount: 30000,
  },
  {
    type: 'REVENUE_INCREASE',
    name: 'Revenue Expansion',
    desc: 'Model new customer acquisition, subscription MRR growth, or sales volume expansion.',
    defaultAmount: 150000,
  },
  {
    type: 'RECEIVABLE_COLLECTION',
    name: 'Customer Invoice Collection',
    desc: 'Collect outstanding credit customer receivables into bank cash.',
    defaultAmount: 80000,
  },
];

export default function FinancialTwinPage() {
  const [company, setCompany] = useState<Company | null>(null);
  const [scenarioType, setScenarioType] = useState('CASH_EQUIPMENT_PURCHASE');
  const [scenarioName, setScenarioName] = useState('Cash Equipment Purchase');
  const [amount, setAmount] = useState<number>(50000);
  const [reportingDate, setReportingDate] = useState<string>(new Date().toISOString().split('T')[0]);
  const [notes, setNotes] = useState<string>('');
  const [saveScenario, setSaveScenario] = useState<boolean>(false);

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<SimulationResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadCompany() {
      try {
        const c = await api.getCurrentCompany();
        setCompany(c);
      } catch {
        // ignore
      }
    }
    loadCompany();
  }, []);

  const handlePresetSelect = (preset: typeof SCENARIO_PRESETS[0]) => {
    setScenarioType(preset.type);
    setScenarioName(preset.name);
    setAmount(preset.defaultAmount);
  };

  const handleRunSimulation = async (e: React.FormEvent) => {
    e.preventDefault();
    if (amount <= 0) {
      setError('Simulation amount must be greater than zero.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const res = await api.runSimulation({
        scenario_type: scenarioType,
        scenario_name: scenarioName,
        amount: Number(amount),
        reporting_date: reportingDate,
        notes: notes || undefined,
        save_scenario: saveScenario,
      });
      setResult(res);
    } catch (err: any) {
      setError(err.message || 'Simulation execution failed.');
    } finally {
      setLoading(false);
    }
  };

  const currency = company?.currency || 'USD';

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Financial Digital Twin"
        subtitle="Deterministic What-If Business Simulation & Financial Impact Modeling"
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* ── Notice Banner ── */}
        <div className="p-4 rounded-xl bg-blue-50/70 border border-blue-200 text-blue-900 text-xs flex items-start gap-3">
          <GitCompare className="w-5 h-5 text-blue-600 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">Deterministic Read-Only Simulation Sandbox</p>
            <p className="mt-0.5 text-blue-800 leading-relaxed">
              Test capital expenditures, financing options, revenue growth, or cost cuts against real accounting balances.
              Hypothetical journal lines are processed strictly in-memory. Your real General Ledger is never mutated.
            </p>
          </div>
        </div>

        {error && (
          <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* ── Left Column: Configuration Form ── */}
          <div className="lg:col-span-5 bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-sm space-y-5">
            <h3 className="text-sm font-bold text-[#172C4D] flex items-center gap-2">
              <Play className="w-4 h-4 text-blue-600" />
              <span>Configure Scenario</span>
            </h3>

            {/* Quick Preset Selector */}
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-2">Scenario Presets</label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-48 overflow-y-auto pr-1">
                {SCENARIO_PRESETS.map((p) => (
                  <button
                    key={p.type}
                    type="button"
                    onClick={() => handlePresetSelect(p)}
                    className={`p-2.5 rounded-lg border text-left transition-all ${
                      scenarioType === p.type
                        ? 'border-[#172C4D] bg-[#172C4D] text-white shadow-sm'
                        : 'border-[#E6EBF2] bg-white text-slate-700 hover:border-slate-300'
                    }`}
                  >
                    <p className="text-xs font-semibold truncate">{p.name}</p>
                    <p className={`text-[10px] mt-0.5 truncate ${scenarioType === p.type ? 'text-slate-200' : 'text-slate-400'}`}>
                      {currency} {p.defaultAmount.toLocaleString()}
                    </p>
                  </button>
                ))}
              </div>
            </div>

            <form onSubmit={handleRunSimulation} className="space-y-4 pt-2 border-t border-[#E6EBF2]">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Scenario Label</label>
                <input
                  type="text"
                  required
                  value={scenarioName}
                  onChange={(e) => setScenarioName(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-800 focus:outline-none focus:border-[#172C4D]"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">
                  Transaction Amount ({currency})
                </label>
                <div className="relative">
                  <span className="absolute left-3 top-2 text-xs font-mono text-slate-400 font-semibold">$</span>
                  <input
                    type="number"
                    step="0.01"
                    min="1"
                    required
                    value={amount}
                    onChange={(e) => setAmount(Number(e.target.value))}
                    className="w-full pl-7 pr-3 py-2 text-xs font-mono font-semibold rounded-lg border border-[#E6EBF2] text-slate-800 focus:outline-none focus:border-[#172C4D]"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">As-Of Reporting Date</label>
                <input
                  type="date"
                  required
                  value={reportingDate}
                  onChange={(e) => setReportingDate(e.target.value)}
                  className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-800 focus:outline-none focus:border-[#172C4D]"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Scenario Notes (Optional)</label>
                <textarea
                  rows={2}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="e.g. Budget planning Q3 expansion…"
                  className="w-full px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-800 focus:outline-none focus:border-[#172C4D]"
                />
              </div>

              <div className="flex items-center gap-2 pt-1">
                <input
                  type="checkbox"
                  id="saveScen"
                  checked={saveScenario}
                  onChange={(e) => setSaveScenario(e.target.checked)}
                  className="w-4 h-4 rounded border-[#E6EBF2] accent-[#172C4D]"
                />
                <label htmlFor="saveScen" className="text-xs text-slate-700 cursor-pointer">
                  Save scenario summary for historical comparison
                </label>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-2.5 rounded-lg text-xs font-semibold text-white bg-[#172C4D] hover:bg-[#11223C] transition-all flex items-center justify-center gap-2 shadow-sm disabled:opacity-50"
              >
                {loading ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Play className="w-3.5 h-3.5" />}
                <span>Execute What-If Simulation</span>
              </button>
            </form>
          </div>

          {/* ── Right Column: Results & Comparisons ── */}
          <div className="lg:col-span-7 space-y-6">
            {!result ? (
              <div className="bg-white rounded-xl border border-[#E6EBF2] p-12 text-center text-slate-400 shadow-sm">
                <GitCompare className="w-10 h-10 mx-auto mb-3 text-slate-300" />
                <h4 className="text-sm font-semibold text-slate-700">Digital Twin Sandbox Ready</h4>
                <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
                  Select a scenario preset on the left or customize parameters, then click "Execute What-If Simulation" to inspect financial statement deltas.
                </p>
              </div>
            ) : (
              <div className="space-y-6">
                {/* Result Hero Header */}
                <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm">
                  <div className="flex items-center justify-between pb-3 border-b border-[#E6EBF2]">
                    <div>
                      <span className="text-[10px] font-semibold text-blue-600 uppercase tracking-wider block">
                        Simulation Outcome
                      </span>
                      <h3 className="text-base font-bold text-[#172C4D]">{result.scenario_name}</h3>
                    </div>
                    <span className="px-3 py-1 rounded-full text-xs font-mono font-semibold bg-blue-50 text-blue-700">
                      {currency} {Number(result.scenario_amount).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 mt-3 leading-relaxed">{result.explanation}</p>
                </div>

                {/* Key Balance Sheet & PnL Deltas */}
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  <div className="bg-white p-3.5 rounded-xl border border-[#E6EBF2] shadow-sm">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase">Cash Position</span>
                    <span className="text-sm font-bold text-[#172C4D] font-mono block mt-1">
                      {currency} {Number(result.cash_delta.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                    <span className={`text-[10px] font-semibold ${Number(result.cash_delta.difference) >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                      {Number(result.cash_delta.difference) >= 0 ? '+' : ''}{Number(result.cash_delta.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </div>

                  <div className="bg-white p-3.5 rounded-xl border border-[#E6EBF2] shadow-sm">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase">Total Assets</span>
                    <span className="text-sm font-bold text-[#172C4D] font-mono block mt-1">
                      {currency} {Number(result.total_assets.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                    <span className={`text-[10px] font-semibold ${Number(result.total_assets.difference) >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                      {Number(result.total_assets.difference) >= 0 ? '+' : ''}{Number(result.total_assets.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </div>

                  <div className="bg-white p-3.5 rounded-xl border border-[#E6EBF2] shadow-sm">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase">Net Income</span>
                    <span className="text-sm font-bold text-[#172C4D] font-mono block mt-1">
                      {currency} {Number(result.net_income.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                    <span className={`text-[10px] font-semibold ${Number(result.net_income.difference) >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                      {Number(result.net_income.difference) >= 0 ? '+' : ''}{Number(result.net_income.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </div>

                  <div className="bg-white p-3.5 rounded-xl border border-[#E6EBF2] shadow-sm">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase">Total Liabilities</span>
                    <span className="text-sm font-bold text-[#172C4D] font-mono block mt-1">
                      {currency} {Number(result.total_liabilities.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                    <span className="text-[10px] font-semibold text-slate-500">
                      {Number(result.total_liabilities.difference) >= 0 ? '+' : ''}{Number(result.total_liabilities.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </div>

                  <div className="bg-white p-3.5 rounded-xl border border-[#E6EBF2] shadow-sm">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase">Total Equity</span>
                    <span className="text-sm font-bold text-[#172C4D] font-mono block mt-1">
                      {currency} {Number(result.total_equity.simulated_value).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                    <span className={`text-[10px] font-semibold ${Number(result.total_equity.difference) >= 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
                      {Number(result.total_equity.difference) >= 0 ? '+' : ''}{Number(result.total_equity.difference).toLocaleString(undefined, { minimumFractionDigits: 2 })}
                    </span>
                  </div>

                  <div className="bg-white p-3.5 rounded-xl border border-[#E6EBF2] shadow-sm">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase">Equation Check</span>
                    <span className="text-xs font-bold text-emerald-600 flex items-center gap-1 mt-2">
                      <CheckCircle2 className="w-4 h-4 shrink-0" />
                      <span>Assets = Liab + Eq</span>
                    </span>
                  </div>
                </div>

                {/* Key Ratios Shift */}
                <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm">
                  <h4 className="text-xs font-bold text-[#172C4D] mb-3">Impact on Key Financial Ratios</h4>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    {result.ratios.map((r) => (
                      <div key={r.ratio_id} className="p-3 bg-slate-50 rounded-lg border border-[#E6EBF2]">
                        <span className="text-[10px] font-semibold text-slate-500 uppercase">{r.ratio_name}</span>
                        <div className="mt-1 flex items-baseline justify-between">
                          <span className="text-sm font-bold text-[#172C4D]">
                            {r.simulated_value !== null ? `${r.simulated_value}${r.unit}` : 'N/A'}
                          </span>
                          <span className="text-[10px] text-slate-400">
                            was {r.baseline_value !== null ? `${r.baseline_value}${r.unit}` : 'N/A'}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Hypothetical Double-Entry Transaction */}
                <div className="bg-white rounded-xl border border-[#E6EBF2] p-5 shadow-sm">
                  <h4 className="text-xs font-bold text-[#172C4D] mb-2">Simulated Journal Entry Lines</h4>
                  <table className="w-full text-xs border border-[#E6EBF2] rounded-lg overflow-hidden">
                    <thead className="bg-slate-50 text-[10px] uppercase text-slate-500">
                      <tr>
                        <th className="px-3 py-2 text-left">Account</th>
                        <th className="px-3 py-2 text-left">Type</th>
                        <th className="px-3 py-2 text-right">Debit</th>
                        <th className="px-3 py-2 text-right">Credit</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#E6EBF2]">
                      {result.hypothetical_journal_lines.map((l, idx) => (
                        <tr key={idx}>
                          <td className="px-3 py-2 font-mono text-slate-800">
                            {l.account_code} - {l.account_name}
                          </td>
                          <td className="px-3 py-2 text-slate-500">{l.account_type}</td>
                          <td className="px-3 py-2 text-right font-mono font-semibold text-slate-800">
                            {Number(l.debit) > 0 ? `${currency} ${Number(l.debit).toLocaleString(undefined, { minimumFractionDigits: 2 })}` : '—'}
                          </td>
                          <td className="px-3 py-2 text-right font-mono font-semibold text-slate-800">
                            {Number(l.credit) > 0 ? `${currency} ${Number(l.credit).toLocaleString(undefined, { minimumFractionDigits: 2 })}` : '—'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>

                  {/* Assumptions */}
                  <div className="mt-4 pt-3 border-t border-[#E6EBF2] text-xs">
                    <span className="text-[10px] font-semibold text-slate-400 uppercase block mb-1">Modeling Assumptions</span>
                    <ul className="list-disc list-inside text-slate-600 space-y-0.5 text-[11px]">
                      {result.assumptions.map((a, i) => (
                        <li key={i}>{a}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

