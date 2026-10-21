import io
from datetime import datetime
from decimal import Decimal
from typing import List, Optional

# ReportLab imports
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# openpyxl imports
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from app.schemas.reports import (
    TrialBalanceReport,
    IncomeStatementReport,
    BalanceSheetReport,
)
from app.schemas.financial_analysis import FinancialRatioReport


def sanitize_excel_cell(val: any) -> any:
    """Prevent CSV/Excel formula injection for user-controlled strings."""
    if isinstance(val, str):
        if val.startswith(("=", "+", "-", "@", "\t", "\r")):
            return "'" + val
    return val


def _format_currency(val: Decimal, curr: str = "USD") -> str:
    if val is None:
        return "—"
    num = float(val)
    if num < 0:
        return f"({curr} {abs(num):,.2f})"
    return f"{curr} {num:,.2f}"


# ==============================================================================
# 1. TRIAL BALANCE EXPORTS
# ==============================================================================

def export_trial_balance_pdf(report: TrialBalanceReport) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#172C4D"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=14,
    )
    cell_style = ParagraphStyle(
        "CellNormal",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#1E293B"),
    )
    cell_bold = ParagraphStyle(
        "CellBold",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#172C4D"),
    )

    story = []

    # Title & Metadata
    story.append(Paragraph(f"{report.company_name} — Trial Balance", title_style))
    status_str = "BALANCED" if report.is_balanced else f"OUT OF BALANCE (Diff: {report.difference:,.2f})"
    story.append(
        Paragraph(
            f"As of: <b>{report.as_of_date}</b> | Currency: <b>{report.currency}</b> | Status: <b>{status_str}</b> | Generated: {report.generated_at.strftime('%Y-%m-%d %H:%M UTC')}",
            subtitle_style,
        )
    )

    # Table Header
    table_data = [
        [
            Paragraph("<b>Account Code</b>", cell_bold),
            Paragraph("<b>Account Name</b>", cell_bold),
            Paragraph("<b>Type</b>", cell_bold),
            Paragraph(f"<b>Debit ({report.currency})</b>", cell_bold),
            Paragraph(f"<b>Credit ({report.currency})</b>", cell_bold),
        ]
    ]

    for item in report.accounts:
        deb_str = f"{item.debit_balance:,.2f}" if item.debit_balance > 0 else "—"
        cred_str = f"{item.credit_balance:,.2f}" if item.credit_balance > 0 else "—"
        table_data.append([
            Paragraph(item.account_code, cell_style),
            Paragraph(item.account_name, cell_style),
            Paragraph(item.account_type.value, cell_style),
            Paragraph(deb_str, cell_style),
            Paragraph(cred_str, cell_style),
        ])

    # Totals Row
    table_data.append([
        Paragraph("<b>Total</b>", cell_bold),
        Paragraph("", cell_bold),
        Paragraph("", cell_bold),
        Paragraph(f"<b>{report.total_debits:,.2f}</b>", cell_bold),
        Paragraph(f"<b>{report.total_credits:,.2f}</b>", cell_bold),
    ])

    t = Table(table_data, colWidths=[70, 200, 70, 100, 100])
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F8FAFC")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#172C4D")),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
            ("TOPPADDING", (0, 0), (-1, 0), 6),
            ("LINEBELOW", (0, 0), (-1, 0), 1.5, colors.HexColor("#172C4D")),
            ("ALIGN", (3, 0), (4, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F1F5F9")),
            ("LINEABOVE", (0, -1), (-1, -1), 1.5, colors.HexColor("#172C4D")),
            ("LINEBELOW", (0, -1), (-1, -1), 2, colors.HexColor("#172C4D")),
        ])
    )
    story.append(t)
    doc.build(story)
    return buffer.getvalue()


