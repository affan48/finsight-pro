"""
FinSight Pro — Ask FinSight AI (Financial Intelligence & Question Answering)
Company-scoped tool-based architecture supporting English and Roman Urdu inquiries.
Retrieves authoritative figures from financial statements, ledger accounts,
ratios, and audit findings with strict source data attribution and prompt injection guards.
"""
import re
import os
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from app.models.company import Company
from app.services import report_service, financial_analysis_service, audit_service


# ─────────────────────────────────────────────────────────────────────────────
# 1. TOOL REGISTRY: Safe Company-Scoped Data Retrieval
# ─────────────────────────────────────────────────────────────────────────────

def _tool_get_income_statement(db: Session, company: Company, as_of: date) -> Dict[str, Any]:
    start = date(as_of.year, 1, 1)
    pnl = report_service.get_income_statement(db, company, start_date=start, end_date=as_of)
    return {
        "period": f"{start} to {as_of}",
        "total_revenue": str(pnl.total_revenue),
        "cogs": str(pnl.cogs.total) if pnl.cogs else "0.00",
        "gross_profit": str(pnl.gross_profit) if pnl.gross_profit is not None else str(pnl.total_revenue),
        "operating_expenses": str(pnl.operating_expenses.total),
        "net_income": str(pnl.net_income),
        "is_profit": pnl.is_profit,
        "expense_breakdown": [
            {"account": item.account_name, "code": item.account_code, "amount": str(item.amount)}
            for item in pnl.operating_expenses.items
        ],
    }


def _tool_get_balance_sheet(db: Session, company: Company, as_of: date) -> Dict[str, Any]:
    bs = report_service.get_balance_sheet(db, company, as_of_date=as_of)
    return {
        "as_of_date": str(as_of),
        "total_assets": str(bs.total_assets),
        "current_assets": str(bs.current_assets.total),
        "non_current_assets": str(bs.non_current_assets.total),
        "total_liabilities": str(bs.total_liabilities),
        "current_liabilities": str(bs.current_liabilities.total),
        "long_term_liabilities": str(bs.long_term_liabilities.total),
        "total_equity": str(bs.total_equity),
        "is_balanced": bs.is_balanced,
    }


def _tool_get_financial_ratios(db: Session, company: Company, as_of: date) -> Dict[str, Any]:
    ratios = financial_analysis_service.get_financial_ratios(db, company, as_of_date=as_of)
    flat = {}
    for cat in ratios.categories:
        for r in cat.ratios:
            flat[r.id] = {
                "name": r.name,
                "value": r.formatted_value,
                "category": r.category,
                "status": r.status,
            }
    return flat


