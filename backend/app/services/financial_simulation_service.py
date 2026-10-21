"""
FinSight Pro — Financial Digital Twin & What-If Simulation Engine
Deterministic, read-only simulation engine modeling business transactions
and evaluating hypothetical balance sheet, income statement, and ratio impacts.
Zero persistence to actual General Journal or General Ledger tables.
"""
import uuid
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional, Any, Tuple
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.account import Account, AccountType
from app.models.audit import SimulationScenario
from app.services import report_service, financial_analysis_service


def _find_fallback_account(
    accounts: List[Account],
    acct_type: AccountType,
    keywords: List[str]
) -> Optional[Account]:
    """Finds an active postable account matching keywords or first of that type."""
    matching = [
        a for a in accounts
        if a.is_postable and a.type == acct_type and any(k in a.name.lower() or k in a.code.lower() for k in keywords)
    ]
    if matching:
        return matching[0]
    fallback = [a for a in accounts if a.is_postable and a.type == acct_type]
    return fallback[0] if fallback else None


def run_digital_twin_simulation(
    db: Session,
    company: Company,
    scenario_type: str,
    scenario_name: str,
    amount: Decimal,
    reporting_date: Optional[date] = None,
    debit_account_code: Optional[str] = None,
    credit_account_code: Optional[str] = None,
    notes: Optional[str] = None,
    save_scenario: bool = False,
) -> Dict[str, Any]:
    """
    Executes a deterministic What-If business simulation.
    Creates transient in-memory hypothetical double-entry lines, applies deltas to
    baseline statements, validates the accounting equation, and returns comparative metrics.
    """
    if amount <= Decimal("0.0000"):
        raise ValueError("Simulation amount must be greater than zero.")

    sim_date = reporting_date or date.today()

    # 1. Fetch all accounts for account resolution
    all_accounts = db.execute(
        select(Account).where(Account.company_id == company.id, Account.is_active.is_(True))
    ).scalars().all()
    acct_by_code = {a.code: a for a in all_accounts if a.is_postable}

    # 2. Resolve debit and credit accounts based on scenario type
    cash_acct = _find_fallback_account(all_accounts, AccountType.ASSET, ["cash", "bank", "checking", "1010", "1020"])
    equip_acct = _find_fallback_account(all_accounts, AccountType.ASSET, ["equipment", "computer", "furniture", "fixed", "1510", "1520"])
    ap_acct = _find_fallback_account(all_accounts, AccountType.LIABILITY, ["payable", "creditor", "vendor", "2010"])
    ar_acct = _find_fallback_account(all_accounts, AccountType.ASSET, ["receivable", "debtor", "client", "1100"])
    equity_acct = _find_fallback_account(all_accounts, AccountType.EQUITY, ["capital", "owner", "common", "3010"])
    loan_acct = _find_fallback_account(all_accounts, AccountType.LIABILITY, ["loan", "borrowing", "note", "financing", "2510"])
    exp_acct = _find_fallback_account(all_accounts, AccountType.EXPENSE, ["marketing", "office", "utilities", "supplies", "6010", "6040"])
    rev_acct = _find_fallback_account(all_accounts, AccountType.REVENUE, ["sales", "service", "subscription", "4010"])

    dr_account: Optional[Account] = None
    cr_account: Optional[Account] = None
    assumptions: List[str] = []
    explanation: str = ""

    # Override with user specified codes if provided
    if debit_account_code and debit_account_code in acct_by_code:
        dr_account = acct_by_code[debit_account_code]
    if credit_account_code and credit_account_code in acct_by_code:
        cr_account = acct_by_code[credit_account_code]

    st = scenario_type.upper()

    if st == "CASH_EQUIPMENT_PURCHASE":
        dr_account = dr_account or equip_acct or cash_acct
        cr_account = cr_account or cash_acct
        assumptions.append("Asset capitalized at historic purchase cost; zero initial impact on income before depreciation.")
        assumptions.append("Cash balance decreases by exact purchase amount.")
        explanation = f"Purchasing equipment for {company.currency} {amount:,.2f} with cash transfers liquidity from liquid assets to fixed assets. Total assets remain constant."

    elif st == "CREDIT_EQUIPMENT_PURCHASE":
        dr_account = dr_account or equip_acct or cash_acct
        cr_account = cr_account or ap_acct
        assumptions.append("Asset capitalized on balance sheet; vendor trade liability recognized simultaneously.")
        explanation = f"Purchasing equipment on credit increases total assets and accounts payable by {company.currency} {amount:,.2f}."

    elif st == "CAPITAL_INJECTION":
        dr_account = dr_account or cash_acct
        cr_account = cr_account or equity_acct
        assumptions.append("Equity contribution from shareholders increases cash with no debt obligation.")
        explanation = f"Injecting {company.currency} {amount:,.2f} owner equity increases cash reserves and total stockholders' equity."

    elif st == "LOAN_FINANCING":
        dr_account = dr_account or cash_acct
        cr_account = cr_account or loan_acct or ap_acct
        assumptions.append("Full loan principal deposited in operating cash account; interest accruals start in subsequent periods.")
        explanation = f"Securing bank financing increases cash and long-term liabilities by {company.currency} {amount:,.2f}."

    elif st == "LOAN_REPAYMENT":
        dr_account = dr_account or loan_acct or ap_acct
        cr_account = cr_account or cash_acct
        assumptions.append("Principal repayment reduces debt liability and liquid cash.")
        explanation = f"Repaying {company.currency} {amount:,.2f} principal reduces bank liabilities and cash reserves equally."

    elif st == "EXPENSE_INCREASE":
        dr_account = dr_account or exp_acct
        cr_account = cr_account or cash_acct
        assumptions.append("Immediate operational disbursement recognized in current reporting period.")
        explanation = f"Incurring an additional {company.currency} {amount:,.2f} expense reduces net profit and liquid cash."

    elif st == "EXPENSE_REDUCTION":
        dr_account = dr_account or cash_acct
        cr_account = cr_account or exp_acct
        assumptions.append("Represents periodic expense savings retained as operating liquidity.")
        explanation = f"Reducing operating expenses by {company.currency} {amount:,.2f} preserves cash and increases net profit."

    elif st == "REVENUE_INCREASE":
        dr_account = dr_account or cash_acct
        cr_account = cr_account or rev_acct
        assumptions.append("Revenue recognized under accrual standard as collected or billed.")
        explanation = f"Generating {company.currency} {amount:,.2f} incremental revenue increases profit and liquid assets."

    elif st == "REVENUE_DECREASE":
        dr_account = dr_account or rev_acct
        cr_account = dr_account or cash_acct
        assumptions.append("Represents loss of sales turnover or contract cancellation.")
        explanation = f"A reduction of {company.currency} {amount:,.2f} in revenue reduces net income and cash flow."

    elif st == "RECEIVABLE_COLLECTION":
        dr_account = dr_account or cash_acct
        cr_account = cr_account or ar_acct
        assumptions.append("Customer invoice settled in cash; accounts receivable cleared with no profit impact.")
        explanation = f"Collecting {company.currency} {amount:,.2f} of receivables converts customer claims into liquid cash with no change to total assets."

    else:  # CUSTOM
        if not dr_account or not cr_account:
            dr_account = dr_account or cash_acct
            cr_account = cr_account or equity_acct
        explanation = f"Custom scenario modeling double-entry posting of {company.currency} {amount:,.2f}."
        assumptions.append("Custom user-specified double-entry posting applied in-memory.")

    if not dr_account or not cr_account:
        raise ValueError("Could not resolve valid debit and credit accounts for this simulation scenario.")

    # 3. Create hypothetical journal lines
    hypo_lines = [
        {
            "account_code": dr_account.code,
            "account_name": dr_account.name,
            "account_type": dr_account.type.value,
            "debit": amount,
            "credit": Decimal("0.0000"),
            "description": f"Hypothetical Debit: {scenario_name}",
        },
        {
            "account_code": cr_account.code,
            "account_name": cr_account.name,
            "account_type": cr_account.type.value,
            "debit": Decimal("0.0000"),
            "credit": amount,
            "description": f"Hypothetical Credit: {scenario_name}",
        },
    ]

    # 4. Fetch baseline statements
    base_bs = report_service.get_balance_sheet(db, company, as_of_date=sim_date)
    base_is = report_service.get_income_statement(
        db, company,
        start_date=date(sim_date.year, 1, 1),
        end_date=sim_date,
    )
    base_ratios_report = financial_analysis_service.get_financial_ratios(db, company, as_of_date=sim_date)

    # 5. Compute statement deltas
    delta_asset = Decimal("0.0000")
    delta_liab = Decimal("0.0000")
    delta_equity = Decimal("0.0000")
    delta_rev = Decimal("0.0000")
    delta_exp = Decimal("0.0000")
    delta_cash = Decimal("0.0000")

    def _apply_effect(acct: Account, is_debit: bool, amt: Decimal):
        nonlocal delta_asset, delta_liab, delta_equity, delta_rev, delta_exp, delta_cash
        sign = Decimal("1") if is_debit else Decimal("-1")

        is_cash = any(k in acct.name.lower() for k in ["cash", "bank", "checking", "petty"])
        if is_cash:
            delta_cash += (amt * sign)

        if acct.type == AccountType.ASSET:
            delta_asset += (amt * sign)
        elif acct.type == AccountType.LIABILITY:
            delta_liab += (amt * (-sign))
        elif acct.type == AccountType.EQUITY:
            delta_equity += (amt * (-sign))
        elif acct.type == AccountType.REVENUE:
            delta_rev += (amt * (-sign))
        elif acct.type == AccountType.EXPENSE:
            delta_exp += (amt * sign)

    _apply_effect(dr_account, True, amount)
    _apply_effect(cr_account, False, amount)

    delta_net_income = delta_rev - delta_exp

    # Baseline numbers
    b_assets = Decimal(str(base_bs.total_assets))
    b_liab = Decimal(str(base_bs.total_liabilities))
    b_equity = Decimal(str(base_bs.total_equity))
    b_rev = Decimal(str(base_is.total_revenue))
    b_exp = Decimal(str(base_is.total_expenses))
    b_ni = Decimal(str(base_is.net_income))
    b_cash = Decimal(str(base_bs.current_assets.total))  # approximate current assets / liquid

    # Simulated numbers
    s_assets = b_assets + delta_asset
    s_liab = b_liab + delta_liab
    s_equity = b_equity + delta_equity + delta_net_income
    s_rev = b_rev + delta_rev
    s_exp = b_exp + delta_exp
    s_ni = b_ni + delta_net_income
    s_cash = b_cash + delta_cash

    # 6. Validate Accounting Equation: Assets == Liabilities + Equity
    diff_equation = abs(s_assets - (s_liab + s_equity))
    equation_holds = diff_equation < Decimal("0.01")
    reconciliation_msg = (
        "Accounting Equation holds: Assets = Liabilities + Equity"
        if equation_holds
        else f"Discrepancy detected in simulation math: {diff_equation}."
    )

    def _metric(name: str, base: Decimal, sim: Decimal, diff: Decimal) -> Dict[str, Any]:
        pct = None
        if base != 0:
            pct = ((diff / abs(base)) * Decimal("100")).quantize(Decimal("0.01"))
        direction = "POSITIVE" if diff > 0 else ("NEGATIVE" if diff < 0 else "NEUTRAL")
        return {
            "metric_name": name,
            "baseline_value": base,
            "simulated_value": sim,
            "difference": diff,
            "percentage_change": pct,
            "impact_direction": direction,
        }

    # 7. Recalculate key ratios
    # Baseline Current Ratio
    curr_assets_sim = Decimal(str(base_bs.current_assets.total)) + (delta_asset if dr_account.type == AccountType.ASSET and "1" in dr_account.code[:2] else Decimal("0"))
    curr_liab_sim = Decimal(str(base_bs.current_liabilities.total)) + (delta_liab if cr_account.type == AccountType.LIABILITY and "2" in cr_account.code[:2] else Decimal("0"))

    def _calc_ratio(num: Decimal, denom: Decimal) -> Optional[Decimal]:
        if denom == 0:
            return None
        return (num / denom).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # Baseline ratio items from service
    all_baseline_ratios = {}
    for cat in base_ratios_report.categories:
        for r in cat.ratios:
            all_baseline_ratios[r.id] = Decimal(str(r.value)) if r.value is not None else None

    b_cr = all_baseline_ratios.get("current_ratio")
    b_de = all_baseline_ratios.get("debt_to_equity")
    b_npm = all_baseline_ratios.get("net_profit_margin")

    s_cr = _calc_ratio(curr_assets_sim, curr_liab_sim)
    s_de = _calc_ratio(s_liab, s_equity)
    s_npm = _calc_ratio(s_ni * Decimal("100"), s_rev) if s_rev > 0 else None

    ratios_comparison = [
        {
            "ratio_id": "current_ratio",
            "ratio_name": "Current Ratio",
            "category": "LIQUIDITY",
            "unit": "x",
            "baseline_value": b_cr,
            "simulated_value": s_cr,
            "difference": (s_cr - b_cr) if (s_cr is not None and b_cr is not None) else None,
            "status": "AVAILABLE" if s_cr is not None else "UNAVAILABLE",
        },
        {
            "ratio_id": "debt_to_equity",
            "ratio_name": "Debt to Equity Ratio",
            "category": "SOLVENCY",
            "unit": "x",
            "baseline_value": b_de,
            "simulated_value": s_de,
            "difference": (s_de - b_de) if (s_de is not None and b_de is not None) else None,
            "status": "AVAILABLE" if s_de is not None else "UNAVAILABLE",
        },
        {
            "ratio_id": "net_profit_margin",
            "ratio_name": "Net Profit Margin",
            "category": "PROFITABILITY",
            "unit": "%",
            "baseline_value": b_npm,
            "simulated_value": s_npm,
            "difference": (s_npm - b_npm) if (s_npm is not None and b_npm is not None) else None,
            "status": "AVAILABLE" if s_npm is not None else "UNAVAILABLE",
        },
    ]

    # 8. Optional persistence in separate simulation table
    saved_scenario_id = None
    if save_scenario:
        scenario_record = SimulationScenario(
            company_id=company.id,
            scenario_name=scenario_name,
            scenario_type=scenario_type,
            reporting_date=sim_date,
            input_parameters={
                "amount": str(amount),
                "debit_account": dr_account.code,
                "credit_account": cr_account.code,
                "notes": notes,
            },
            result_summary={
                "net_income_delta": str(delta_net_income),
                "assets_delta": str(delta_asset),
                "liabilities_delta": str(delta_liab),
                "equity_delta": str(delta_equity + delta_net_income),
            },
            is_saved=True,
        )
        db.add(scenario_record)
        db.commit()
        db.refresh(scenario_record)
        saved_scenario_id = scenario_record.id

    return {
        "scenario_name": scenario_name,
        "scenario_type": scenario_type,
        "reporting_date": sim_date,
        "currency": company.currency,
        "scenario_amount": amount,
        "hypothetical_journal_lines": hypo_lines,
        "is_balanced": True,
        "cash_delta": _metric("Cash / Bank Position", b_cash, s_cash, delta_cash),
        "total_assets": _metric("Total Assets", b_assets, s_assets, delta_asset),
        "total_liabilities": _metric("Total Liabilities", b_liab, s_liab, delta_liab),
        "total_equity": _metric("Total Equity", b_equity, s_equity, (delta_equity + delta_net_income)),
        "net_income": _metric("Net Income", b_ni, s_ni, delta_net_income),
        "total_revenue": _metric("Total Revenue", b_rev, s_rev, delta_rev),
        "total_expenses": _metric("Total Expenses", b_exp, s_exp, delta_exp),
        "ratios": ratios_comparison,
        "accounting_equation_holds": equation_holds,
        "reconciliation_message": reconciliation_msg,
        "explanation": explanation,
        "assumptions": assumptions,
        "disclaimer": "This is a deterministic, read-only simulation. General Ledger records have not been committed or modified.",
        "scenario_id": saved_scenario_id,
    }


def list_saved_scenarios(db: Session, company_id: uuid.UUID) -> List[Dict[str, Any]]:
    """List all saved simulation scenarios for this company."""
    scenarios = db.execute(
        select(SimulationScenario)
        .where(SimulationScenario.company_id == company_id)
        .order_by(SimulationScenario.created_at.desc())
    ).scalars().all()

    return [
        {
            "id": s.id,
            "scenario_name": s.scenario_name,
            "scenario_type": s.scenario_type,
            "reporting_date": s.reporting_date,
            "input_parameters": s.input_parameters,
            "result_summary": s.result_summary,
            "created_at": s.created_at,
        }
        for s in scenarios
    ]

