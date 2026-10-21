import uuid
from datetime import date, datetime, timezone, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.account import AccountType
from app.schemas.financial_analysis import (
    RatioItem,
    RatioCategorySummary,
    FinancialRatioReport,
    HealthIndicator,
    PeriodComparisonItem,
    PeriodComparisonReport,
    TrendPoint,
    FinancialTrendsReport,
    FinancialAnalysisKPIs,
    FinancialAnalysisSummaryReport,
)
from app.services import report_service


def _safe_divide(num: Decimal, denom: Decimal, decimals: int = 4) -> Optional[Decimal]:
    """Safe Decimal division avoiding ZeroDivisionError, returning quantized Decimal."""
    if denom == 0:
        return None
    val = (num / denom).quantize(Decimal("1." + "0" * decimals), rounding=ROUND_HALF_UP)
    return val


def _format_ratio_val(val: Optional[Decimal], unit: str) -> str:
    """Format ratio value cleanly."""
    if val is None:
        return "N/A"
    if unit == "%":
        return f"{val:,.2f}%"
    return f"{val:,.2f}x"


def get_financial_ratios(
    db: Session,
    company: Company,
    as_of_date: Optional[date] = None,
    period_start: Optional[date] = None,
    period_end: Optional[date] = None,
) -> FinancialRatioReport:
    """
    Computes professional liquidity, profitability, solvency, and efficiency ratios.
    Safe division, zero-denominator handling, and transparent disclosures.
    """
    if period_end is None:
        period_end = as_of_date or date.today()
    if period_start is None:
        period_start = report_service._get_fiscal_year_start(period_end, company.fiscal_year_start_month)

    # 1. Fetch ending Balance Sheet and period Income Statement
    end_bs = report_service.get_balance_sheet(db, company, as_of_date=period_end)
    beg_bs = report_service.get_balance_sheet(db, company, as_of_date=period_start)
    pnl = report_service.get_income_statement(db, company, start_date=period_start, end_date=period_end)

    # Balance Sheet values
    cur_assets = end_bs.current_assets.total
    cur_liab = end_bs.current_liabilities.total
    tot_assets = end_bs.total_assets
    tot_liab = end_bs.total_liabilities
    tot_equity = end_bs.total_equity

    # Find Cash & Cash Equivalents and Receivables from current asset items
    cash_equiv = Decimal("0.0000")
    receivables = Decimal("0.0000")
    inventory = Decimal("0.0000")

    for item in end_bs.current_assets.items:
        c_low = item.account_code.lower()
        n_low = item.account_name.lower()
        if "inventory" in n_low or c_low.startswith("13") or c_low.startswith("12"):
            inventory += item.balance
        elif "receivable" in n_low or c_low.startswith("11") or "debtor" in n_low:
            receivables += item.balance
        elif "cash" in n_low or "bank" in n_low or c_low.startswith("10"):
            cash_equiv += item.balance

    # P&L values
    revenue = pnl.total_revenue
    cogs = pnl.cogs.total if pnl.cogs else None
    gross_profit = pnl.gross_profit
    net_income = pnl.net_income

    # Averages
    avg_assets = (beg_bs.total_assets + tot_assets) / Decimal("2.0")
    avg_equity = (beg_bs.total_equity + tot_equity) / Decimal("2.0")

    ratios: List[RatioItem] = []

    # =========================================================================
    # A. LIQUIDITY RATIOS
    # =========================================================================
    # 1. Current Ratio
    cr_val = _safe_divide(cur_assets, cur_liab, 2)
    cr_status = "AVAILABLE" if cr_val is not None else "UNAVAILABLE"
    cr_expl = (
        f"Measures ability to cover short-term obligations ($ {cur_assets:,.2f} Current Assets vs $ {cur_liab:,.2f} Current Liabilities)."
        if cr_val is not None
        else "Unavailable: Current Liabilities are $0.00 or unrecorded."
    )
    cr_label = "Healthy" if (cr_val and cr_val >= Decimal("1.5")) else ("Watch" if (cr_val and cr_val >= Decimal("1.0")) else ("Critical" if cr_val else "N/A"))
    ratios.append(
        RatioItem(
            id="current_ratio",
            name="Current Ratio",
            category="LIQUIDITY",
            value=cr_val,
            formatted_value=_format_ratio_val(cr_val, "x"),
            unit="x",
            formula="Current Assets / Current Liabilities",
            status=cr_status,
            status_label=cr_label,
            explanation=cr_expl,
        )
    )

    # 2. Quick Ratio (Acid-Test)
    quick_assets = cur_assets - inventory
    qr_val = _safe_divide(quick_assets, cur_liab, 2)
    qr_status = "AVAILABLE" if qr_val is not None else "UNAVAILABLE"
    qr_expl = (
        f"Strict liquidity excluding inventory ($ {quick_assets:,.2f} Liquid Assets vs $ {cur_liab:,.2f} Current Liabilities)."
        if qr_val is not None
        else "Unavailable: Current Liabilities are $0.00 or unrecorded."
    )
    qr_label = "Healthy" if (qr_val and qr_val >= Decimal("1.0")) else ("Watch" if qr_val else "N/A")
    ratios.append(
        RatioItem(
            id="quick_ratio",
            name="Quick Ratio (Acid-Test)",
            category="LIQUIDITY",
            value=qr_val,
            formatted_value=_format_ratio_val(qr_val, "x"),
            unit="x",
            formula="(Current Assets - Inventory) / Current Liabilities",
            status=qr_status,
            status_label=qr_label,
            explanation=qr_expl,
        )
    )

    # 3. Cash Ratio
    cash_val = _safe_divide(cash_equiv, cur_liab, 2)
    cash_status = "AVAILABLE" if cash_val is not None else "UNAVAILABLE"
    cash_expl = (
        f"Instant liquidity from cash & bank reserves ($ {cash_equiv:,.2f} Cash vs $ {cur_liab:,.2f} Current Liabilities)."
        if cash_val is not None
        else "Unavailable: Current Liabilities are $0.00."
    )
    cash_label = "Healthy" if (cash_val and cash_val >= Decimal("0.5")) else ("Watch" if cash_val else "N/A")
    ratios.append(
        RatioItem(
            id="cash_ratio",
            name="Cash Ratio",
            category="LIQUIDITY",
            value=cash_val,
            formatted_value=_format_ratio_val(cash_val, "x"),
            unit="x",
            formula="Cash and Cash Equivalents / Current Liabilities",
            status=cash_status,
            status_label=cash_label,
            explanation=cash_expl,
        )
    )

    # =========================================================================
    # B. PROFITABILITY RATIOS
    # =========================================================================
    # 4. Net Profit Margin
    npm_raw = _safe_divide(net_income * Decimal("100"), revenue, 2)
    npm_status = "AVAILABLE" if npm_raw is not None else "UNAVAILABLE"
    npm_expl = (
        f"Percentage of revenue retained as profit ($ {net_income:,.2f} Net Income / $ {revenue:,.2f} Revenue)."
        if npm_raw is not None
        else "Unavailable: Net Revenue is $0.00 for the period."
    )
    npm_label = "Healthy" if (npm_raw and npm_raw > 0) else ("Critical" if (npm_raw and npm_raw < 0) else "N/A")
    ratios.append(
        RatioItem(
            id="net_profit_margin",
            name="Net Profit Margin",
            category="PROFITABILITY",
            value=npm_raw,
            formatted_value=_format_ratio_val(npm_raw, "%"),
            unit="%",
            formula="(Net Income / Net Revenue) * 100",
            status=npm_status,
            status_label=npm_label,
            explanation=npm_expl,
        )
    )

    # 5. Gross Profit Margin
    gpm_raw = None
    gpm_status = "UNAVAILABLE"
    gpm_expl = "Unavailable: COGS accounts are not separately classified in Chart of Accounts."
    if gross_profit is not None and revenue > 0:
        gpm_raw = _safe_divide(gross_profit * Decimal("100"), revenue, 2)
        gpm_status = "AVAILABLE"
        gpm_expl = f"Gross margin after direct costs ($ {gross_profit:,.2f} Gross Profit / $ {revenue:,.2f} Revenue)."
    elif revenue <= 0:
        gpm_expl = "Unavailable: Net Revenue is $0.00 for the period."

    gpm_label = "Healthy" if (gpm_raw and gpm_raw >= Decimal("40.0")) else ("Watch" if gpm_raw else "N/A")
    ratios.append(
        RatioItem(
            id="gross_profit_margin",
            name="Gross Profit Margin",
            category="PROFITABILITY",
            value=gpm_raw,
            formatted_value=_format_ratio_val(gpm_raw, "%"),
            unit="%",
            formula="(Gross Profit / Net Revenue) * 100",
            status=gpm_status,
            status_label=gpm_label,
            explanation=gpm_expl,
        )
    )

    # 6. Return on Assets (ROA)
    roa_raw = _safe_divide(net_income * Decimal("100"), avg_assets, 2) if avg_assets > 0 else None
    roa_status = "AVAILABLE" if roa_raw is not None else "UNAVAILABLE"
    roa_expl = (
        f"Earnings generated per dollar of average assets ($ {net_income:,.2f} Net Income / $ {avg_assets:,.2f} Avg Assets)."
        if roa_raw is not None
        else "Unavailable: Average Total Assets are zero or negative."
    )
    roa_label = "Healthy" if (roa_raw and roa_raw > 0) else ("Critical" if (roa_raw and roa_raw < 0) else "N/A")
    ratios.append(
        RatioItem(
            id="return_on_assets",
            name="Return on Assets (ROA)",
            category="PROFITABILITY",
            value=roa_raw,
            formatted_value=_format_ratio_val(roa_raw, "%"),
            unit="%",
            formula="(Net Income / Average Total Assets) * 100",
            status=roa_status,
            status_label=roa_label,
            explanation=roa_expl,
        )
    )

    # 7. Return on Equity (ROE)
    roe_raw = None
    roe_status = "UNAVAILABLE"
    roe_label = "N/A"
    if avg_equity > 0:
        roe_raw = _safe_divide(net_income * Decimal("100"), avg_equity, 2)
        roe_status = "AVAILABLE"
        roe_label = "Healthy" if (roe_raw and roe_raw > 0) else "Critical"
        roe_expl = f"Return on shareholders' capital ($ {net_income:,.2f} Net Income / $ {avg_equity:,.2f} Avg Equity)."
    elif avg_equity < 0:
        roe_status = "WARNING"
        roe_label = "Critical"
        roe_expl = f"Warning: Average Equity is negative ($ {avg_equity:,.2f}) due to accumulated losses. Standard ROE inapplicable."
    else:
        roe_expl = "Unavailable: Average Equity is zero."

    ratios.append(
        RatioItem(
            id="return_on_equity",
            name="Return on Equity (ROE)",
            category="PROFITABILITY",
            value=roe_raw,
            formatted_value=_format_ratio_val(roe_raw, "%"),
            unit="%",
            formula="(Net Income / Average Total Equity) * 100",
            status=roe_status,
            status_label=roe_label,
            explanation=roe_expl,
        )
    )

    # =========================================================================
    # C. SOLVENCY RATIOS
    # =========================================================================
    # 8. Debt-to-Equity
    de_val = None
    de_status = "UNAVAILABLE"
    de_label = "N/A"
    if tot_equity > 0:
        de_val = _safe_divide(tot_liab, tot_equity, 2)
        de_status = "AVAILABLE"
        de_label = "Healthy" if (de_val and de_val <= Decimal("1.5")) else ("Watch" if (de_val and de_val <= Decimal("3.0")) else "Critical")
        de_expl = f"Proportion of debt financing relative to equity ($ {tot_liab:,.2f} Liabilities / $ {tot_equity:,.2f} Equity)."
    elif tot_equity < 0:
        de_status = "WARNING"
        de_label = "Critical"
        de_expl = f"Warning: Stockholders' Equity is negative ($ {tot_equity:,.2f}). Leverage cannot be meaningfully interpreted."
    else:
        de_expl = "Unavailable: Stockholders' Equity is zero."

    ratios.append(
        RatioItem(
            id="debt_to_equity",
            name="Debt-to-Equity Ratio",
            category="SOLVENCY",
            value=de_val,
            formatted_value=_format_ratio_val(de_val, "x"),
            unit="x",
            formula="Total Liabilities / Total Equity",
            status=de_status,
            status_label=de_label,
            explanation=de_expl,
        )
    )

    # 9. Debt Ratio
    dr_val = _safe_divide(tot_liab, tot_assets, 2) if tot_assets > 0 else None
    dr_status = "AVAILABLE" if dr_val is not None else "UNAVAILABLE"
    dr_expl = (
        f"Percentage of total assets financed by debt ($ {tot_liab:,.2f} Liabilities / $ {tot_assets:,.2f} Assets)."
        if dr_val is not None
        else "Unavailable: Total Assets are zero or negative."
    )
    dr_label = "Healthy" if (dr_val and dr_val <= Decimal("0.5")) else ("Watch" if (dr_val and dr_val <= Decimal("0.75")) else "Critical")
    ratios.append(
        RatioItem(
            id="debt_ratio",
            name="Debt Ratio",
            category="SOLVENCY",
            value=dr_val,
            formatted_value=_format_ratio_val(dr_val, "x"),
            unit="x",
            formula="Total Liabilities / Total Assets",
            status=dr_status,
            status_label=dr_label,
            explanation=dr_expl,
        )
    )

    # 10. Equity Ratio
    er_val = _safe_divide(tot_equity, tot_assets, 2) if tot_assets > 0 else None
    er_status = "AVAILABLE" if er_val is not None else "UNAVAILABLE"
    er_expl = (
        f"Percentage of total assets financed by owners' capital ($ {tot_equity:,.2f} Equity / $ {tot_assets:,.2f} Assets)."
        if er_val is not None
        else "Unavailable: Total Assets are zero or negative."
    )
    er_label = "Healthy" if (er_val and er_val >= Decimal("0.5")) else ("Watch" if (er_val and er_val >= Decimal("0.25")) else "Critical")
    ratios.append(
        RatioItem(
            id="equity_ratio",
            name="Equity Ratio",
            category="SOLVENCY",
            value=er_val,
            formatted_value=_format_ratio_val(er_val, "x"),
            unit="x",
            formula="Total Equity / Total Assets",
            status=er_status,
            status_label=er_label,
            explanation=er_expl,
        )
    )

    # =========================================================================
    # D. EFFICIENCY RATIOS
    # =========================================================================
    # 11. Asset Turnover
    at_val = _safe_divide(revenue, avg_assets, 2) if avg_assets > 0 else None
    at_status = "AVAILABLE" if at_val is not None else "UNAVAILABLE"
    at_expl = (
        f"Revenue generated per dollar of average assets ($ {revenue:,.2f} Revenue / $ {avg_assets:,.2f} Avg Assets)."
        if at_val is not None
        else "Unavailable: Average Total Assets are zero."
    )
    at_label = "Healthy" if (at_val and at_val >= Decimal("1.0")) else ("Watch" if at_val else "N/A")
    ratios.append(
        RatioItem(
            id="asset_turnover",
            name="Asset Turnover",
            category="EFFICIENCY",
            value=at_val,
            formatted_value=_format_ratio_val(at_val, "x"),
            unit="x",
            formula="Net Revenue / Average Total Assets",
            status=at_status,
            status_label=at_label,
            explanation=at_expl,
        )
    )

    # 12. Receivables Turnover
    rt_val = _safe_divide(revenue, receivables, 2) if (receivables > 0 and revenue > 0) else None
    rt_status = "AVAILABLE" if rt_val is not None else "UNAVAILABLE"
    rt_expl = (
        f"Speed of collections on receivables ($ {revenue:,.2f} Revenue / $ {receivables:,.2f} Receivables)."
        if rt_val is not None
        else "Unavailable: Accounts Receivable balance is $0.00 or unrecorded."
    )
    ratios.append(
        RatioItem(
            id="receivables_turnover",
            name="Receivables Turnover",
            category="EFFICIENCY",
            value=rt_val,
            formatted_value=_format_ratio_val(rt_val, "x"),
            unit="x",
            formula="Net Revenue / Accounts Receivable",
            status=rt_status,
            status_label="Healthy" if rt_val else "N/A",
            explanation=rt_expl,
        )
    )

    # 13. Inventory Turnover
    it_val = _safe_divide(cogs, inventory, 2) if (cogs and inventory > 0) else None
    it_status = "AVAILABLE" if it_val is not None else "UNAVAILABLE"
    it_expl = (
        f"Inventory turn velocity ($ {cogs:,.2f} COGS / $ {inventory:,.2f} Inventory)."
        if it_val is not None
        else "Unavailable: Inventory is not tracked or has zero balance (common for SaaS businesses)."
    )
    ratios.append(
        RatioItem(
            id="inventory_turnover",
            name="Inventory Turnover",
            category="EFFICIENCY",
            value=it_val,
            formatted_value=_format_ratio_val(it_val, "x"),
            unit="x",
            formula="Cost of Goods Sold / Average Inventory",
            status=it_status,
            status_label="N/A",
            explanation=it_expl,
        )
    )

    # Group into categories
    cat_map: Dict[str, Tuple[str, str]] = {
        "LIQUIDITY": ("Liquidity Ratios", "Measures the firm's capacity to meet short-term debt and obligations promptly."),
        "PROFITABILITY": ("Profitability Ratios", "Assesses management efficiency in converting sales into bottom-line profits."),
        "SOLVENCY": ("Solvency & Leverage Ratios", "Evaluates long-term financial viability and capital structure debt composition."),
        "EFFICIENCY": ("Asset Efficiency Ratios", "Measures operating efficiency in deploying assets to generate revenue."),
    }

    category_summaries: List[RatioCategorySummary] = []
    for cat_key, (title, desc) in cat_map.items():
        cat_ratios = [r for r in ratios if r.category == cat_key]
        category_summaries.append(
            RatioCategorySummary(
                category=cat_key,
                title=title,
                description=desc,
                ratios=cat_ratios,
            )
        )

    return FinancialRatioReport(
        company_id=company.id,
        company_name=company.name,
        currency=company.currency,
        as_of_date=period_end,
        period_start=period_start,
        period_end=period_end,
        categories=category_summaries,
        generated_at=datetime.now(timezone.utc),
    )


