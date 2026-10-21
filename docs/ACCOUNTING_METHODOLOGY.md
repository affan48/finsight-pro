# FinSight Pro — Accounting Methodology & Mathematical Engine

---

## 1. Double-Entry Bookkeeping Principles

FinSight Pro strictly implements Luca Pacioli's double-entry bookkeeping framework. Every economic event is recorded with at least two reciprocal entries: a **Debit (Dr)** and a **Credit (Cr)**.

### 1.1 Account Types & Normal Balances
FinSight Pro classifies accounts into five standard categories, each with an inherent normal balance direction:

$$\begin{array}{|l|c|c|c|}
\hline
\textbf{Account Category} & \textbf{Normal Balance} & \textbf{Debit Effect} & \textbf{Credit Effect} \\
\hline
\text{Asset} & \text{Debit} & \text{Increase (+)} & \text{Decrease (-)} \\
\text{Liability} & \text{Credit} & \text{Decrease (-)} & \text{Increase (+)} \\
\text{Equity} & \text{Credit} & \text{Decrease (-)} & \text{Increase (+)} \\
\text{Revenue} & \text{Credit} & \text{Decrease (-)} & \text{Increase (+)} \\
\text{Expense} & \text{Debit} & \text{Increase (+)} & \text{Decrease (-)} \\
\hline
\end{array}$$

### 1.2 Atomic Posting Condition
For any journal entry with $n$ lines ($n \ge 2$):

$$\sum_{i=1}^{n} \text{Debit}_i = \sum_{i=1}^{n} \text{Credit}_i \quad \text{where} \quad \text{Debit}_i \ge 0, \; \text{Credit}_i \ge 0, \; \text{Debit}_i + \text{Credit}_i > 0$$

An entry where $\left| \sum \text{Debit} - \sum \text{Credit} \right| > 0.0000$ is rejected with an HTTP 422 Unprocessable Content exception.

---

## 2. General Ledger Running Balances

For any postable account $A$, the net signed transaction impact $\Delta_j$ of journal line $j$ is calculated according to the account's normal balance:

$$\Delta_j = \begin{cases}
\text{Debit}_j - \text{Credit}_j & \text{if } \text{Normal Balance is Debit (Asset, Expense)} \\
\text{Credit}_j - \text{Debit}_j & \text{if } \text{Normal Balance is Credit (Liability, Equity, Revenue)}
\end{cases}$$

Given opening balance $B_{\text{open}}$ at date $T_{\text{start}}$, the running balance $B_k$ after transaction $k$ is:

$$B_k = B_{\text{open}} + \sum_{j=1}^{k} \Delta_j$$

Closing balance $B_{\text{close}}$ at date $T_{\text{end}}$ is $B_m$ where $m$ is the final posted transaction on or before $T_{\text{end}}$.

---

## 3. Financial Statement Construction & Reconciliation

### 3.1 Trial Balance
Aggregates all posted transactions across active accounts up to reporting date $T_{\text{as\_of}}$. For each account:
- $\text{Total Debits} = \sum \text{Debit}$
- $\text{Total Credits} = \sum \text{Credit}$
- Net balance placed on its normal side (or contra side if inverted).

**Equilibrium Proof**:

$$\sum \text{Trial Balance Debits} \equiv \sum \text{Trial Balance Credits}$$

### 3.2 Income Statement (Statement of Profit & Loss)
Evaluates flow of economic benefits over period $[T_{\text{start}}, T_{\text{end}}]$:

$$\text{Gross Profit} = \text{Total Operating Revenue} - \text{Cost of Goods Sold (COGS)}$$

$$\text{Net Income} = \text{Total Operating Revenue} - \text{Total Expenses (COGS + Operating Expenses)}$$

### 3.3 Balance Sheet (Statement of Financial Position)
Evaluates point-in-time snapshot as of date $T_{\text{as\_of}}$:

$$\text{Assets} = \text{Liabilities} + \text{Stockholders' Equity}$$

#### The Unclosed Earnings Reconciliation Engine
In a continuous accounting system without manual closing entries, nominal accounts (Revenue & Expense) retain periodic balances. FinSight Pro automatically closes these nominal earnings into Retained Earnings without creating artificial journal entries:

$$\text{Total Equity} = \text{Stated Equity Accounts} + \text{Prior Unclosed Earnings} + \text{Current Period Earnings}$$

Where:
- $\text{Prior Unclosed Earnings} = \sum_{t < T_{\text{fiscal\_start}}} (\text{Revenue}_t - \text{Expense}_t)$
- $\text{Current Period Earnings} = \sum_{T_{\text{fiscal\_start}} \le t \le T_{\text{as\_of}}} (\text{Revenue}_t - \text{Expense}_t)$

This ensures the Balance Sheet is mathematically balanced to $0.0000$ difference at all times.

---

## 4. Quantitative Financial Ratio Formulas

FinSight Pro implements 13 standard ratios using arbitrary-precision `Decimal` arithmetic. Zero-denominator cases are trapped safely and return status `UNAVAILABLE` with an explanatory message:

### 4.1 Liquidity Ratios
1. **Current Ratio**:
   $$\text{Current Ratio} = \frac{\text{Current Assets}}{\text{Current Liabilities}}$$
2. **Quick Ratio (Acid-Test)**:
   $$\text{Quick Ratio} = \frac{\text{Current Assets} - \text{Inventory}}{\text{Current Liabilities}}$$
3. **Cash Ratio**:
   $$\text{Cash Ratio} = \frac{\text{Cash \& Cash Equivalents}}{\text{Current Liabilities}}$$

### 4.2 Profitability Ratios
4. **Net Profit Margin**:
   $$\text{Net Margin} = \left(\frac{\text{Net Income}}{\text{Total Revenue}}\right) \times 100\%$$
5. **Gross Profit Margin**:
   $$\text{Gross Margin} = \left(\frac{\text{Revenue} - \text{COGS}}{\text{Revenue}}\right) \times 100\%$$
6. **Return on Assets (ROA)**:
   $$\text{ROA} = \left(\frac{\text{Net Income}}{\text{Average Total Assets}}\right) \times 100\%$$
7. **Return on Equity (ROE)**:
   $$\text{ROE} = \left(\frac{\text{Net Income}}{\text{Average Total Equity}}\right) \times 100\%$$

### 4.3 Solvency & Leverage Ratios
8. **Debt-to-Equity Ratio**:
   $$\text{Debt-to-Equity} = \frac{\text{Total Liabilities}}{\text{Total Stockholders' Equity}}$$
   *(Flagged with a `WARNING` status if Equity is negative due to accumulated deficit).*
9. **Debt Ratio**:
   $$\text{Debt Ratio} = \left(\frac{\text{Total Liabilities}}{\text{Total Assets}}\right) \times 100\%$$
10. **Equity Ratio**:
    $$\text{Equity Ratio} = \left(\frac{\text{Total Stockholders' Equity}}{\text{Total Assets}}\right) \times 100\%$$

### 4.4 Efficiency Ratios
11. **Asset Turnover**:
    $$\text{Asset Turnover} = \frac{\text{Total Revenue}}{\text{Average Total Assets}}$$
12. **Receivables Turnover**:
    $$\text{Receivables Turnover} = \frac{\text{Total Revenue}}{\text{Average Accounts Receivable}}$$
13. **Inventory Turnover**:
    $$\text{Inventory Turnover} = \frac{\text{Cost of Goods Sold}}{\text{Average Inventory}}$$