def export_trial_balance_excel(report: TrialBalanceReport) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Trial Balance"

    # Styling constants
    navy_fill = PatternFill(start_color="172C4D", end_color="172C4D", fill_type="solid")
    header_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    white_bold = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    navy_bold = Font(name="Calibri", size=11, bold=True, color="172C4D")
    title_font = Font(name="Calibri", size=16, bold=True, color="172C4D")
    meta_font = Font(name="Calibri", size=10, italic=True, color="64748B")
    bold_font = Font(name="Calibri", size=10, bold=True)
    regular_font = Font(name="Calibri", size=10)
    border_thin = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )
    double_bottom = Border(
        top=Side(style="thin", color="172C4D"),
        bottom=Side(style="double", color="172C4D"),
    )

    # Title & Metadata
    ws["A1"] = sanitize_excel_cell(f"{report.company_name} — Trial Balance")
    ws["A1"].font = title_font
    status_str = "Balanced" if report.is_balanced else f"Out of Balance (Diff: {report.difference:,.2f})"
    ws["A2"] = sanitize_excel_cell(f"As of: {report.as_of_date} | Currency: {report.currency} | Status: {status_str}")
    ws["A2"].font = meta_font

    # Column Headers
    headers = ["Account Code", "Account Name", "Account Type", "Debit", "Credit"]
    row_num = 4
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=row_num, column=col_idx, value=h)
        cell.fill = navy_fill
        cell.font = white_bold
        cell.alignment = Alignment(horizontal="center" if col_idx in (1, 3) else ("right" if col_idx > 3 else "left"))

    # Rows
    for item in report.accounts:
        row_num += 1
        ws.cell(row=row_num, column=1, value=sanitize_excel_cell(item.account_code)).font = regular_font
        ws.cell(row=row_num, column=2, value=sanitize_excel_cell(item.account_name)).font = regular_font
        ws.cell(row=row_num, column=3, value=sanitize_excel_cell(item.account_type.value)).font = regular_font

        c_deb = ws.cell(row=row_num, column=4, value=float(item.debit_balance))
        c_deb.font = regular_font
        c_deb.number_format = "$#,##0.00;($#,##0.00);\"—\""

        c_cred = ws.cell(row=row_num, column=5, value=float(item.credit_balance))
        c_cred.font = regular_font
        c_cred.number_format = "$#,##0.00;($#,##0.00);\"—\""

        for c in range(1, 6):
            ws.cell(row=row_num, column=c).border = border_thin

    # Totals Row
    row_num += 1
    ws.cell(row=row_num, column=1, value="Total").font = navy_bold
    for c in range(2, 4):
        ws.cell(row=row_num, column=c, value="")

    tot_deb_cell = ws.cell(row=row_num, column=4, value=float(report.total_debits))
    tot_deb_cell.font = navy_bold
    tot_deb_cell.number_format = "$#,##0.00"
    tot_deb_cell.border = double_bottom

    tot_cred_cell = ws.cell(row=row_num, column=5, value=float(report.total_credits))
    tot_cred_cell.font = navy_bold
    tot_cred_cell.number_format = "$#,##0.00"
    tot_cred_cell.border = double_bottom

    ws.freeze_panes = "A5"

    # Column Widths
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 14)

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


# ==============================================================================
# 2. INCOME STATEMENT EXPORTS
# ==============================================================================

