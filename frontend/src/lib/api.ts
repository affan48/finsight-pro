import {
  Account,
  AccountTree,
  AccountCreateInput,
  AccountUpdateInput,
  Company,
  CompanyUpdateInput,
  DashboardSummary,
  JournalEntry,
  JournalEntryCreateInput,
  JournalEntryUpdateInput,
  AccountLedgerReport,
  LedgerAccountSummaryItem,
  TrialBalanceReport,
  IncomeStatementReport,
  BalanceSheetReport,
  FinancialRatioReport,
  FinancialAnalysisSummaryReport,
  FinancialTrendsReport,
  PeriodComparisonReport,
  CountryPreset,
  IndustryDefinition,
  CoaTemplate,
  CoaTemplatePreview,
  CoaTemplateApplyResult,
  AuditFindingItem,
  AuditKPIs,
  SimulationResult,
  AuditImpactSimulationResult,
  FinancialQuestionResponse,
  AIInsightsOverview,
} from '@/types/finance';


const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1';

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  const response = await fetch(url, {
    ...options,
    headers,
    cache: 'no-store',
  });

  if (!response.ok) {
    let errorMessage = `HTTP error ${response.status}`;
    try {
      const errorJson = await response.json();
      if (errorJson.detail) {
        if (typeof errorJson.detail === 'string') {
          errorMessage = errorJson.detail;
        } else if (Array.isArray(errorJson.detail)) {
          errorMessage = errorJson.detail
            .map((d: any) => `${d.loc?.slice(-1)[0] || 'field'}: ${d.msg}`)
            .join(', ');
        }
      }
    } catch {
      // ignore json parse error
    }
    throw new Error(errorMessage);
  }

  if (response.status === 204) {
    return {} as T;
  }

  return response.json();
}