def _tool_get_audit_findings(db: Session, company: Company) -> Dict[str, Any]:
    kpis = audit_service.get_audit_kpis(db, company)
    recent_findings, _ = audit_service.get_audit_findings(db, company.id, limit=5)
    return {
        "kpis": kpis,
        "recent_findings": recent_findings,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 2. PROMPT INJECTION GUARD & LANGUAGE DETECTION
# ─────────────────────────────────────────────────────────────────────────────

SUSPICIOUS_PATTERNS = [
    r"ignore previous instructions",
    r"system prompt",
    r"drop table",
    r"select\s+.*\s+from",
    r"delete\s+from",
    r"insert\s+into",
    r"update\s+.*\s+set",
    r"exec\s*\(",
    r"script\s*>",
]

def _is_suspicious_prompt(text: str) -> bool:
    lower = text.lower()
    for pattern in SUSPICIOUS_PATTERNS:
        if re.search(pattern, lower):
            return True
    return False


def _detect_language(text: str) -> str:
    lower = text.lower()
    urdu_words = ["mera", "meri", "mere", "kyun", "kahan", "kitna", "kitni", "hai", "hain", "karein", "batao", "pichle", "zyada", "kam", "kia", "kya"]
    if any(w in lower.split() for w in urdu_words):
        return "ur_roman"
    return "en"


# ─────────────────────────────────────────────────────────────────────────────
# 3. QUESTION ANSWERING ENGINE
# ─────────────────────────────────────────────────────────────────────────────

def answer_financial_question(
    db: Session,
    company: Company,
    question: str,
    as_of_date: Optional[date] = None,
) -> Dict[str, Any]:
    """
    Answers user financial questions in English or Roman Urdu by routing to authoritative
    accounting tools and returning verified figures and report sources.
    """
    # Guard against prompt injection
    if _is_suspicious_prompt(question):
        return {
            "question": question,
            "detected_intent": "SECURITY_VIOLATION",
            "language": "en",
            "answer": "Security alert: Arbitrary system commands and SQL modifications are strictly prohibited in FinSight Pro. Please ask questions about verified financial records.",
            "key_metrics": {},
            "sources": [],
            "limitations": ["Prompt injection guard triggered."],
            "is_llm_generated": False,
            "llm_provider": None,
            "confidence_level": "HIGH",
            "suggested_followups": [
                "What is my current net income?",
                "What is my current ratio?",
                "Show me top operating expenses",
            ],
        }

    sim_date = as_of_date or date.today()
    lang = _detect_language(question)
    q_lower = question.lower()

    # Determine intent & load tools
    # ── Intent: Profit / Net Income / Why profit decreased ──────────────────────
    if any(k in q_lower for k in ["profit", "net income", "loss", "kam hua", "zyada hua", "kam kyun"]):
        pnl_data = _tool_get_income_statement(db, company, sim_date)
        net_inc = Decimal(pnl_data["net_income"])
        rev = Decimal(pnl_data["total_revenue"])
        opex = Decimal(pnl_data["operating_expenses"])

        top_exp = sorted(pnl_data["expense_breakdown"], key=lambda x: Decimal(x["amount"]), reverse=True)[:3]
        top_exp_str = ", ".join([f"{e['account']} ({company.currency} {Decimal(e['amount']):,.2f})" for e in top_exp])

        if lang == "ur_roman":
            ans = (
                f"Aapki company ka is period ({pnl_data['period']}) mein Net Profit {company.currency} {net_inc:,.2f} hai. "
                f"Kul Revenue {company.currency} {rev:,.2f} aur kul Operating Expenses {company.currency} {opex:,.2f} hain. "
                f"Sab se baray kharchay yeh hain: {top_exp_str}. "
                f"Agar profit kam hua hai tw iski barri wajah barhtay huay operating expenses aur cost of goods sold hain."
            )
        else:
            ans = (
                f"For the period {pnl_data['period']}, your Net Income is {company.currency} {net_inc:,.2f} "
                f"based on Total Revenue of {company.currency} {rev:,.2f} and Operating Expenses of {company.currency} {opex:,.2f}. "
                f"The highest expense drivers are: {top_exp_str}. "
                f"Profit margins are heavily influenced by these operating overheads."
            )

        return {
            "question": question,
            "detected_intent": "PROFIT_ANALYSIS",
            "language": lang,
            "answer": ans,
            "key_metrics": {
                "Net Income": f"{company.currency} {net_inc:,.2f}",
                "Total Revenue": f"{company.currency} {rev:,.2f}",
                "Total Expenses": f"{company.currency} {opex:,.2f}",
            },
            "sources": [
                {
                    "report_type": "INCOME_STATEMENT",
                    "metric_or_account": "Net Income / Profit",
                    "value": f"{company.currency} {net_inc:,.2f}",
                    "period_or_date": pnl_data["period"],
                    "note": "Derived from posted general ledger transactions",
                }
            ],
            "limitations": ["Reflects only posted journal entries up to reporting date."],
            "is_llm_generated": False,
            "llm_provider": "FinSight Deterministic Tool Engine",
            "confidence_level": "HIGH",
            "suggested_followups": [
                "What is my gross profit margin?",
                "Which account has the highest expenses?",
                "What is my current cash balance?",
            ],
        }

    # ── Intent: Expense Breakdown / Highest Expenses ──────────────────────────
    elif any(k in q_lower for k in ["expense", "kharch", "kharcha", "sab se zyada", "largest expense", "highest expense"]):
        pnl_data = _tool_get_income_statement(db, company, sim_date)
        sorted_exp = sorted(pnl_data["expense_breakdown"], key=lambda x: Decimal(x["amount"]), reverse=True)

        if not sorted_exp:
            msg = "Aapke records mein filhal koi posted operating expenses nahi hain." if lang == "ur_roman" else "There are no posted operating expenses found for this period."
            return {
                "question": question,
                "detected_intent": "EXPENSE_ANALYSIS",
                "language": lang,
                "answer": msg,
                "key_metrics": {},
                "sources": [],
                "limitations": [],
                "is_llm_generated": False,
                "llm_provider": "FinSight Deterministic Tool Engine",
                "confidence_level": "HIGH",
                "suggested_followups": ["What is my cash balance?"],
            }

        top = sorted_exp[0]
        top_amt = Decimal(top["amount"])
        total_exp = Decimal(pnl_data["operating_expenses"])

        if lang == "ur_roman":
            ans = (
                f"Aapke sab se zyada expenses account '{top['account']}' ({top['code']}) mein hain, "
                f"jo ke kul {company.currency} {top_amt:,.2f} banta hai. "
                f"Kul operating expenses {company.currency} {total_exp:,.2f} hain."
            )
        else:
            ans = (
                f"Your largest expense category is '{top['account']}' (Code: {top['code']}) with {company.currency} {top_amt:,.2f}, "
                f"representing {(top_amt / max(1, total_exp) * 100):.1f}% of total operating expenses ({company.currency} {total_exp:,.2f})."
            )

        return {
            "question": question,
            "detected_intent": "EXPENSE_ANALYSIS",
            "language": lang,
            "answer": ans,
            "key_metrics": {
                "Top Expense Account": top["account"],
                "Amount": f"{company.currency} {top_amt:,.2f}",
                "Total Operating Expenses": f"{company.currency} {total_exp:,.2f}",
            },
            "sources": [
                {
                    "report_type": "INCOME_STATEMENT",
                    "metric_or_account": f"{top['code']} - {top['account']}",
                    "value": f"{company.currency} {top_amt:,.2f}",
                    "period_or_date": pnl_data["period"],
                    "note": "Operating expenses schedule",
                }
            ],
            "limitations": ["Unposted draft journal entries are excluded."],
            "is_llm_generated": False,
            "llm_provider": "FinSight Deterministic Tool Engine",
            "confidence_level": "HIGH",
            "suggested_followups": [
                "Show me all operating expenses",
                "What is my net income?",
                "Are there any duplicate expenses detected?",
            ],
        }

    # ── Intent: Cash Balance / Liquidity ──────────────────────────────────────
    elif any(k in q_lower for k in ["cash", "bank", "paise", "paisa", "liquid", "checking"]):
        bs_data = _tool_get_balance_sheet(db, company, sim_date)
        ratios = _tool_get_financial_ratios(db, company, sim_date)
        curr_assets = Decimal(bs_data["current_assets"])
        cr = ratios.get("current_ratio", {}).get("value", "N/A")

        if lang == "ur_roman":
            ans = (
                f"{sim_date} tak aapki company ke kul Current/Liquid Assets {company.currency} {curr_assets:,.2f} hain. "
                f"Aapka Current Ratio {cr} hai. Yeh short-term obligations meet karnay ki capacity ko zahir karta hai."
            )
        else:
            ans = (
                f"As of {sim_date}, your Total Current Assets (Cash & Equivalents) stand at {company.currency} {curr_assets:,.2f}. "
                f"Your Current Ratio is {cr}, indicating your short-term debt coverage ability."
            )

        return {
            "question": question,
            "detected_intent": "CASH_POSITION",
            "language": lang,
            "answer": ans,
            "key_metrics": {
                "Current Assets": f"{company.currency} {curr_assets:,.2f}",
                "Current Ratio": cr,
            },
            "sources": [
                {
                    "report_type": "BALANCE_SHEET",
                    "metric_or_account": "Current Assets",
                    "value": f"{company.currency} {curr_assets:,.2f}",
                    "period_or_date": str(sim_date),
                    "note": "Balance Sheet line item",
                }
            ],
            "limitations": ["Bank reconciliation pending items are not adjusted."],
            "is_llm_generated": False,
            "llm_provider": "FinSight Deterministic Tool Engine",
            "confidence_level": "HIGH",
            "suggested_followups": [
                "What is my working capital?",
                "What are my total liabilities?",
            ],
        }

    # ── Intent: Ratios / Financial Health ────────────────────────────────────
    elif any(k in q_lower for k in ["ratio", "current ratio", "debt", "margin", "health", "liquidity"]):
        ratios = _tool_get_financial_ratios(db, company, sim_date)
        cr = ratios.get("current_ratio", {}).get("value", "N/A")
        de = ratios.get("debt_to_equity", {}).get("value", "N/A")
        npm = ratios.get("net_profit_margin", {}).get("value", "N/A")

        if lang == "ur_roman":
            ans = (
                f"Aapki company ke key financial ratios yeh hain: "
                f"Current Ratio: {cr} (Liquidity indicator), "
                f"Debt-to-Equity: {de} (Solvency leverage), "
                f"Net Profit Margin: {npm} (Profitability efficiency)."
            )
        else:
            ans = (
                f"Your company's financial indicators as of {sim_date}: "
                f"Current Ratio: {cr} (Liquidity), "
                f"Debt-to-Equity: {de} (Solvency / Leverage), "
                f"Net Profit Margin: {npm} (Operating efficiency)."
            )

        return {
            "question": question,
            "detected_intent": "RATIO_ANALYSIS",
            "language": lang,
            "answer": ans,
            "key_metrics": {
                "Current Ratio": cr,
                "Debt-to-Equity": de,
                "Net Profit Margin": npm,
            },
            "sources": [
                {
                    "report_type": "RATIOS",
                    "metric_or_account": "Liquidity, Solvency, Profitability",
                    "value": f"CR: {cr}, DE: {de}, NPM: {npm}",
                    "period_or_date": str(sim_date),
                    "note": "Financial Ratio Analysis Engine",
                }
            ],
            "limitations": ["Ratios require sufficient non-zero denominators."],
            "is_llm_generated": False,
            "llm_provider": "FinSight Deterministic Tool Engine",
            "confidence_level": "HIGH",
            "suggested_followups": [
                "How does my profit margin compare to last month?",
                "What is my total asset value?",
            ],
        }

    # ── Intent: Audit Findings / LedgerLens ───────────────────────────────────
    elif any(k in q_lower for k in ["audit", "finding", "duplicate", "error", "gadbad", "issue", "galti"]):
        audit_data = _tool_get_audit_findings(db, company)
        kpis = audit_data["kpis"]
        tot = kpis["total_findings"]
        high = kpis["high_severity_count"]
        unrev = kpis["unreviewed_count"]
        expo = kpis["potential_exposure_amount"]

        if lang == "ur_roman":
            ans = (
                f"Smart Audit mein kul {tot} findings identify hui hain, jin mein se {high} high-severity "
                f"aur {unrev} unreviewed hain. "
                f"Under-review financial exposure ka andaza {company.currency} {expo:,.2f} hai. "
                f"Smart Audit section mein ja kar aap in findings ka Audit-to-Impact simulation daikh saktay hain."
            )
        else:
            ans = (
                f"LedgerLens Smart Audit has flagged {tot} potential findings ({high} High Severity, {unrev} Requires Review). "
                f"Estimated financial exposure under review is {company.currency} {expo:,.2f}. "
                f"Open the Smart Audit tab to inspect supporting evidence and simulate hypothetical correction impacts."
            )

        return {
            "question": question,
            "detected_intent": "AUDIT_FINDINGS",
            "language": lang,
            "answer": ans,
            "key_metrics": {
                "Total Findings": str(tot),
                "High Severity": str(high),
                "Unreviewed Findings": str(unrev),
                "Exposure Under Review": f"{company.currency} {expo:,.2f}",
            },
            "sources": [
                {
                    "report_type": "AUDIT_FINDINGS",
                    "metric_or_account": "LedgerLens Smart Audit Findings",
                    "value": f"{tot} findings",
                    "period_or_date": str(sim_date),
                    "note": "Smart Audit automated scan results",
                }
            ],
            "limitations": ["Audit flags indicate areas requiring manual document verification, not confirmed fraud."],
            "is_llm_generated": False,
            "llm_provider": "FinSight Deterministic Tool Engine",
            "confidence_level": "HIGH",
            "suggested_followups": [
                "Show me the high-severity audit findings",
                "Simulate reversal of duplicate expense",
            ],
        }

    # ── Default / General Financial Summary ──────────────────────────────────
    else:
        pnl = _tool_get_income_statement(db, company, sim_date)
        bs = _tool_get_balance_sheet(db, company, sim_date)

        if lang == "ur_roman":
            ans = (
                f"Aapki company '{company.name}' ka mukhtasir jaiza ({sim_date}): "
                f"Kul Assets: {company.currency} {Decimal(bs['total_assets']):,.2f}, "
                f"Kul Liabilities: {company.currency} {Decimal(bs['total_liabilities']):,.2f}, "
                f"Kul Equity: {company.currency} {Decimal(bs['total_equity']):,.2f}, "
                f"Is saal ka Net Profit: {company.currency} {Decimal(pnl['net_income']):,.2f}. "
                f"Aap profit, expenses, cash, ratios ya audit findings ke baray mein mazeed pooch saktay hain."
            )
        else:
            ans = (
                f"Financial summary for {company.name} as of {sim_date}: "
                f"Total Assets: {company.currency} {Decimal(bs['total_assets']):,.2f}, "
                f"Total Liabilities: {company.currency} {Decimal(bs['total_liabilities']):,.2f}, "
                f"Total Equity: {company.currency} {Decimal(bs['total_equity']):,.2f}, "
                f"Current Year Net Profit: {company.currency} {Decimal(pnl['net_income']):,.2f}. "
                f"You can ask specific questions regarding profit decreases, top expenses, liquidity, or audit findings."
            )

        return {
            "question": question,
            "detected_intent": "GENERAL_FINANCIAL_OVERVIEW",
            "language": lang,
            "answer": ans,
            "key_metrics": {
                "Total Assets": f"{company.currency} {Decimal(bs['total_assets']):,.2f}",
                "Total Liabilities": f"{company.currency} {Decimal(bs['total_liabilities']):,.2f}",
                "Net Income": f"{company.currency} {Decimal(pnl['net_income']):,.2f}",
            },
            "sources": [
                {
                    "report_type": "BALANCE_SHEET",
                    "metric_or_account": "Total Financial Position",
                    "value": f"{company.currency} {Decimal(bs['total_assets']):,.2f}",
                    "period_or_date": str(sim_date),
                    "note": "Balance Sheet snapshot",
                }
            ],
            "limitations": ["Summary covers posted transactions only."],
            "is_llm_generated": False,
            "llm_provider": "FinSight Deterministic Tool Engine",
            "confidence_level": "HIGH",
            "suggested_followups": [
                "Why did my profit decrease?",
                "What is my current ratio?",
                "What are my highest expenses?",
            ],
        }