def get_period_comparison(
    db: Session,
    company: Company,
    current_start: date,
    current_end: date,
    previous_start: date,
    previous_end: date,
) -> PeriodComparisonReport:
    """
    Computes professional comparative analysis between two periods.
    Applies strict accounting conventions: Income Statement = flows; Balance Sheet = snapshots.
    """
    cur_pnl = report_service.get_income_statement(db, company, start_date=current_start, end_date=current_end)
    prev_pnl = report_service.get_income_statement(db, company, start_date=previous_start, end_date=previous_end)
    cur_bs = report_service.get_balance_sheet(db, company, as_of_date=current_end)
    prev_bs = report_service.get_balance_sheet(db, company, as_of_date=previous_end)

    def _make_item(metric_id: str, name: str, cat: str, cur_val: Decimal, prev_val: Decimal, higher_is_better: bool) -> PeriodComparisonItem:
        diff = cur_val - prev_val
        pct = None
        trend = "FLAT"
        if diff > 0:
            trend = "UP"
        elif diff < 0:
            trend = "DOWN"

        is_fav = None
        if diff != 0:
            is_fav = (diff > 0) if higher_is_better else (diff < 0)

        fmt_pct = "N/A"
        if prev_val != 0:
            pct = ((diff / abs(prev_val)) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            prefix = "+" if pct > 0 else ""
            fmt_pct = f"{prefix}{pct:,.1f}%"
        elif cur_val != 0:
            fmt_pct = "New"

        return PeriodComparisonItem(
            metric_id=metric_id,
            name=name,
            category=cat,
            current_value=cur_val,
            previous_value=prev_val,
            absolute_change=diff,
            percentage_change=pct,
            formatted_change=fmt_pct,
            trend=trend,
            is_favorable=is_fav,
        )

    items: List[PeriodComparisonItem] = [
        _make_item("total_revenue", "Operating Revenue", "INCOME_STATEMENT", cur_pnl.total_revenue, prev_pnl.total_revenue, True),
        _make_item("total_expenses", "Operating Expenses", "INCOME_STATEMENT", cur_pnl.total_expenses, prev_pnl.total_expenses, False),
        _make_item("net_income", "Net Income (Profit/Loss)", "INCOME_STATEMENT", cur_pnl.net_income, prev_pnl.net_income, True),
        _make_item("total_assets", "Total Assets", "BALANCE_SHEET", cur_bs.total_assets, prev_bs.total_assets, True),
        _make_item("total_liabilities", "Total Liabilities", "BALANCE_SHEET", cur_bs.total_liabilities, prev_bs.total_liabilities, False),
        _make_item("total_equity", "Stockholders' Equity", "BALANCE_SHEET", cur_bs.total_equity, prev_bs.total_equity, True),
    ]

    return PeriodComparisonReport(
        company_id=company.id,
        company_name=company.name,
        currency=company.currency,
        current_period_label=f"{current_start} to {current_end}",
        previous_period_label=f"{previous_start} to {previous_end}",
        items=items,
        generated_at=datetime.now(timezone.utc),
    )


def get_financial_trends(
    db: Session,
    company: Company,
    months: int = 6,
) -> FinancialTrendsReport:
    """
    Computes chronological monthly trend data points for financial performance charts.
    """
    today = date.today()
    points: List[TrendPoint] = []

    # Generate the last N full or partial calendar months
    for i in range(months - 1, -1, -1):
        # Calculate year and month offset
        year_offset = (today.month - 1 - i) // 12
        m = (today.month - 1 - i) % 12 + 1
        y = today.year + year_offset

        m_start = date(y, m, 1)
        # End of month
        if m == 12:
            m_end = date(y, 12, 31)
        else:
            m_end = date(y, m + 1, 1) - timedelta(days=1)

        # Do not project into the future
        if m_end > today:
            m_end = today

        pnl = report_service.get_income_statement(db, company, start_date=m_start, end_date=m_end)
        bs = report_service.get_balance_sheet(db, company, as_of_date=m_end)

        label = m_start.strftime("%b %Y")
        points.append(
            TrendPoint(
                date=m_end,
                label=label,
                revenue=pnl.total_revenue,
                expenses=pnl.total_expenses,
                net_income=pnl.net_income,
                assets=bs.total_assets,
                liabilities=bs.total_liabilities,
                equity=bs.total_equity,
            )
        )

    return FinancialTrendsReport(
        company_id=company.id,
        currency=company.currency,
        interval="monthly",
        points=points,
        generated_at=datetime.now(timezone.utc),
    )


def get_financial_analysis_summary(
    db: Session,
    company: Company,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> FinancialAnalysisSummaryReport:
    """
    Executive financial analysis summary incorporating KPIs, Rule-based Health Indicators,
    Ratio Analysis, Performance Trends, and Period Comparison.
    """
    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = report_service._get_fiscal_year_start(end_date, company.fiscal_year_start_month)

    # 1. Fetch statements
    pnl = report_service.get_income_statement(db, company, start_date=start_date, end_date=end_date)
    bs = report_service.get_balance_sheet(db, company, as_of_date=end_date)

    # 2. Compute margin
    profit_margin = None
    if pnl.total_revenue > 0:
        profit_margin = ((pnl.net_income / pnl.total_revenue) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    kpis = FinancialAnalysisKPIs(
        total_revenue=pnl.total_revenue,
        total_expenses=pnl.total_expenses,
        net_income=pnl.net_income,
        gross_profit=pnl.gross_profit,
        profit_margin=profit_margin,
        total_assets=bs.total_assets,
        total_liabilities=bs.total_liabilities,
        total_equity=bs.total_equity,
    )

    # 3. Ratios
    ratio_report = get_financial_ratios(db, company, as_of_date=end_date, period_start=start_date, period_end=end_date)
    flat_ratios: List[RatioItem] = []
    for cat in ratio_report.categories:
        flat_ratios.extend(cat.ratios)

    # Find key ratios for health indicators
    cr_item = next((r for r in flat_ratios if r.id == "current_ratio"), None)
    de_item = next((r for r in flat_ratios if r.id == "debt_to_equity"), None)

    # 4. Transparent Rule-Based Health Indicators (NO AI / Machine Learning)
    health: List[HealthIndicator] = []

    # Indicator 1: Net Profitability
    if pnl.total_revenue == 0 and pnl.total_expenses == 0:
        health.append(HealthIndicator(
            id="net_profitability",
            title="Operating Profitability",
            status="INSUFFICIENT_DATA",
            metric=f"{company.currency} 0.00",
            rule="Net Income > 0",
            description="No operating revenues or expenses recorded in this period.",
        ))
    elif pnl.net_income > 0:
        health.append(HealthIndicator(
            id="net_profitability",
            title="Operating Profitability",
            status="FAVORABLE",
            metric=f"{company.currency} {pnl.net_income:,.2f}",
            rule="Net Income > 0",
            description=f"Company generated net operating profit of {company.currency} {pnl.net_income:,.2f}.",
        ))
    else:
        health.append(HealthIndicator(
            id="net_profitability",
            title="Operating Profitability",
            status="UNFAVORABLE",
            metric=f"{company.currency} {pnl.net_income:,.2f}",
            rule="Net Income > 0",
            description=f"Company operated at a net loss of {company.currency} {abs(pnl.net_income):,.2f}.",
        ))

    # Indicator 2: Balance Sheet Solvency
    if bs.total_equity > 0:
        health.append(HealthIndicator(
            id="balance_sheet_solvency",
            title="Balance Sheet Solvency",
            status="FAVORABLE",
            metric=f"{company.currency} {bs.total_equity:,.2f}",
            rule="Total Equity > 0",
            description="Positive net worth with assets exceeding liabilities.",
        ))
    elif bs.total_equity < 0:
        health.append(HealthIndicator(
            id="balance_sheet_solvency",
            title="Balance Sheet Solvency",
            status="UNFAVORABLE",
            metric=f"{company.currency} {bs.total_equity:,.2f}",
            rule="Total Equity > 0",
            description=f"Negative net worth of {company.currency} {abs(bs.total_equity):,.2f}. Liabilities exceed total assets.",
        ))
    else:
        health.append(HealthIndicator(
            id="balance_sheet_solvency",
            title="Balance Sheet Solvency",
            status="CAUTION",
            metric=f"{company.currency} 0.00",
            rule="Total Equity > 0",
            description="Total Equity is exactly zero.",
        ))

    # Indicator 3: Short-Term Liquidity Buffer
    if cr_item and cr_item.value is not None:
        if cr_item.value >= Decimal("1.5"):
            h_stat = "FAVORABLE"
            h_desc = f"Strong short-term liquidity buffer with {cr_item.value:,.2f}x coverage over obligations."
        elif cr_item.value >= Decimal("1.0"):
            h_stat = "CAUTION"
            h_desc = f"Current ratio of {cr_item.value:,.2f}x meets obligations but provides limited reserve buffer."
        else:
            h_stat = "UNFAVORABLE"
            h_desc = f"Current liabilities exceed liquid assets (coverage {cr_item.value:,.2f}x)."
        health.append(HealthIndicator(
            id="short_term_liquidity",
            title="Liquidity Buffer",
            status=h_stat,
            metric=f"{cr_item.value:,.2f}x",
            rule="Current Ratio >= 1.5x",
            description=h_desc,
        ))
    else:
        health.append(HealthIndicator(
            id="short_term_liquidity",
            title="Liquidity Buffer",
            status="INSUFFICIENT_DATA",
            metric="N/A",
            rule="Current Ratio >= 1.5x",
            description="Current liabilities are zero or unrecorded; liquidity ratio not applicable.",
        ))

    # Indicator 4: Leverage & Financial Debt
    if de_item and de_item.value is not None:
        if de_item.value <= Decimal("1.5"):
            l_stat = "FAVORABLE"
            l_desc = f"Conservative leverage with debt at {de_item.value:,.2f}x of equity."
        elif de_item.value <= Decimal("3.0"):
            l_stat = "CAUTION"
            l_desc = f"Moderate leverage of {de_item.value:,.2f}x equity."
        else:
            l_stat = "UNFAVORABLE"
            l_desc = f"Elevated debt exposure at {de_item.value:,.2f}x equity."
        health.append(HealthIndicator(
            id="financial_leverage",
            title="Capital Structure Leverage",
            status=l_stat,
            metric=f"{de_item.value:,.2f}x",
            rule="Debt-to-Equity <= 1.5x",
            description=l_desc,
        ))
    elif bs.total_equity < 0:
        health.append(HealthIndicator(
            id="financial_leverage",
            title="Capital Structure Leverage",
            status="UNFAVORABLE",
            metric="Deficit",
            rule="Debt-to-Equity <= 1.5x",
            description="High risk: liabilities exist while equity is in a cumulative deficit position.",
        ))
    else:
        health.append(HealthIndicator(
            id="financial_leverage",
            title="Capital Structure Leverage",
            status="INSUFFICIENT_DATA",
            metric="N/A",
            rule="Debt-to-Equity <= 1.5x",
            description="No liabilities or equity structure to evaluate.",
        ))

    # 5. Trends (last 6 months)
    trends = get_financial_trends(db, company, months=6)

    # 6. Comparison (vs previous equal length period)
    period_days = (end_date - start_date).days + 1
    prev_end = start_date - timedelta(days=1)
    prev_start = prev_end - timedelta(days=period_days - 1)
    comparison_report = get_period_comparison(db, company, start_date, end_date, prev_start, prev_end)

    return FinancialAnalysisSummaryReport(
        company_id=company.id,
        company_name=company.name,
        currency=company.currency,
        period_start=start_date,
        period_end=end_date,
        as_of_date=end_date,
        kpis=kpis,
        health_indicators=health,
        ratios=flat_ratios,
        trends=trends.points,
        comparison=comparison_report.items,
        generated_at=datetime.now(timezone.utc),
    )

