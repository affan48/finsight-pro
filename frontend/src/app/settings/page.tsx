'use client';

import React, { useEffect, useState, useCallback } from 'react';
import Header from '@/components/Header';
import { api } from '@/lib/api';
import {
  Company,
  CountryPreset,
  IndustryDefinition,
  CoaTemplate,
  CoaTemplatePreview,
} from '@/types/finance';
import {
  Building2,
  Globe2,
  DollarSign,
  Calendar,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Save,
  BarChart3,
  BookOpen,
  Eye,
  Plus,
  Lock,
  Info,
  Receipt,
  X,
} from 'lucide-react';

const MONTHS = [
  { value: 1, label: 'January' },
  { value: 2, label: 'February' },
  { value: 3, label: 'March' },
  { value: 4, label: 'April' },
  { value: 5, label: 'May' },
  { value: 6, label: 'June' },
  { value: 7, label: 'July' },
  { value: 8, label: 'August' },
  { value: 9, label: 'September' },
  { value: 10, label: 'October' },
  { value: 11, label: 'November' },
  { value: 12, label: 'December' },
];

const FRAMEWORKS = [
  { value: 'IFRS', label: 'IFRS — International Financial Reporting Standards' },
  { value: 'US_GAAP', label: 'US GAAP — Generally Accepted Accounting Principles (USA)' },
  { value: 'LOCAL', label: 'Local Standards (Ind AS, FRS 102, HGB, etc.)' },
  { value: 'OTHER', label: 'Other / Custom Framework' },
];

const NUMBER_FORMATS = [
  { value: 'STANDARD', label: 'Standard (1,234,567.89)' },
  { value: 'INDIAN_PAKISTANI', label: 'Indian / Pakistani (12,34,567.89)' },
];

const DATE_FORMATS = [
  { value: 'MM/DD/YYYY', label: 'MM/DD/YYYY (US format)' },
  { value: 'DD/MM/YYYY', label: 'DD/MM/YYYY (International)' },
  { value: 'YYYY-MM-DD', label: 'YYYY-MM-DD (ISO 8601)' },
];

function SectionCard({
  icon,
  title,
  subtitle,
  children,
  badge,
}: {
  icon: React.ReactNode;
  title: string;
  subtitle: string;
  children: React.ReactNode;
  badge?: string;
}) {
  return (
    <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-sm overflow-hidden">
      <div className="px-6 py-4 border-b border-[#E6EBF2] bg-slate-50/60 flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-[#172C4D] text-white flex items-center justify-center shrink-0">
          {icon}
        </div>
        <div className="flex-1">
          <h3 className="text-sm font-bold text-[#172C4D]">{title}</h3>
          <p className="text-[11px] text-slate-500">{subtitle}</p>
        </div>
        {badge && (
          <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-[#172C4D]/10 text-[#172C4D]">
            {badge}
          </span>
        )}
      </div>
      <div className="p-6">{children}</div>
    </div>
  );
}

function FieldLabel({ children, required }: { children: React.ReactNode; required?: boolean }) {
  return (
    <label className="block text-xs font-semibold text-slate-700 mb-1.5">
      {children}
      {required && <span className="text-rose-500 ml-0.5">*</span>}
    </label>
  );
}

function Input(props: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      {...props}
      className={`w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] text-slate-800 bg-white disabled:bg-slate-50 disabled:text-slate-400 ${props.className ?? ''}`}
    />
  );
}

function Select(props: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select
      {...props}
      className={`w-full px-3.5 py-2 text-sm rounded-lg border border-[#E6EBF2] bg-white focus:outline-none focus:border-[#172C4D] text-slate-800 disabled:bg-slate-50 disabled:text-slate-400 ${props.className ?? ''}`}
    />
  );
}

function Hint({ children }: { children: React.ReactNode }) {
  return <p className="text-[11px] text-slate-400 mt-1">{children}</p>;
}