def export_income_statement_pdf(report: IncomeStatementReport) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#172C4D"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=14,
    )
    sec_hdr_style = ParagraphStyle(
        "SectionHeader",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        textColor=colors.HexColor("#172C4D"),
    )
    cell_style = ParagraphStyle(
        "CellNormal",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#1E293B"),
    )
    cell_bold = ParagraphStyle(
        "CellBold",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#172C4D"),
    )

    story = []

    # Title & Metadata
    story.append(Paragraph(f"{report.company_name} — Income Statement", title_style))
    story.append(
        Paragraph(
            f"Period: <b>{report.start_date}</b> to <b>{report.end_date}</b> | Currency: <b>{report.currency}</b> | Generated: {report.generated_at.strftime('%Y-%m-%d %H:%M UTC')}",
            subtitle_style,
        )
    )

    table_data = [
        [Paragraph("<b>Account</b>", cell_bold), Paragraph(f"<b>Amount ({report.currency})</b>", cell_bold)]
    ]

    # 1. Revenue
    table_data.append([Paragraph("<b>1. Operating Revenue</b>", sec_hdr_style), Paragraph("", cell_bold)])
    for item in report.revenue.items:
        table_data.append([
            Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{item.account_code} - {item.account_name}", cell_style),
            Paragraph(f"{item.amount:,.2f}", cell_style),
        ])
    table_data.append([
        Paragraph("<b>Total Operating Revenue</b>", cell_bold),
        Paragraph(f"<b>{report.revenue.total:,.2f}</b>", cell_bold),
    ])

    # 2. COGS (if present)
    if report.cogs:
        table_data.append([Paragraph("<b>2. Cost of Goods Sold (COGS)</b>", sec_hdr_style), Paragraph("", cell_bold)])
        for item in report.cogs.items:
            table_data.append([
                Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{item.account_code} - {item.account_name}", cell_style),
                Paragraph(f"{item.amount:,.2f}", cell_style),
            ])
        table_data.append([
            Paragraph("<b>Total Cost of Goods Sold</b>", cell_bold),
            Paragraph(f"<b>{report.cogs.total:,.2f}</b>", cell_bold),
        ])
        table_data.append([
            Paragraph("<b>Gross Profit</b>", cell_bold),
            Paragraph(f"<b>{report.gross_profit or 0:,.2f}</b>", cell_bold),
        ])

    # 3. Operating Expenses
    sec_label = "3. Operating Expenses (OPEX)" if report.cogs else "2. Operating Expenses"
    table_data.append([Paragraph(f"<b>{sec_label}</b>", sec_hdr_style), Paragraph("", cell_bold)])
    for item in report.operating_expenses.items:
        table_data.append([
            Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{item.account_code} - {item.account_name}", cell_style),
            Paragraph(f"{item.amount:,.2f}", cell_style),
        ])
    table_data.append([
        Paragraph("<b>Total Operating Expenses</b>", cell_bold),
        Paragraph(f"<b>{report.operating_expenses.total:,.2f}</b>", cell_bold),
    ])

    # Net Income
    net_label = "<b>Net Income (Profit)</b>" if report.is_profit else "<b>Net Loss</b>"
    table_data.append([
        Paragraph(net_label, cell_bold),
        Paragraph(f"<b>{report.net_income:,.2f}</b>", cell_bold),
    ])

    t = Table(table_data, colWidths=[400, 140])
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172C4D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("LINEBELOW", (0, -1), (-1, -1), 2, colors.HexColor("#172C4D")),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F1F5F9")),
        ])
    )
    story.append(t)
    doc.build(story)
    return buffer.getvalue()