export const api = {
  // Accounts
  getAccounts: async (params?: { search?: string; type?: string; is_active?: boolean; is_postable?: boolean }) => {
    const query = new URLSearchParams();
    if (params?.search) query.set('search', params.search);
    if (params?.type) query.set('type', params.type);
    if (params?.is_active !== undefined) query.set('is_active', String(params.is_active));
    if (params?.is_postable !== undefined) query.set('is_postable', String(params.is_postable));
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<Account[]>(`/accounts${qs}`);
  },

  getAccountTree: async () => {
    return request<AccountTree[]>('/accounts/tree');
  },

  createAccount: async (data: AccountCreateInput) => {
    return request<Account>('/accounts', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  updateAccount: async (id: string, data: AccountUpdateInput) => {
    return request<Account>(`/accounts/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  deleteAccount: async (id: string) => {
    return request<void>(`/accounts/${id}`, {
      method: 'DELETE',
    });
  },

  seedDemoAccounts: async () => {
    return request<{ message: string; account_count: number }>('/accounts/seed', {
      method: 'POST',
    });
  },

  // Company / Settings
  getCurrentCompany: async () => {
    return request<Company>('/companies/current');
  },

  updateCurrentCompany: async (data: CompanyUpdateInput) => {
    return request<Company>('/companies/current', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  getCountryPresets: async (): Promise<Record<string, CountryPreset>> => {
    return request<Record<string, CountryPreset>>('/companies/presets');
  },

  getBusinessIndustries: async (): Promise<IndustryDefinition[]> => {
    return request<IndustryDefinition[]>('/companies/industries');
  },

  getCoaTemplates: async (): Promise<CoaTemplate[]> => {
    return request<CoaTemplate[]>('/companies/templates');
  },

  previewCoaTemplate: async (templateId: string): Promise<CoaTemplatePreview> => {
    return request<CoaTemplatePreview>(`/companies/templates/${templateId}/preview`);
  },

  applyCoaTemplate: async (templateId: string): Promise<CoaTemplateApplyResult> => {
    return request<CoaTemplateApplyResult>(`/companies/templates/${templateId}/apply`, {
      method: 'POST',
    });
  },

  // Dashboard
  getDashboardSummary: async () => {
    return request<DashboardSummary>('/dashboard/summary');
  },

  // Journals
  getJournalEntries: async (params?: {
    status?: string;
    search?: string;
    start_date?: string;
    end_date?: string;
  }) => {
    const query = new URLSearchParams();
    if (params?.status && params.status !== 'ALL') query.set('status', params.status);
    if (params?.search) query.set('search', params.search);
    if (params?.start_date) query.set('start_date', params.start_date);
    if (params?.end_date) query.set('end_date', params.end_date);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<JournalEntry[]>(`/journal-entries${qs}`);
  },

  getJournalEntry: async (id: string) => {
    return request<JournalEntry>(`/journal-entries/${id}`);
  },

  createJournalEntry: async (data: JournalEntryCreateInput) => {
    return request<JournalEntry>('/journal-entries', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  updateJournalEntry: async (id: string, data: JournalEntryUpdateInput) => {
    return request<JournalEntry>(`/journal-entries/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },

  deleteJournalEntry: async (id: string) => {
    return request<void>(`/journal-entries/${id}`, {
      method: 'DELETE',
    });
  },

  postJournalEntry: async (id: string, data?: { posted_by?: string }) => {
    return request<JournalEntry>(`/journal-entries/${id}/post`, {
      method: 'POST',
      body: JSON.stringify(data || {}),
    });
  },

  reverseJournalEntry: async (id: string, data?: { date?: string; description?: string; posted_by?: string }) => {
    return request<JournalEntry>(`/journal-entries/${id}/reverse`, {
      method: 'POST',
      body: JSON.stringify(data || {}),
    });
  },

  // General Ledger
  getAccountLedger: async (
    accountId: string,
    params?: { start_date?: string; end_date?: string }
  ) => {
    const query = new URLSearchParams();
    if (params?.start_date) query.set('start_date', params.start_date);
    if (params?.end_date) query.set('end_date', params.end_date);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<AccountLedgerReport>(`/ledger/accounts/${accountId}${qs}`);
  },

  getLedgerSummary: async (asOfDate?: string) => {
    const query = new URLSearchParams();
    if (asOfDate) query.set('as_of_date', asOfDate);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<LedgerAccountSummaryItem[]>(`/ledger/summary${qs}`);
  },

  // Financial Reports (Day 3)
  getTrialBalance: async (params?: { as_of_date?: string; include_zero_balances?: boolean }) => {
    const query = new URLSearchParams();
    if (params?.as_of_date) query.set('as_of_date', params.as_of_date);
    if (params?.include_zero_balances !== undefined) {
      query.set('include_zero_balances', String(params.include_zero_balances));
    }
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<TrialBalanceReport>(`/reports/trial-balance${qs}`);
  },

  getIncomeStatement: async (params?: { start_date?: string; end_date?: string }) => {
    const query = new URLSearchParams();
    if (params?.start_date) query.set('start_date', params.start_date);
    if (params?.end_date) query.set('end_date', params.end_date);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<IncomeStatementReport>(`/reports/income-statement${qs}`);
  },

  getBalanceSheet: async (params?: { as_of_date?: string }) => {
    const query = new URLSearchParams();
    if (params?.as_of_date) query.set('as_of_date', params.as_of_date);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<BalanceSheetReport>(`/reports/balance-sheet${qs}`);
  },

  // Financial Analysis (Day 4)
  getFinancialRatios: async (params?: { as_of_date?: string; period_start?: string; period_end?: string }) => {
    const query = new URLSearchParams();
    if (params?.as_of_date) query.set('as_of_date', params.as_of_date);
    if (params?.period_start) query.set('period_start', params.period_start);
    if (params?.period_end) query.set('period_end', params.period_end);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<FinancialRatioReport>(`/analysis/ratios${qs}`);
  },

  getFinancialAnalysisSummary: async (params?: { start_date?: string; end_date?: string }) => {
    const query = new URLSearchParams();
    if (params?.start_date) query.set('start_date', params.start_date);
    if (params?.end_date) query.set('end_date', params.end_date);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<FinancialAnalysisSummaryReport>(`/analysis/summary${qs}`);
  },

  getFinancialTrends: async (months: number = 6) => {
    return request<FinancialTrendsReport>(`/analysis/trends?months=${months}`);
  },

  getPeriodComparison: async (params?: {
    current_start?: string;
    current_end?: string;
    previous_start?: string;
    previous_end?: string;
  }) => {
    const query = new URLSearchParams();
    if (params?.current_start) query.set('current_start', params.current_start);
    if (params?.current_end) query.set('current_end', params.current_end);
    if (params?.previous_start) query.set('previous_start', params.previous_start);
    if (params?.previous_end) query.set('previous_end', params.previous_end);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<PeriodComparisonReport>(`/analysis/comparison${qs}`);
  },

  // Export File Downloader
  downloadFile: async (endpoint: string, fallbackFilename: string) => {
    const url = `${API_BASE}${endpoint}`;
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`Failed to download report (HTTP ${response.status})`);
    }
    let filename = fallbackFilename;
    const disposition = response.headers.get('Content-Disposition');
    if (disposition && disposition.includes('filename=')) {
      const match = disposition.match(/filename="?([^"]+)"?/);
      if (match && match[1]) {
        filename = match[1];
      }
    }
    const blob = await response.blob();
    const downloadUrl = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(downloadUrl);
  },

  // ============================================================================
  // Phase 2: AI Financial Intelligence & Smart Audit APIs
  // ============================================================================

  triggerAuditScan: async (params?: {
    date_from?: string;
    date_to?: string;
    duplicate_window_days?: number;
    min_history_threshold?: number;
    large_amount_iqr_multiplier?: number;
  }) => {
    return request<{
      scan_id: string;
      scanned_at: string;
      total_entries_scanned: number;
      total_findings_detected: number;
      parameters: any;
      status: string;
    }>('/audit/scan', {
      method: 'POST',
      body: JSON.stringify(params || {}),
    });
  },

  getAuditFindings: async (params?: {
    severity?: string;
    finding_type?: string;
    status?: string;
    date_from?: string;
    date_to?: string;
    account_code?: string;
    limit?: number;
    offset?: number;
  }) => {
    const query = new URLSearchParams();
    if (params?.severity) query.set('severity', params.severity);
    if (params?.finding_type) query.set('finding_type', params.finding_type);
    if (params?.status) query.set('status', params.status);
    if (params?.date_from) query.set('date_from', params.date_from);
    if (params?.date_to) query.set('date_to', params.date_to);
    if (params?.account_code) query.set('account_code', params.account_code);
    if (params?.limit) query.set('limit', String(params.limit));
    if (params?.offset) query.set('offset', String(params.offset));
    const qs = query.toString() ? `?${query.toString()}` : '';
    return request<{
      items: AuditFindingItem[];
      total: number;
      limit: number;
      offset: number;
    }>(`/audit/findings${qs}`);
  },

  getAuditFinding: async (id: string) => {
    return request<AuditFindingItem>(`/audit/findings/${id}`);
  },

  updateAuditFinding: async (id: string, status: string, review_notes?: string) => {
    return request<AuditFindingItem>(`/audit/findings/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ status, review_notes }),
    });
  },

  getAuditKPIs: async () => {
    return request<AuditKPIs>('/audit/kpis');
  },

  simulateFindingImpact: async (findingId: string, reportingDate?: string) => {
    return request<AuditImpactSimulationResult>('/audit/impact-simulation', {
      method: 'POST',
      body: JSON.stringify({
        finding_id: findingId,
        reporting_date: reportingDate,
      }),
    });
  },

  runSimulation: async (params: {
    scenario_type: string;
    scenario_name: string;
    amount: number;
    reporting_date?: string;
    debit_account_code?: string;
    credit_account_code?: string;
    notes?: string;
    save_scenario?: boolean;
  }) => {
    return request<SimulationResult>('/simulations/run', {
      method: 'POST',
      body: JSON.stringify(params),
    });
  },

  getSavedSimulations: async () => {
    return request<any[]>('/simulations');
  },

  askFinancialQuestion: async (question: string, asOfDate?: string) => {
    return request<FinancialQuestionResponse>('/ai/ask', {
      method: 'POST',
      body: JSON.stringify({
        question,
        as_of_date: asOfDate,
      }),
    });
  },

  getAIInsightsOverview: async () => {
    return request<AIInsightsOverview>('/ai/insights');
  },
};

