export type AccountType = 'ASSET' | 'LIABILITY' | 'EQUITY' | 'REVENUE' | 'EXPENSE';

export interface Account {
  id: string;
  company_id: string;
  code: string;
  name: string;
  type: AccountType;
  parent_id: string | null;
  is_active: boolean;
  is_postable: boolean;
  description: string | null;
  created_at: string;
  updated_at: string;
  parent_code?: string | null;
  parent_name?: string | null;
  children_count?: number;
}

export interface AccountTree extends Account {
  children: AccountTree[];
}

export interface AccountCreateInput {
  code: string;
  name: string;
  type: AccountType;
  parent_id?: string | null;
  is_active?: boolean;
  is_postable?: boolean;
  description?: string | null;
}

export interface AccountUpdateInput {
  code?: string;
  name?: string;
  type?: AccountType;
  parent_id?: string | null;
  is_active?: boolean;
  is_postable?: boolean;
  description?: string | null;
}

export interface Company {
  id: string;
  name: string;
  legal_name: string | null;
  currency: string;
  fiscal_year_start_month: number;
  tax_id: string | null;
  timezone: string;
  created_at: string;
  updated_at: string;
}

export interface CompanyUpdateInput {
  name?: string;
  legal_name?: string | null;
  currency?: string;
  fiscal_year_start_month?: number;
  tax_id?: string | null;
  timezone?: string;
}

export interface AccountTypeSummary {
  count: number;
  active_count: number;
  postable_count: number;
}

export interface DashboardSummary {
  company: Company;
  total_accounts: number;
  active_accounts: number;
  inactive_accounts: number;
  postable_accounts: number;
  header_accounts: number;
  type_breakdown: Record<AccountType, AccountTypeSummary>;
  recent_accounts: Account[];
}

export type JournalStatus = 'DRAFT' | 'POSTED' | 'VOID';

export interface JournalLine {
  id: string;
  journal_entry_id: string;
  account_id: string;
  account_code?: string;
  account_name?: string;
  account_type?: string;
  description: string | null;
  debit: string | number;
  credit: string | number;
  line_number: number;
}

export interface JournalLineInput {
  account_id: string;
  description?: string;
  debit: string | number;
  credit: string | number;
  line_number?: number;
}

export interface JournalEntry {
  id: string;
  company_id: string;
  entry_number: string;
  date: string;
  description: string;
  reference: string | null;
  status: JournalStatus;
  posted_at?: string | null;
  posted_by?: string | null;
  reversal_of_id?: string | null;
  reversed_by_id?: string | null;
  is_reversed?: boolean;
  reversal_entry_number?: string | null;
  reversed_entry_number?: string | null;
  lines: JournalLine[];
  total_debit: string | number;
  total_credit: string | number;
  is_balanced?: boolean;
  created_at: string;
  updated_at: string;
}

export interface JournalEntryCreateInput {
  entry_number?: string;
  date: string;
  description: string;
  reference?: string;
  lines: JournalLineInput[];
  auto_post?: boolean;
}

export interface JournalEntryUpdateInput {
  date?: string;
  description?: string;
  reference?: string;
  lines?: JournalLineInput[];
}

export interface LedgerTransaction {
  line_id: string;
  journal_entry_id: string;
  entry_number: string;
  date: string;
  reference: string | null;
  description: string;
  debit: string | number;
  credit: string | number;
  signed_amount: string | number;
  running_balance: string | number;
  running_balance_type: string;
  running_balance_formatted: string;
}

export interface AccountLedgerReport {
  account_id: string;
  account_code: string;
  account_name: string;
  account_type: AccountType;
  normal_balance: string;
  start_date?: string | null;
  end_date?: string | null;
  opening_balance: string | number;
  opening_balance_type: string;
  total_debits: string | number;
  total_credits: string | number;
  net_change: string | number;
  closing_balance: string | number;
  closing_balance_type: string;
  closing_balance_formatted: string;
  transaction_count: number;
  transactions: LedgerTransaction[];
}

export interface LedgerAccountSummaryItem {
  account_id: string;
  code: string;
  name: string;
  type: AccountType;
  normal_balance: string;
  total_debits: string | number;
  total_credits: string | number;
  net_balance: string | number;
  balance_type: string;
  balance_formatted: string;
  posted_lines_count: number;
}