def export_income_statement_excel(report: IncomeStatementReport) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Income Statement"

    navy_fill = PatternFill(start_color="172C4D", end_color="172C4D", fill_type="solid")
    sec_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    white_bold = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    navy_bold = Font(name="Calibri", size=11, bold=True, color="172C4D")
    title_font = Font(name="Calibri", size=16, bold=True, color="172C4D")
    meta_font = Font(name="Calibri", size=10, italic=True, color="64748B")
    regular_font = Font(name="Calibri", size=10)
    double_bottom = Border(top=Side(style="thin", color="172C4D"), bottom=Side(style="double", color="172C4D"))

    ws["A1"] = sanitize_excel_cell(f"{report.company_name} — Income Statement")
    ws["A1"].font = title_font
    ws["A2"] = sanitize_excel_cell(f"Period: {report.start_date} to {report.end_date} | Currency: {report.currency}")
    ws["A2"].font = meta_font

    ws["A4"] = "Line Item"
    ws["A4"].fill = navy_fill
    ws["A4"].font = white_bold
    ws["B4"] = "Amount"
    ws["B4"].fill = navy_fill
    ws["B4"].font = white_bold
    ws["B4"].alignment = Alignment(horizontal="right")

    row_num = 5

    def _write_section(title: str, items: list, total: Decimal):
        nonlocal row_num
        ws.cell(row=row_num, column=1, value=title).font = navy_bold
        ws.cell(row=row_num, column=1).fill = sec_fill
        ws.cell(row=row_num, column=2, value="").fill = sec_fill
        row_num += 1

        for it in items:
            ws.cell(row=row_num, column=1, value=sanitize_excel_cell(f"    {it.account_code} - {it.account_name}")).font = regular_font
            c = ws.cell(row=row_num, column=2, value=float(it.amount))
            c.font = regular_font
            c.number_format = "$#,##0.00;($#,##0.00);\"—\""
            row_num += 1

        ws.cell(row=row_num, column=1, value=f"Total {title}").font = navy_bold
        c_tot = ws.cell(row=row_num, column=2, value=float(total))
        c_tot.font = navy_bold
        c_tot.number_format = "$#,##0.00;($#,##0.00);\"—\""
        row_num += 2

    _write_section("Operating Revenue", report.revenue.items, report.revenue.total)
    if report.cogs:
        _write_section("Cost of Goods Sold (COGS)", report.cogs.items, report.cogs.total)
        ws.cell(row=row_num - 1, column=1, value="Gross Profit").font = navy_bold
        c_gp = ws.cell(row=row_num - 1, column=2, value=float(report.gross_profit or 0))
        c_gp.font = navy_bold
        c_gp.number_format = "$#,##0.00;($#,##0.00);\"—\""
        row_num += 1

    _write_section("Operating Expenses", report.operating_expenses.items, report.operating_expenses.total)

    # Net Income
    net_label = "Net Income (Profit)" if report.is_profit else "Net Loss"
    ws.cell(row=row_num, column=1, value=net_label).font = navy_bold
    c_net = ws.cell(row=row_num, column=2, value=float(report.net_income))
    c_net.font = navy_bold
    c_net.number_format = "$#,##0.00;($#,##0.00);\"—\""
    c_net.border = double_bottom

    ws.column_dimensions["A"].width = 45
    ws.column_dimensions["B"].width = 20

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


# ==============================================================================
# 3. BALANCE SHEET EXPORTS
# ==============================================================================

