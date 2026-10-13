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
};
