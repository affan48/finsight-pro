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
  // Multi-country fields
  country: string;
  date_format: string;
  number_format: string;
  fiscal_year_start_day: number;
  accounting_framework: string;
  industry: string;
  tax_label: string | null;
  tax_rate: string | null;
  tax_is_inclusive: boolean;
}

export interface CompanyUpdateInput {
  name?: string;
  legal_name?: string | null;
  currency?: string;
  fiscal_year_start_month?: number;
  tax_id?: string | null;
  timezone?: string;
  // Multi-country fields
  country?: string;
  date_format?: string;
  number_format?: string;
  fiscal_year_start_day?: number;
  accounting_framework?: string;
  industry?: string;
  tax_label?: string | null;
  tax_rate?: string | null;
  tax_is_inclusive?: boolean;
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

// ==============================================================================
// Day 3: Financial Reporting Types
// ==============================================================================

export interface TrialBalanceItem {
  account_id: string;
  account_code: string;
  account_name: string;
  account_type: AccountType;
  parent_code?: string | null;
  parent_name?: string | null;
  normal_balance: string;
  total_debits: string | number;
  total_credits: string | number;
  debit_balance: string | number;
  credit_balance: string | number;
}

export interface TrialBalanceReport {
  company_id: string;
  company_name: string;
  currency: string;
  as_of_date: string;
  accounts: TrialBalanceItem[];
  total_debits: string | number;
  total_credits: string | number;
  difference: string | number;
  is_balanced: boolean;
  generated_at: string;
}

export interface IncomeStatementItem {
  account_id: string;
  account_code: string;
  account_name: string;
  account_type: AccountType;
  parent_code?: string | null;
  parent_name?: string | null;
  category: string;
  amount: string | number;
}

export interface IncomeStatementSection {
  title: string;
  items: IncomeStatementItem[];
  total: string | number;
}

export interface IncomeStatementReport {
  company_id: string;
  company_name: string;
  currency: string;
  start_date: string;
  end_date: string;
  revenue: IncomeStatementSection;
  cogs?: IncomeStatementSection | null;
  gross_profit?: string | number | null;
  operating_expenses: IncomeStatementSection;
  operating_income?: string | number | null;
  total_revenue: string | number;
  total_expenses: string | number;
  net_income: string | number;
  is_profit: boolean;
  generated_at: string;
}

export interface BalanceSheetItem {
  account_id: string;
  account_code: string;
  account_name: string;
  account_type: AccountType;
  parent_code?: string | null;
  parent_name?: string | null;
  subcategory: string;
  balance: string | number;
}

export interface BalanceSheetSection {
  title: string;
  items: BalanceSheetItem[];
  total: string | number;
}

export interface BalanceSheetReport {
  company_id: string;
  company_name: string;
  currency: string;
  as_of_date: string;
  fiscal_year_start: string;
  current_assets: BalanceSheetSection;
  non_current_assets: BalanceSheetSection;
  total_assets: string | number;
  current_liabilities: BalanceSheetSection;
  long_term_liabilities: BalanceSheetSection;
  total_liabilities: string | number;
  equity_accounts: BalanceSheetSection;
  prior_unclosed_earnings: string | number;
  current_period_earnings: string | number;
  total_retained_earnings: string | number;
  total_equity: string | number;
  total_liabilities_and_equity: string | number;
  difference: string | number;
  is_balanced: boolean;
  reconciliation_note?: string | null;
  generated_at: string;
}

// ==============================================================================
// Day 4: Financial Analysis & Performance Types
// ==============================================================================

export type RatioCategory = 'LIQUIDITY' | 'PROFITABILITY' | 'SOLVENCY' | 'EFFICIENCY';
export type RatioStatus = 'AVAILABLE' | 'UNAVAILABLE' | 'WARNING';
export type HealthStatus = 'FAVORABLE' | 'CAUTION' | 'UNFAVORABLE' | 'INSUFFICIENT_DATA';
export type ComparisonTrend = 'UP' | 'DOWN' | 'FLAT' | 'UNAVAILABLE';

export interface RatioItem {
  id: string;
  name: string;
  category: RatioCategory;
  value: number | null;
  formatted_value: string;
  unit: string;
  formula: string;
  status: RatioStatus;
  status_label?: string | null;
  explanation: string;
  previous_value?: number | null;
  change_pct?: number | null;
}

export interface RatioCategorySummary {
  category: RatioCategory;
  title: string;
  description: string;
  ratios: RatioItem[];
}

export interface FinancialRatioReport {
  company_id: string;
  company_name: string;
  currency: string;
  as_of_date: string;
  period_start: string;
  period_end: string;
  categories: RatioCategorySummary[];
  generated_at: string;
}

export interface HealthIndicator {
  id: string;
  title: string;
  status: HealthStatus;
  metric: string;
  rule: string;
  description: string;
}

export interface PeriodComparisonItem {
  metric_id: string;
  name: string;
  category: 'INCOME_STATEMENT' | 'BALANCE_SHEET';
  current_value: number;
  previous_value: number;
  absolute_change: number;
  percentage_change: number | null;
  formatted_change: string;
  trend: ComparisonTrend;
  is_favorable?: boolean | null;
}

export interface PeriodComparisonReport {
  company_id: string;
  company_name: string;
  currency: string;
  current_period_label: string;
  previous_period_label: string;
  items: PeriodComparisonItem[];
  generated_at: string;
}

export interface TrendPoint {
  date: string;
  label: string;
  revenue: number;
  expenses: number;
  net_income: number;
  assets: number;
  liabilities: number;
  equity: number;
}

export interface FinancialTrendsReport {
  company_id: string;
  currency: string;
  interval: string;
  points: TrendPoint[];
  generated_at: string;
}

export interface FinancialAnalysisKPIs {
  total_revenue: number;
  total_expenses: number;
  net_income: number;
  gross_profit?: number | null;
  profit_margin?: number | null;
  total_assets: number;
  total_liabilities: number;
  total_equity: number;
}

export interface FinancialAnalysisSummaryReport {
  company_id: string;
  company_name: string;
  currency: string;
  period_start: string;
  period_end: string;
  as_of_date: string;
  kpis: FinancialAnalysisKPIs;
  health_indicators: HealthIndicator[];
  ratios: RatioItem[];
  trends: TrendPoint[];
  comparison: PeriodComparisonItem[];
  generated_at: string;
}

// ==============================================================================
// Multi-Country / International Configuration Types
// ==============================================================================

export interface CountryPreset {
  code: string;
  name: string;
  currency: string;
  currency_symbol: string;
  currency_name: string;
  timezone: string;
  timezones: string[];
  date_format: string;
  number_format: string;
  fiscal_year_start_month: number;
  fiscal_year_start_day: number;
  accounting_framework: string;
  tax_label: string;
  tax_rate: string;
  tax_is_inclusive: boolean;
  description: string;
}

export interface IndustryDefinition {
  id: string;
  name: string;
  description: string;
  recommended_template: string;
}

export interface TemplateAccountPreview {
  code: string;
  name: string;
  type: string;
  is_postable: boolean;
  parent_code: string | null;
  description: string | null;
  exists_in_company: boolean;
}

export interface CoaTemplate {
  id: string;
  name: string;
  industry: string;
  country_focus: string;
  description: string;
  total_accounts: number;
}

export interface CoaTemplatePreview extends CoaTemplate {
  accounts: TemplateAccountPreview[];
  existing_count: number;
  new_count: number;
}

export interface CoaTemplateApplyResult {
  template_id: string;
  accounts_added: number;
  accounts_skipped: number;
  message: string;
}

// ==============================================================================
// Phase 2: AI-Powered Financial Intelligence Types
// ==============================================================================

export type AuditSeverity = 'LOW' | 'MEDIUM' | 'HIGH';
export type FindingStatus = 'REQUIRES_REVIEW' | 'UNDER_REVIEW' | 'CONFIRMED_ISSUE' | 'DISMISSED' | 'RESOLVED';
export type AuditFindingType =
  | 'POTENTIAL_DUPLICATE'
  | 'UNUSUAL_AMOUNT'
  | 'UNUSUAL_FREQUENCY'
  | 'ROUND_AMOUNT'
  | 'UNUSUAL_REVERSAL'
  | 'PERIOD_END_CONCENTRATION'
  | 'ACCOUNT_COMBINATION';

export interface AuditFindingItem {
  id: string;
  company_id: string;
  scan_id?: string | null;
  journal_entry_id: string;
  entry_number?: string;
  entry_date?: string;
  entry_description?: string;
  entry_reference?: string | null;
  finding_type: AuditFindingType;
  severity: AuditSeverity;
  rule_code: string;
  title: string;
  explanation: string;
  evidence_json: Record<string, any>;
  affected_accounts: string[];
  transaction_amount: number | string;
  status: FindingStatus;
  review_notes?: string | null;
  reviewed_by?: string | null;
  reviewed_at?: string | null;
  created_at: string;
  updated_at: string;
  review_history?: Array<{
    id: string;
    previous_status: string;
    new_status: string;
    reviewer_reference?: string | null;
    review_notes?: string | null;
    created_at: string;
  }>;
}

export interface AuditKPIs {
  total_findings: number;
  unreviewed_count: number;
  under_review_count: number;
  confirmed_issues_count: number;
  dismissed_count: number;
  resolved_count: number;
  high_severity_count: number;
  medium_severity_count: number;
  low_severity_count: number;
  potential_exposure_amount: number | string;
  currency: string;
  last_scan_date?: string | null;
}

export interface HypotheticalJournalLine {
  account_code: string;
  account_name?: string;
  account_type?: string;
  debit: number | string;
  credit: number | string;
  description?: string;
}

export interface MetricComparison {
  metric_name: string;
  baseline_value: number | string;
  simulated_value: number | string;
  difference: number | string;
  percentage_change?: number | null;
  impact_direction: 'POSITIVE' | 'NEGATIVE' | 'NEUTRAL';
}

export interface RatioComparison {
  ratio_id: string;
  ratio_name: string;
  category: string;
  unit: string;
  baseline_value: number | null;
  simulated_value: number | null;
  difference: number | null;
  status: string;
}

export interface SimulationResult {
  scenario_name: string;
  scenario_type: string;
  reporting_date: string;
  currency: string;
  scenario_amount: number | string;
  hypothetical_journal_lines: HypotheticalJournalLine[];
  is_balanced: boolean;
  cash_delta: MetricComparison;
  total_assets: MetricComparison;
  total_liabilities: MetricComparison;
  total_equity: MetricComparison;
  net_income: MetricComparison;
  total_revenue: MetricComparison;
  total_expenses: MetricComparison;
  ratios: RatioComparison[];
  accounting_equation_holds: boolean;
  reconciliation_message: string;
  explanation: string;
  assumptions: string[];
  disclaimer: string;
  scenario_id?: string | null;
}

export interface AuditImpactSimulationResult {
  finding_id: string;
  finding_title: string;
  finding_type: string;
  original_entry_number: string;
  original_entry_date: string;
  transaction_amount: number | string;
  currency: string;
  reversal_journal_lines: HypotheticalJournalLine[];
  net_income: MetricComparison;
  total_assets: MetricComparison;
  total_liabilities: MetricComparison;
  total_equity: MetricComparison;
  cash_delta: MetricComparison;
  affected_accounts: Array<Record<string, any>>;
  explanation: string;
  recommendation: string;
  accounting_equation_holds: boolean;
  disclaimer: string;
}

export interface FinancialSourceReference {
  report_type: string;
  metric_or_account: string;
  value: string;
  period_or_date: string;
  note?: string;
}

export interface FinancialQuestionResponse {
  question: string;
  detected_intent: string;
  language: string;
  answer: string;
  key_metrics: Record<string, string>;
  sources: FinancialSourceReference[];
  limitations: string[];
  is_llm_generated: boolean;
  llm_provider?: string | null;
  confidence_level: string;
  suggested_followups: string[];
}

export interface AIInsightsOverview {
  company_id: string;
  company_name: string;
  currency: string;
  audit_kpis: AuditKPIs;
  health_indicators: Array<{
    id: string;
    title: string;
    status: string;
    metric: string;
    rule: string;
    description: string;
  }>;
  key_ratios: Array<any>;
  recent_simulations: Array<any>;
}