def export_balance_sheet_pdf(report: BalanceSheetReport) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#172C4D"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=14,
    )
    sec_hdr_style = ParagraphStyle(
        "SectionHeader",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        textColor=colors.HexColor("#172C4D"),
    )
    cell_style = ParagraphStyle(
        "CellNormal",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#1E293B"),
    )
    cell_bold = ParagraphStyle(
        "CellBold",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#172C4D"),
    )

    story = []

    # Title & Metadata
    story.append(Paragraph(f"{report.company_name} — Statement of Financial Position", title_style))
    status_str = "RECONCILED (Assets = Liab + Equity)" if report.is_balanced else f"DISCREPANCY ({report.difference:,.2f})"
    story.append(
        Paragraph(
            f"As of: <b>{report.as_of_date}</b> | Currency: <b>{report.currency}</b> | Status: <b>{status_str}</b> | Generated: {report.generated_at.strftime('%Y-%m-%d %H:%M UTC')}",
            subtitle_style,
        )
    )

    table_data = [
        [Paragraph("<b>Line Item</b>", cell_bold), Paragraph(f"<b>Amount ({report.currency})</b>", cell_bold)]
    ]

    def _add_section(title: str, items: list, subtotal: Decimal):
        table_data.append([Paragraph(f"<b>{title}</b>", sec_hdr_style), Paragraph("", cell_bold)])
        for it in items:
            table_data.append([
                Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{it.account_code} - {it.account_name}", cell_style),
                Paragraph(f"{it.balance:,.2f}", cell_style),
            ])
        table_data.append([
            Paragraph(f"<b>Total {title}</b>", cell_bold),
            Paragraph(f"<b>{subtotal:,.2f}</b>", cell_bold),
        ])

    # ASSETS
    table_data.append([Paragraph("<b>ASSETS</b>", title_style), Paragraph("", cell_bold)])
    _add_section("Current Assets", report.current_assets.items, report.current_assets.total)
    _add_section("Non-Current Assets", report.non_current_assets.items, report.non_current_assets.total)
    table_data.append([
        Paragraph("<b>TOTAL ASSETS</b>", cell_bold),
        Paragraph(f"<b>{report.total_assets:,.2f}</b>", cell_bold),
    ])

    # LIABILITIES
    table_data.append([Paragraph("<b>LIABILITIES</b>", title_style), Paragraph("", cell_bold)])
    _add_section("Current Liabilities", report.current_liabilities.items, report.current_liabilities.total)
    _add_section("Long-Term Liabilities", report.long_term_liabilities.items, report.long_term_liabilities.total)
    table_data.append([
        Paragraph("<b>TOTAL LIABILITIES</b>", cell_bold),
        Paragraph(f"<b>{report.total_liabilities:,.2f}</b>", cell_bold),
    ])

    # EQUITY
    table_data.append([Paragraph("<b>STOCKHOLDERS' EQUITY</b>", title_style), Paragraph("", cell_bold)])
    for it in report.equity_accounts.items:
        table_data.append([
            Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{it.account_code} - {it.account_name}", cell_style),
            Paragraph(f"{it.balance:,.2f}", cell_style),
        ])
    if report.prior_unclosed_earnings != 0:
        table_data.append([
            Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;Prior Period Accumulated Earnings", cell_style),
            Paragraph(f"{report.prior_unclosed_earnings:,.2f}", cell_style),
        ])
    table_data.append([
        Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;Current Fiscal Year Net Income", cell_style),
        Paragraph(f"{report.current_period_earnings:,.2f}", cell_style),
    ])
    table_data.append([
        Paragraph("<b>TOTAL EQUITY</b>", cell_bold),
        Paragraph(f"<b>{report.total_equity:,.2f}</b>", cell_bold),
    ])

    # TOTAL LIAB + EQUITY
    table_data.append([
        Paragraph("<b>TOTAL LIABILITIES AND STOCKHOLDERS' EQUITY</b>", cell_bold),
        Paragraph(f"<b>{report.total_liabilities_and_equity:,.2f}</b>", cell_bold),
    ])

    t = Table(table_data, colWidths=[400, 140])
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172C4D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("LINEBELOW", (0, -1), (-1, -1), 2, colors.HexColor("#172C4D")),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#F1F5F9")),
        ])
    )
    story.append(t)
    doc.build(story)
    return buffer.getvalue()