function TemplatePreviewModal({
  preview,
  onClose,
  onApply,
  applying,
}: {
  preview: CoaTemplatePreview;
  onClose: () => void;
  onApply: () => void;
  applying: boolean;
}) {
  const accountsList = (preview as any).items || (preview as any).accounts || [];
  const newCount = (preview as any).missing_accounts_to_add ?? (preview as any).new_count ?? 0;
  const existingCount = (preview as any).existing_accounts_count ?? (preview as any).existing_count ?? 0;
  const templateName = (preview as any).template_name || preview.name || 'Chart of Accounts Template';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
      <div className="bg-white rounded-2xl shadow-2xl border border-[#E6EBF2] w-full max-w-2xl max-h-[85vh] flex flex-col">
        <div className="px-6 py-4 border-b border-[#E6EBF2] flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-[#172C4D]">{templateName}</h3>
            <p className="text-[11px] text-slate-500 mt-0.5">{preview.description}</p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-700 transition-colors">
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="px-6 py-3 bg-slate-50 border-b border-[#E6EBF2] flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full bg-emerald-500" />
            <span className="text-xs text-slate-600">
              <strong>{newCount}</strong> accounts to add
            </span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full bg-slate-300" />
            <span className="text-xs text-slate-600">
              <strong>{existingCount}</strong> already exist (will skip)
            </span>
          </div>
          <div className="ml-auto">
            <span className="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-[#172C4D]/10 text-[#172C4D]">
              {preview.country_focus}
            </span>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto px-6 py-4">
          <table className="w-full text-xs">
            <thead>
              <tr className="text-[10px] uppercase text-slate-400 border-b border-[#E6EBF2]">
                <th className="pb-1.5 text-left font-semibold">Code</th>
                <th className="pb-1.5 text-left font-semibold">Account Name</th>
                <th className="pb-1.5 text-left font-semibold">Type</th>
                <th className="pb-1.5 text-center font-semibold">Status</th>
              </tr>
            </thead>
            <tbody>
              {accountsList.map((acc: any) => {
                const isExisting = acc.already_exists ?? acc.exists_in_company ?? false;
                return (
                  <tr
                    key={acc.code}
                    className={`border-b border-[#E6EBF2]/60 last:border-0 ${isExisting ? 'opacity-40' : ''}`}
                  >
                    <td className="py-1.5 font-mono text-slate-600">{acc.code}</td>
                    <td className="py-1.5 text-slate-800">
                      {acc.parent_code && (
                        <span className="text-slate-400 mr-1">└</span>
                      )}
                      {acc.name}
                    </td>
                    <td className="py-1.5">
                      <span className="px-1.5 py-0.5 rounded text-[9px] font-semibold bg-slate-100 text-slate-600">
                        {acc.type}
                      </span>
                    </td>
                    <td className="py-1.5 text-center">
                      {isExisting ? (
                        <span className="text-[10px] text-slate-400">Exists</span>
                      ) : (
                        <span className="text-[10px] text-emerald-600 font-semibold">New</span>
                      )}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div className="px-6 py-4 border-t border-[#E6EBF2] flex items-center justify-between">
          <p className="text-[11px] text-slate-500">
            Template is applied additively — no existing accounts will be modified or deleted.
          </p>
          <div className="flex items-center gap-2">
            <button
              onClick={onClose}
              className="px-4 py-2 text-xs rounded-lg border border-[#E6EBF2] text-slate-600 hover:bg-slate-50 transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={onApply}
              disabled={applying || newCount === 0}
              className="px-5 py-2 text-xs font-semibold text-white bg-[#172C4D] hover:bg-[#11223C] rounded-lg flex items-center gap-1.5 transition-all disabled:opacity-50"
            >
              {applying ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Plus className="w-3.5 h-3.5" />}
              Apply {newCount} Accounts
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function SettingsPage() {
  const [company, setCompany] = useState<Company | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [presets, setPresets] = useState<Record<string, CountryPreset>>({});
  const [industries, setIndustries] = useState<IndustryDefinition[]>([]);
  const [templates, setTemplates] = useState<CoaTemplate[]>([]);
  const [templatePreview, setTemplatePreview] = useState<CoaTemplatePreview | null>(null);
  const [previewLoading, setPreviewLoading] = useState<string | null>(null);
  const [applying, setApplying] = useState(false);
  const [availableTimezones, setAvailableTimezones] = useState<string[]>([]);

  const [name, setName] = useState('');
  const [legalName, setLegalName] = useState('');
  const [taxId, setTaxId] = useState('');
  const [country, setCountry] = useState('US');
  const [currency, setCurrency] = useState('USD');
  const [timezone, setTimezone] = useState('America/New_York');
  const [dateFormat, setDateFormat] = useState('MM/DD/YYYY');
  const [numberFormat, setNumberFormat] = useState('STANDARD');
  const [fiscalYearMonth, setFiscalYearMonth] = useState(1);
  const [fiscalYearDay, setFiscalYearDay] = useState(1);
  const [industry, setIndustry] = useState('SAAS_TECH');
  const [accountingFramework, setAccountingFramework] = useState('US_GAAP');
  const [taxLabel, setTaxLabel] = useState('');
  const [taxRate, setTaxRate] = useState('0.00');
  const [taxIsInclusive, setTaxIsInclusive] = useState(false);

  const [currencyLocked] = useState(false);

  useEffect(() => {
    async function init() {
      try {
        setLoading(true);
        const [companyData, presetsData, industriesData, templatesData] = await Promise.all([
          api.getCurrentCompany(),
          api.getCountryPresets(),
          api.getBusinessIndustries(),
          api.getCoaTemplates(),
        ]);
        setCompany(companyData);
        setPresets(presetsData);
        setIndustries(industriesData);
        setTemplates(templatesData);

        setName(companyData.name);
        setLegalName(companyData.legal_name || '');
        setTaxId(companyData.tax_id || '');
        setCountry(companyData.country || 'US');
        setCurrency(companyData.currency);
        setTimezone(companyData.timezone || 'America/New_York');
        setDateFormat(companyData.date_format || 'MM/DD/YYYY');
        setNumberFormat(companyData.number_format || 'STANDARD');
        setFiscalYearMonth(companyData.fiscal_year_start_month);
        setFiscalYearDay(companyData.fiscal_year_start_day || 1);
        setIndustry(companyData.industry || 'SAAS_TECH');
        setAccountingFramework(companyData.accounting_framework || 'US_GAAP');
        setTaxLabel(companyData.tax_label || '');
        setTaxRate(companyData.tax_rate || '0.00');
        setTaxIsInclusive(companyData.tax_is_inclusive || false);

        const presetTimezones = presetsData[companyData.country]?.timezones || [companyData.timezone];
        setAvailableTimezones(presetTimezones);
      } catch (err: any) {
        setError(err.message || 'Failed to load company settings');
      } finally {
        setLoading(false);
      }
    }
    init();
  }, []);

  const handleCountryChange = useCallback(
    (newCountry: string) => {
      setCountry(newCountry);
      const preset = presets[newCountry];
      if (preset) {
        setCurrency(preset.currency);
        setTimezone(preset.timezone);
        setDateFormat(preset.date_format);
        setNumberFormat(preset.number_format);
        setFiscalYearMonth(preset.fiscal_year_start_month);
        setFiscalYearDay(preset.fiscal_year_start_day);
        setAccountingFramework(preset.accounting_framework);
        setTaxLabel(preset.tax_label);
        setTaxRate(String(preset.tax_rate));
        setTaxIsInclusive(preset.tax_is_inclusive);
        setAvailableTimezones(preset.timezones);
      }
    },
    [presets]
  );

  const handlePreviewTemplate = async (templateId: string) => {
    try {
      setPreviewLoading(templateId);
      const preview = await api.previewCoaTemplate(templateId);
      setTemplatePreview(preview);
    } catch (err: any) {
      setError(err.message || 'Failed to load template preview');
    } finally {
      setPreviewLoading(null);
    }
  };

  const handleApplyTemplate = async () => {
    if (!templatePreview) return;
    try {
      setApplying(true);
      const templateId = (templatePreview as any).template_id || templatePreview.id;
      const result = await api.applyCoaTemplate(templateId);
      setTemplatePreview(null);
      const added = (result as any).accounts_added ?? (result as any).added_count ?? 0;
      const skipped = (result as any).accounts_skipped ?? (result as any).skipped_count ?? 0;
      setSuccess(result.message || `Template applied: ${added} accounts added, ${skipped} skipped.`);
      setTimeout(() => setSuccess(null), 5000);
    } catch (err: any) {
      setError(err.message || 'Failed to apply template');
    } finally {
      setApplying(false);
    }
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setSuccess(null);

    try {
      const updated = await api.updateCurrentCompany({
        name: name.trim(),
        legal_name: legalName.trim() || null,
        tax_id: taxId.trim() || null,
        country: country.trim().toUpperCase(),
        currency: currency.trim().toUpperCase(),
        timezone: timezone.trim(),
        date_format: dateFormat,
        number_format: numberFormat,
        fiscal_year_start_month: Number(fiscalYearMonth),
        fiscal_year_start_day: Number(fiscalYearDay),
        industry: industry,
        accounting_framework: accountingFramework,
        tax_label: taxLabel.trim() || null,
        tax_rate: taxRate || null,
        tax_is_inclusive: taxIsInclusive,
      });
      setCompany(updated);
      setSuccess('Company configuration saved successfully to PostgreSQL.');
      setTimeout(() => setSuccess(null), 4500);
    } catch (err: any) {
      setError(err.message || 'Failed to save company settings.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex flex-col bg-[#F6F8FC]">
        <Header title="Company Settings" subtitle="International Accounting Configuration" />
        <main className="p-8 flex items-center justify-center">
          <div className="flex items-center gap-2 text-slate-500">
            <Loader2 className="w-5 h-5 animate-spin" />
            <span className="text-sm">Loading company configuration…</span>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Company Settings"
        subtitle="International Accounting Configuration — Country, Currency, Fiscal Year & Industry"
      />

      {templatePreview && (
        <TemplatePreviewModal
          preview={templatePreview}
          onClose={() => setTemplatePreview(null)}
          onApply={handleApplyTemplate}
          applying={applying}
        />
      )}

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
            <button onClick={() => setError(null)} className="ml-auto text-rose-400 hover:text-rose-600">
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        )}

        <form onSubmit={handleSave} className="space-y-6">
          {/* Section 1: Company Profile */}
          <SectionCard
            icon={<Building2 className="w-4.5 h-4.5" />}
            title="Company Profile"
            subtitle="Operating name, registered legal name, and tax identification"
            badge="Section 1"
          >
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <FieldLabel required>Operating Trading Name</FieldLabel>
                <Input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Apex Technologies Inc."
                />
              </div>
              <div>
                <FieldLabel>Registered Legal Name</FieldLabel>
                <Input
                  type="text"
                  value={legalName}
                  onChange={(e) => setLegalName(e.target.value)}
                  placeholder="e.g. Apex Technologies, Inc. (Delaware)"
                />
              </div>
              <div>
                <FieldLabel>Tax / Registration Number</FieldLabel>
                <Input
                  type="text"
                  value={taxId}
                  onChange={(e) => setTaxId(e.target.value)}
                  placeholder="e.g. NTN-1234567-8 / EIN 12-3456789"
                />
                <Hint>National Tax Number, EIN, CRN, ABN, or equivalent.</Hint>
              </div>
              <div className="flex items-start gap-2.5 p-3 bg-slate-50 rounded-lg border border-[#E6EBF2] mt-1">
                <Info className="w-3.5 h-3.5 text-slate-400 mt-0.5 shrink-0" />
                <div>
                  <p className="text-[11px] text-slate-500 font-medium">Company ID</p>
                  <p className="text-[11px] font-mono text-slate-700 mt-0.5">{company?.id}</p>
                </div>
              </div>
            </div>
          </SectionCard>

          {/* Section 2: Country & Region */}
          <SectionCard
            icon={<Globe2 className="w-4.5 h-4.5" />}
            title="Country & Region"
            subtitle="Jurisdiction, timezone, and accounting framework preference"
            badge="Section 2"
          >
            <div className="mb-4 p-3 rounded-lg bg-blue-50 border border-blue-200 flex items-start gap-2">
              <Info className="w-3.5 h-3.5 text-blue-500 mt-0.5 shrink-0" />
              <p className="text-[11px] text-blue-700">
                Selecting a country applies suggested defaults for currency, date format, fiscal year, and tax settings.
                You may override any field after selection.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <FieldLabel required>Country</FieldLabel>
                <Select
                  value={country}
                  onChange={(e) => handleCountryChange(e.target.value)}
                >
                  {Object.entries(presets).map(([code, preset]) => (
                    <option key={code} value={code}>
                      {preset.name} ({code})
                    </option>
                  ))}
                  <option value="OTHER">Other Country</option>
                </Select>
                {presets[country] && (
                  <Hint>{presets[country].description}</Hint>
                )}
              </div>

              <div>
                <FieldLabel>Operational Timezone</FieldLabel>
                <Select
                  value={timezone}
                  onChange={(e) => setTimezone(e.target.value)}
                >
                  {availableTimezones.length > 0
                    ? availableTimezones.map((tz) => (
                        <option key={tz} value={tz}>{tz}</option>
                      ))
                    : <option value={timezone}>{timezone}</option>
                  }
                  {!availableTimezones.includes('UTC') && (
                    <option value="UTC">UTC</option>
                  )}
                </Select>
              </div>

              <div className="md:col-span-2">
                <FieldLabel>Accounting Framework Preference</FieldLabel>
                <Select
                  value={accountingFramework}
                  onChange={(e) => setAccountingFramework(e.target.value)}
                >
                  {FRAMEWORKS.map((f) => (
                    <option key={f.value} value={f.value}>{f.label}</option>
                  ))}
                </Select>
                <div className="mt-2 p-2.5 bg-amber-50 border border-amber-200 rounded-lg flex items-start gap-2">
                  <Info className="w-3 h-3 text-amber-500 mt-0.5 shrink-0" />
                  <p className="text-[10px] text-amber-700">
                    This is a descriptive label for reporting purposes only. FinSight Pro does not enforce or audit
                    compliance with any specific accounting standard.
                  </p>
                </div>
              </div>
            </div>
          </SectionCard>

          {/* Section 3: Currency & Formatting */}
          <SectionCard
            icon={<DollarSign className="w-4.5 h-4.5" />}
            title="Currency & Number Formatting"
            subtitle="Base ledger currency, digit grouping, and date display format"
            badge="Section 3"
          >
            {currencyLocked && (
              <div className="mb-4 p-3 rounded-lg bg-amber-50 border border-amber-200 flex items-start gap-2">
                <Lock className="w-3.5 h-3.5 text-amber-500 mt-0.5 shrink-0" />
                <p className="text-[11px] text-amber-700 font-medium">
                  Base currency is locked because posted journal entries exist. To change currency, reverse or delete
                  all posted entries first.
                </p>
              </div>
            )}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div>
                <FieldLabel required>Base Currency (ISO 4217)</FieldLabel>
                <Input
                  type="text"
                  maxLength={3}
                  required
                  value={currency}
                  disabled={currencyLocked}
                  onChange={(e) => setCurrency(e.target.value.toUpperCase())}
                  placeholder="USD"
                  className="font-mono uppercase"
                />
                <Hint>3-letter ISO currency code for all ledger postings.</Hint>
              </div>

              <div>
                <FieldLabel>Number Format</FieldLabel>
                <Select value={numberFormat} onChange={(e) => setNumberFormat(e.target.value)}>
                  {NUMBER_FORMATS.map((f) => (
                    <option key={f.value} value={f.value}>{f.label}</option>
                  ))}
                </Select>
              </div>

              <div>
                <FieldLabel>Date Display Format</FieldLabel>
                <Select value={dateFormat} onChange={(e) => setDateFormat(e.target.value)}>
                  {DATE_FORMATS.map((f) => (
                    <option key={f.value} value={f.value}>{f.label}</option>
                  ))}
                </Select>
              </div>
            </div>
          </SectionCard>

          {/* Section 4: Financial Year */}
          <SectionCard
            icon={<Calendar className="w-4.5 h-4.5" />}
            title="Financial Year"
            subtitle="Define the start of your company's fiscal reporting period"
            badge="Section 4"
          >
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <FieldLabel required>Fiscal Year Start Month</FieldLabel>
                <Select
                  value={fiscalYearMonth}
                  onChange={(e) => setFiscalYearMonth(Number(e.target.value))}
                >
                  {MONTHS.map((m) => (
                    <option key={m.value} value={m.value}>{m.label}</option>
                  ))}
                </Select>
                <Hint>
                  Pakistan: July · India & UK: April · US / UAE / Saudi: January
                </Hint>
              </div>
              <div>
                <FieldLabel>Fiscal Year Start Day</FieldLabel>
                <Input
                  type="number"
                  min={1}
                  max={31}
                  value={fiscalYearDay}
                  onChange={(e) => setFiscalYearDay(Number(e.target.value))}
                />
                <Hint>Usually 1. Reserved for jurisdictions with non-standard start dates.</Hint>
              </div>
            </div>
          </SectionCard>

          {/* Section 5: Business Industry */}
          <SectionCard
            icon={<BarChart3 className="w-4.5 h-4.5" />}
            title="Business Industry"
            subtitle="Classifies your company for COA template recommendations and reporting context"
            badge="Section 5"
          >
            <div>
              <FieldLabel>Industry Classification</FieldLabel>
              <Select value={industry} onChange={(e) => setIndustry(e.target.value)}>
                {industries.map((ind) => (
                  <option key={ind.id} value={ind.id}>{ind.name}</option>
                ))}
              </Select>
              {industries.find((i) => i.id === industry) && (
                <Hint>{industries.find((i) => i.id === industry)!.description}</Hint>
              )}
            </div>
          </SectionCard>

          {/* Section 8: Tax Settings Foundation */}
          <SectionCard
            icon={<Receipt className="w-4.5 h-4.5" />}
            title="Tax Settings Foundation"
            subtitle="Configure tax label and default rate for display purposes"
            badge="Section 8"
          >
            <div className="mb-4 p-3 rounded-lg bg-slate-50 border border-[#E6EBF2] flex items-start gap-2">
              <Info className="w-3.5 h-3.5 text-slate-400 mt-0.5 shrink-0" />
              <p className="text-[11px] text-slate-600">
                These tax settings are configuration foundation only. They are <strong>not automatically applied</strong> to
                journal transactions or financial reports. Use for display context and future integrations.
              </p>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              <div>
                <FieldLabel>Tax Label</FieldLabel>
                <Input
                  type="text"
                  value={taxLabel}
                  onChange={(e) => setTaxLabel(e.target.value)}
                  placeholder="e.g. GST, VAT, Sales Tax"
                />
                <Hint>Display name for the primary tax type.</Hint>
              </div>
              <div>
                <FieldLabel>Default Tax Rate (%)</FieldLabel>
                <Input
                  type="number"
                  step="0.01"
                  min="0"
                  max="100"
                  value={taxRate}
                  onChange={(e) => setTaxRate(e.target.value)}
                  placeholder="0.00"
                />
              </div>
              <div className="flex flex-col justify-end">
                <label className="flex items-center gap-2.5 cursor-pointer mt-5">
                  <input
                    type="checkbox"
                    checked={taxIsInclusive}
                    onChange={(e) => setTaxIsInclusive(e.target.checked)}
                    className="w-4 h-4 rounded border-[#E6EBF2] accent-[#172C4D]"
                  />
                  <span className="text-xs font-semibold text-slate-700">Tax-Inclusive Pricing</span>
                </label>
                <Hint>When checked, prices are assumed to include tax.</Hint>
              </div>
            </div>
          </SectionCard>

          {/* Save Button */}
          <div className="flex items-center justify-between pt-2">
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <ShieldCheck className="w-4 h-4 text-emerald-600" />
              <span>All changes are persisted to PostgreSQL immediately.</span>
            </div>
            <button
              type="submit"
              disabled={saving}
              className="px-7 py-2.5 rounded-lg text-xs font-semibold text-white bg-[#172C4D] hover:bg-[#11223C] shadow-sm flex items-center gap-2 transition-all disabled:opacity-50"
            >
              {saving ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Save className="w-3.5 h-3.5" />}
              Save Company Configuration
            </button>
          </div>
        </form>

        {/* Section 6: COA Templates (outside the form) */}
        <SectionCard
          icon={<BookOpen className="w-4.5 h-4.5" />}
          title="Chart of Accounts Templates"
          subtitle="Apply pre-built account structures for your industry — additive only, never destructive"
          badge="Section 6"
        >
          <div className="mb-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 flex items-start gap-2">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 mt-0.5 shrink-0" />
            <p className="text-[11px] text-emerald-700">
              Templates are applied <strong>additively</strong>. Existing accounts are never deleted or modified.
              New accounts from the template are merged into your current Chart of Accounts.
            </p>
          </div>

          <div className="grid grid-cols-1 gap-3">
            {templates.map((tpl) => (
              <div
                key={tpl.id}
                className="flex items-center justify-between p-4 rounded-lg border border-[#E6EBF2] hover:border-[#172C4D]/30 transition-colors"
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h4 className="text-xs font-semibold text-slate-800">{tpl.name}</h4>
                    <span className="px-1.5 py-0.5 rounded text-[9px] font-mono font-semibold bg-[#172C4D]/10 text-[#172C4D]">
                      {tpl.country_focus}
                    </span>
                  </div>
                  <p className="text-[11px] text-slate-500 mt-0.5">{tpl.description}</p>
                  <p className="text-[10px] text-slate-400 mt-1">{tpl.total_accounts} accounts defined</p>
                </div>
                <button
                  onClick={() => handlePreviewTemplate(tpl.id)}
                  disabled={previewLoading === tpl.id}
                  className="ml-4 px-4 py-1.5 text-xs font-semibold rounded-lg border border-[#172C4D] text-[#172C4D] hover:bg-[#172C4D] hover:text-white transition-all flex items-center gap-1.5 disabled:opacity-50"
                >
                  {previewLoading === tpl.id ? (
                    <Loader2 className="w-3 h-3 animate-spin" />
                  ) : (
                    <Eye className="w-3 h-3" />
                  )}
                  Preview & Apply
                </button>
              </div>
            ))}
          </div>
        </SectionCard>
      </main>
    </div>
  );
}
