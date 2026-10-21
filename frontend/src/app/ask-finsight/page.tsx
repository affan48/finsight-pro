'use client';

import React, { useState } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import { FinancialQuestionResponse } from '@/types/finance';
import {
  MessageSquare,
  Send,
  Sparkles,
  Bot,
  User,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Loader2,
  FileText,
  HelpCircle,
  ArrowRight,
} from 'lucide-react';

interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  responseObj?: FinancialQuestionResponse;
  timestamp: string;
}

const SAMPLE_QUESTIONS = [
  { label: 'Why did my profit decrease?', q: 'Why did my profit decrease?' },
  { label: 'Mera profit kyun kam hua? (Roman Urdu)', q: 'Mera profit pichle month se kyun kam hua?' },
  { label: 'What is my current ratio?', q: 'What is my current ratio?' },
  { label: 'Highest expense accounts? (Roman Urdu)', q: 'Mere expenses sab se zyada kis account mein hain?' },
  { label: 'What is my cash & liquidity balance?', q: 'What happened to my cash balance?' },
  { label: 'Are there any audit findings?', q: 'What are the main audit findings?' },
];

export default function AskFinSightPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'welcome',
      sender: 'assistant',
      text: 'Hello! I am FinSight AI, your explainable financial decision-support assistant. You can ask me questions in English or Roman Urdu regarding your company profit, expenses, liquidity, ratios, or Smart Audit findings. All financial figures are strictly verified against your posted General Ledger.',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSend = async (questionText: string) => {
    const q = questionText.trim();
    if (!q || loading) return;

    const userMsg: ChatMessage = {
      id: String(Date.now()),
      sender: 'user',
      text: q,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      const res = await api.askFinancialQuestion(q);
      const assistantMsg: ChatMessage = {
        id: String(Date.now() + 1),
        sender: 'assistant',
        text: res.answer,
        responseObj: res,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err: any) {
      setError(err.message || 'Failed to process financial query.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Ask FinSight AI"
        subtitle="Conversational Financial Query Engine with Authoritative Report Attribution"
      />

      <main className="p-8 space-y-6 max-w-5xl mx-auto w-full flex-1 flex flex-col">
        {/* ── Security & Attribution Pill ── */}
        <div className="p-3 bg-white rounded-xl border border-[#E6EBF2] flex items-center justify-between text-xs text-slate-600 shadow-sm">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            <span>Company-Scoped Tool Architecture · English & Roman Urdu Supported</span>
          </div>
          <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded bg-blue-50 text-blue-700">
            Deterministic Accounting Verification
          </span>
        </div>

        {error && (
          <div className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* ── Chat Messages Container ── */}
        <div className="flex-1 bg-white rounded-xl border border-[#E6EBF2] p-6 shadow-sm flex flex-col min-h-[460px] overflow-hidden">
          <div className="flex-1 overflow-y-auto space-y-5 pr-2">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex gap-3 text-xs leading-relaxed ${
                  m.sender === 'user' ? 'justify-end' : 'justify-start'
                }`}
              >
                {m.sender === 'assistant' && (
                  <div className="w-8 h-8 rounded-lg bg-[#172C4D] text-white flex items-center justify-center shrink-0 mt-0.5">
                    <Sparkles className="w-4 h-4 text-blue-300" />
                  </div>
                )}

                <div
                  className={`max-w-2xl rounded-2xl p-4 space-y-3 ${
                    m.sender === 'user'
                      ? 'bg-[#172C4D] text-white rounded-tr-none'
                      : 'bg-slate-50 border border-[#E6EBF2] text-slate-800 rounded-tl-none shadow-sm'
                  }`}
                >
                  <p>{m.text}</p>

                  {/* Financial Key Metrics Card if attached */}
                  {m.responseObj?.key_metrics && Object.keys(m.responseObj.key_metrics).length > 0 && (
                    <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 pt-2 border-t border-[#E6EBF2]/70">
                      {Object.entries(m.responseObj.key_metrics).map(([key, val]) => (
                        <div key={key} className="p-2 bg-white rounded-lg border border-[#E6EBF2]">
                          <span className="text-[10px] font-semibold text-slate-400 block truncate">{key}</span>
                          <span className="text-xs font-bold font-mono text-[#172C4D] block mt-0.5 truncate">
                            {val}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Report Source Badges */}
                  {m.responseObj?.sources && m.responseObj.sources.length > 0 && (
                    <div className="pt-2 border-t border-[#E6EBF2]/70 flex flex-wrap items-center gap-1.5 text-[10px]">
                      <span className="text-slate-400 font-semibold">Verified From:</span>
                      {m.responseObj.sources.map((s, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded-full font-mono font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200"
                        >
                          {s.report_type} ({s.period_or_date})
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Follow-up suggestions */}
                  {m.responseObj?.suggested_followups && m.responseObj.suggested_followups.length > 0 && (
                    <div className="pt-2 flex flex-wrap gap-1.5">
                      {m.responseObj.suggested_followups.map((f, i) => (
                        <button
                          key={i}
                          onClick={() => handleSend(f)}
                          className="text-[11px] px-2.5 py-1 rounded-lg bg-white border border-[#E6EBF2] text-blue-700 hover:bg-blue-50 transition-colors flex items-center gap-1"
                        >
                          <span>{f}</span>
                          <ArrowRight className="w-2.5 h-2.5" />
                        </button>
                      ))}
                    </div>
                  )}

                  <span className={`text-[9px] block text-right mt-1 ${m.sender === 'user' ? 'text-slate-300' : 'text-slate-400'}`}>
                    {m.timestamp}
                  </span>
                </div>

                {m.sender === 'user' && (
                  <div className="w-8 h-8 rounded-lg bg-blue-600 text-white flex items-center justify-center shrink-0 mt-0.5">
                    <User className="w-4 h-4" />
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex gap-3 text-xs justify-start">
                <div className="w-8 h-8 rounded-lg bg-[#172C4D] text-white flex items-center justify-center shrink-0">
                  <Sparkles className="w-4 h-4 text-blue-300 animate-spin" />
                </div>
                <div className="bg-slate-50 border border-[#E6EBF2] rounded-2xl p-4 rounded-tl-none flex items-center gap-2 text-slate-500">
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  <span>Querying company accounting records and ratios…</span>
                </div>
              </div>
            )}
          </div>

          {/* ── Suggested Questions Chips ── */}
          <div className="pt-3 border-t border-[#E6EBF2] mt-3">
            <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider block mb-1.5">
              Suggested Questions
            </span>
            <div className="flex flex-wrap gap-1.5 max-h-20 overflow-y-auto">
              {SAMPLE_QUESTIONS.map((s, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSend(s.q)}
                  disabled={loading}
                  className="px-2.5 py-1 rounded-full text-[11px] bg-slate-100 hover:bg-blue-50 hover:text-blue-700 text-slate-700 transition-colors border border-transparent hover:border-blue-200"
                >
                  {s.label}
                </button>
              ))}
            </div>
          </div>

          {/* ── Input Box ── */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSend(input);
            }}
            className="mt-3 flex items-center gap-2"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask a question in English or Roman Urdu (e.g. 'Why did my profit decrease?')"
              className="flex-1 px-4 py-2.5 text-xs rounded-xl border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] text-slate-800 bg-white"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="px-5 py-2.5 rounded-xl text-xs font-semibold text-white bg-[#172C4D] hover:bg-[#11223C] transition-all flex items-center gap-1.5 shadow-sm disabled:opacity-50"
            >
              <Send className="w-3.5 h-3.5" />
              <span>Ask</span>
            </button>
          </form>
        </div>
      </main>
    </div>
  );
}