def export_balance_sheet_excel(report: BalanceSheetReport) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Balance Sheet"

    navy_fill = PatternFill(start_color="172C4D", end_color="172C4D", fill_type="solid")
    sec_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    white_bold = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    navy_bold = Font(name="Calibri", size=11, bold=True, color="172C4D")
    title_font = Font(name="Calibri", size=16, bold=True, color="172C4D")
    meta_font = Font(name="Calibri", size=10, italic=True, color="64748B")
    regular_font = Font(name="Calibri", size=10)
    double_bottom = Border(top=Side(style="thin", color="172C4D"), bottom=Side(style="double", color="172C4D"))

    ws["A1"] = sanitize_excel_cell(f"{report.company_name} — Statement of Financial Position")
    ws["A1"].font = title_font
    status_str = "Balanced" if report.is_balanced else f"Discrepancy: {report.difference:,.2f}"
    ws["A2"] = sanitize_excel_cell(f"As of: {report.as_of_date} | Currency: {report.currency} | Status: {status_str}")
    ws["A2"].font = meta_font

    ws["A4"] = "Line Item"
    ws["A4"].fill = navy_fill
    ws["A4"].font = white_bold
    ws["B4"] = "Balance"
    ws["B4"].fill = navy_fill
    ws["B4"].font = white_bold
    ws["B4"].alignment = Alignment(horizontal="right")

    row_num = 5

    def _write_section(title: str, items: list, total: Decimal):
        nonlocal row_num
        ws.cell(row=row_num, column=1, value=title).font = navy_bold
        ws.cell(row=row_num, column=1).fill = sec_fill
        ws.cell(row=row_num, column=2, value="").fill = sec_fill
        row_num += 1

        for it in items:
            ws.cell(row=row_num, column=1, value=sanitize_excel_cell(f"    {it.account_code} - {it.account_name}")).font = regular_font
            c = ws.cell(row=row_num, column=2, value=float(it.balance))
            c.font = regular_font
            c.number_format = "$#,##0.00;($#,##0.00);\"—\""
            row_num += 1

        ws.cell(row=row_num, column=1, value=f"Total {title}").font = navy_bold
        c_tot = ws.cell(row=row_num, column=2, value=float(total))
        c_tot.font = navy_bold
        c_tot.number_format = "$#,##0.00;($#,##0.00);\"—\""
        row_num += 2

    # Assets
    _write_section("Current Assets", report.current_assets.items, report.current_assets.total)
    _write_section("Non-Current Assets", report.non_current_assets.items, report.non_current_assets.total)
    ws.cell(row=row_num - 1, column=1, value="TOTAL ASSETS").font = navy_bold
    c_ta = ws.cell(row=row_num - 1, column=2, value=float(report.total_assets))
    c_ta.font = navy_bold
    c_ta.number_format = "$#,##0.00"
    c_ta.border = double_bottom
    row_num += 1

    # Liabilities
    _write_section("Current Liabilities", report.current_liabilities.items, report.current_liabilities.total)
    _write_section("Long-Term Liabilities", report.long_term_liabilities.items, report.long_term_liabilities.total)
    ws.cell(row=row_num - 1, column=1, value="TOTAL LIABILITIES").font = navy_bold
    c_tl = ws.cell(row=row_num - 1, column=2, value=float(report.total_liabilities))
    c_tl.font = navy_bold
    c_tl.number_format = "$#,##0.00"
    row_num += 1

    # Equity
    _write_section("Stockholders' Equity Accounts", report.equity_accounts.items, report.equity_accounts.total)
    if report.prior_unclosed_earnings != 0:
        ws.cell(row=row_num, column=1, value="Prior Period Accumulated Earnings").font = regular_font
        c_pr = ws.cell(row=row_num, column=2, value=float(report.prior_unclosed_earnings))
        c_pr.font = regular_font
        c_pr.number_format = "$#,##0.00;($#,##0.00);\"—\""
        row_num += 1

    ws.cell(row=row_num, column=1, value="Current Fiscal Year Net Income").font = regular_font
    c_cy = ws.cell(row=row_num, column=2, value=float(report.current_period_earnings))
    c_cy.font = regular_font
    c_cy.number_format = "$#,##0.00;($#,##0.00);\"—\""
    row_num += 1

    ws.cell(row=row_num, column=1, value="TOTAL STOCKHOLDERS' EQUITY").font = navy_bold
    c_te = ws.cell(row=row_num, column=2, value=float(report.total_equity))
    c_te.font = navy_bold
    c_te.number_format = "$#,##0.00"
    row_num += 2

    # Total Liab + Equity
    ws.cell(row=row_num, column=1, value="TOTAL LIABILITIES AND STOCKHOLDERS' EQUITY").font = navy_bold
    c_tle = ws.cell(row=row_num, column=2, value=float(report.total_liabilities_and_equity))
    c_tle.font = navy_bold
    c_tle.number_format = "$#,##0.00"
    c_tle.border = double_bottom

    ws.column_dimensions["A"].width = 50
    ws.column_dimensions["B"].width = 22

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


# ==============================================================================
# 4. FINANCIAL RATIOS EXPORTS
# ==============================================================================

def export_ratios_pdf(report: FinancialRatioReport) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#172C4D"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=14,
    )
    sec_hdr_style = ParagraphStyle(
        "SectionHeader",
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=11,
        textColor=colors.HexColor("#172C4D"),
    )
    cell_style = ParagraphStyle(
        "CellNormal",
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#1E293B"),
    )
    cell_bold = ParagraphStyle(
        "CellBold",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#172C4D"),
    )

    story = []

    story.append(Paragraph(f"{report.company_name} — Financial Ratio Analysis", title_style))
    story.append(
        Paragraph(
            f"Period: <b>{report.period_start}</b> to <b>{report.period_end}</b> | As of: <b>{report.as_of_date}</b> | Currency: <b>{report.currency}</b>",
            subtitle_style,
        )
    )

    table_data = [
        [
            Paragraph("<b>Ratio Name</b>", cell_bold),
            Paragraph("<b>Result</b>", cell_bold),
            Paragraph("<b>Formula</b>", cell_bold),
            Paragraph("<b>Status</b>", cell_bold),
        ]
    ]

    for cat in report.categories:
        table_data.append([
            Paragraph(f"<b>{cat.title}</b>", sec_hdr_style),
            Paragraph("", cell_bold),
            Paragraph("", cell_bold),
            Paragraph("", cell_bold),
        ])
        for r in cat.ratios:
            table_data.append([
                Paragraph(r.name, cell_style),
                Paragraph(r.formatted_value, cell_bold),
                Paragraph(r.formula, cell_style),
                Paragraph(r.status_label or r.status, cell_style),
            ])

    t = Table(table_data, colWidths=[160, 80, 200, 100])
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172C4D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ])
    )
    story.append(t)
    doc.build(story)
    return buffer.getvalue()


def export_ratios_excel(report: FinancialRatioReport) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Financial Ratios"

    navy_fill = PatternFill(start_color="172C4D", end_color="172C4D", fill_type="solid")
    sec_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")
    white_bold = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    navy_bold = Font(name="Calibri", size=11, bold=True, color="172C4D")
    title_font = Font(name="Calibri", size=16, bold=True, color="172C4D")
    meta_font = Font(name="Calibri", size=10, italic=True, color="64748B")
    regular_font = Font(name="Calibri", size=10)

    ws["A1"] = sanitize_excel_cell(f"{report.company_name} — Financial Ratio Analysis")
    ws["A1"].font = title_font
    ws["A2"] = sanitize_excel_cell(f"Period: {report.period_start} to {report.period_end} | As of: {report.as_of_date} | Currency: {report.currency}")
    ws["A2"].font = meta_font

    headers = ["Category", "Ratio Name", "Result", "Formula", "Status", "Explanation"]
    row_num = 4
    for idx, h in enumerate(headers, 1):
        cell = ws.cell(row=row_num, column=idx, value=h)
        cell.fill = navy_fill
        cell.font = white_bold

    row_num += 1
    for cat in report.categories:
        for r in cat.ratios:
            ws.cell(row=row_num, column=1, value=sanitize_excel_cell(cat.title)).font = regular_font
            ws.cell(row=row_num, column=2, value=sanitize_excel_cell(r.name)).font = regular_font
            ws.cell(row=row_num, column=3, value=sanitize_excel_cell(r.formatted_value)).font = navy_bold
            ws.cell(row=row_num, column=4, value=sanitize_excel_cell(r.formula)).font = regular_font
            ws.cell(row=row_num, column=5, value=sanitize_excel_cell(r.status_label or r.status)).font = regular_font
            ws.cell(row=row_num, column=6, value=sanitize_excel_cell(r.explanation)).font = regular_font
            row_num += 1

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        col_letter = get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 14), 50)

    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()

