"""
FinSight Pro — Global Multi-Country & Industry Internationalization Engine
Contains ISO 3166-1 country presets, ISO 4217 currencies, IANA timezones,
industry classifications, and pre-packaged Chart of Accounts templates.
"""
from decimal import Decimal
from typing import Dict, List, Optional, Any
from pydantic import BaseModel


class CountryPreset(BaseModel):
    code: str  # ISO 3166-1 alpha-2
    name: str
    currency: str  # ISO 4217
    currency_symbol: str
    currency_name: str
    timezone: str  # IANA default
    timezones: List[str]
    date_format: str  # DD/MM/YYYY, MM/DD/YYYY, YYYY-MM-DD
    number_format: str  # STANDARD, INDIAN_PAKISTANI
    fiscal_year_start_month: int
    fiscal_year_start_day: int
    accounting_framework: str
    tax_label: str
    tax_rate: Decimal
    tax_is_inclusive: bool
    description: str


class IndustryDefinition(BaseModel):
    id: str
    name: str
    description: str
    recommended_template: str


class TemplateAccountItem(BaseModel):
    code: str
    name: str
    type: str  # ASSET, LIABILITY, EQUITY, REVENUE, EXPENSE
    is_postable: bool
    parent_code: Optional[str] = None
    description: Optional[str] = None


class AccountTemplate(BaseModel):
    id: str
    name: str
    industry: str
    country_focus: str
    description: str
    accounts: List[TemplateAccountItem]


# ==============================================================================
# 1. COUNTRY PRESETS (ISO 3166-1 alpha-2)
# ==============================================================================

COUNTRY_PRESETS: Dict[str, CountryPreset] = {
    "PK": CountryPreset(
        code="PK",
        name="Pakistan",
        currency="PKR",
        currency_symbol="Rs",
        currency_name="Pakistani Rupee",
        timezone="Asia/Karachi",
        timezones=["Asia/Karachi"],
        date_format="DD/MM/YYYY",
        number_format="INDIAN_PAKISTANI",
        fiscal_year_start_month=7,  # Standard July-June fiscal year in Pakistan
        fiscal_year_start_day=1,
        accounting_framework="IFRS",  # SECP mandated IFRS / IFRS for SMEs
        tax_label="Sales Tax / GST",
        tax_rate=Decimal("18.00"),  # Standard GST rate
        tax_is_inclusive=False,
        description="Standard Pakistan corporate configuration with July-June fiscal year and IFRS framework.",
    ),
    "US": CountryPreset(
        code="US",
        name="United States",
        currency="USD",
        currency_symbol="$",
        currency_name="US Dollar",
        timezone="America/New_York",
        timezones=[
            "America/New_York",
            "America/Chicago",
            "America/Denver",
            "America/Los_Angeles",
            "America/Phoenix",
            "Pacific/Honolulu",
        ],
        date_format="MM/DD/YYYY",
        number_format="STANDARD",
        fiscal_year_start_month=1,  # Standard Calendar Year
        fiscal_year_start_day=1,
        accounting_framework="US_GAAP",
        tax_label="Sales Tax",
        tax_rate=Decimal("0.00"),
        tax_is_inclusive=False,
        description="US corporate configuration adhering to US GAAP with calendar fiscal year.",
    ),
    "GB": CountryPreset(
        code="GB",
        name="United Kingdom",
        currency="GBP",
        currency_symbol="£",
        currency_name="British Pound Sterling",
        timezone="Europe/London",
        timezones=["Europe/London"],
        date_format="DD/MM/YYYY",
        number_format="STANDARD",
        fiscal_year_start_month=4,  # Standard April-March UK fiscal tax year
        fiscal_year_start_day=1,
        accounting_framework="IFRS",  # FRS 102 / UK IFRS
        tax_label="VAT",
        tax_rate=Decimal("20.00"),  # Standard UK VAT rate
        tax_is_inclusive=False,
        description="UK entity profile with April fiscal year and UK IFRS / FRS 102 compliance preference.",
    ),
    "AE": CountryPreset(
        code="AE",
        name="United Arab Emirates",
        currency="AED",
        currency_symbol="AED",
        currency_name="UAE Dirham",
        timezone="Asia/Dubai",
        timezones=["Asia/Dubai"],
        date_format="DD/MM/YYYY",
        number_format="STANDARD",
        fiscal_year_start_month=1,
        fiscal_year_start_day=1,
        accounting_framework="IFRS",
        tax_label="VAT",
        tax_rate=Decimal("5.00"),  # Standard UAE VAT rate
        tax_is_inclusive=False,
        description="UAE corporate profile with FTA VAT support and IFRS presentation standards.",
    ),
    "SA": CountryPreset(
        code="SA",
        name="Saudi Arabia",
        currency="SAR",
        currency_symbol="SAR",
        currency_name="Saudi Riyal",
        timezone="Asia/Riyadh",
        timezones=["Asia/Riyadh"],
        date_format="DD/MM/YYYY",
        number_format="STANDARD",
        fiscal_year_start_month=1,
        fiscal_year_start_day=1,
        accounting_framework="IFRS",  # SOCPA endorsed IFRS
        tax_label="VAT",
        tax_rate=Decimal("15.00"),  # Standard ZATCA VAT rate
        tax_is_inclusive=False,
        description="Saudi Arabia ZATCA tax-aware profile with SOCPA IFRS reporting framework.",
    ),
    "IN": CountryPreset(
        code="IN",
        name="India",
        currency="INR",
        currency_symbol="₹",
        currency_name="Indian Rupee",
        timezone="Asia/Kolkata",
        timezones=["Asia/Kolkata"],
        date_format="DD/MM/YYYY",
        number_format="INDIAN_PAKISTANI",
        fiscal_year_start_month=4,  # Standard April-March Indian financial year
        fiscal_year_start_day=1,
        accounting_framework="LOCAL",  # Ind AS / ICAI GAAP
        tax_label="GST",
        tax_rate=Decimal("18.00"),  # Standard GST rate
        tax_is_inclusive=False,
        description="India corporate configuration with April-March financial year, Ind AS, and GST support.",
    ),
    "CA": CountryPreset(
        code="CA",
        name="Canada",
        currency="CAD",
        currency_symbol="C$",
        currency_name="Canadian Dollar",
        timezone="America/Toronto",
        timezones=["America/Toronto", "America/Vancouver", "America/Edmonton"],
        date_format="YYYY-MM-DD",
        number_format="STANDARD",
        fiscal_year_start_month=1,
        fiscal_year_start_day=1,
        accounting_framework="IFRS",
        tax_label="GST/HST",
        tax_rate=Decimal("13.00"),
        tax_is_inclusive=False,
        description="Canadian business profile supporting ASPE / IFRS standards.",
    ),
    "AU": CountryPreset(
        code="AU",
        name="Australia",
        currency="AUD",
        currency_symbol="A$",
        currency_name="Australian Dollar",
        timezone="Australia/Sydney",
        timezones=["Australia/Sydney", "Australia/Melbourne", "Australia/Perth"],
        date_format="DD/MM/YYYY",
        number_format="STANDARD",
        fiscal_year_start_month=7,  # July-June Australian fiscal year
        fiscal_year_start_day=1,
        accounting_framework="IFRS",  # AASB / IFRS
        tax_label="GST",
        tax_rate=Decimal("10.00"),
        tax_is_inclusive=False,
        description="Australian corporate profile with July-June tax year and AASB IFRS standard.",
    ),
    "DE": CountryPreset(
        code="DE",
        name="Germany",
        currency="EUR",
        currency_symbol="€",
        currency_name="Euro",
        timezone="Europe/Berlin",
        timezones=["Europe/Berlin"],
        date_format="DD/MM/YYYY",
        number_format="STANDARD",
        fiscal_year_start_month=1,
        fiscal_year_start_day=1,
        accounting_framework="IFRS",
        tax_label="MwSt / VAT",
        tax_rate=Decimal("19.00"),
        tax_is_inclusive=False,
        description="European entity with standard Euro currency and IFRS / HGB reporting parameters.",
    ),
    "SG": CountryPreset(
        code="SG",
        name="Singapore",
        currency="SGD",
        currency_symbol="S$",
        currency_name="Singapore Dollar",
        timezone="Asia/Singapore",
        timezones=["Asia/Singapore"],
        date_format="DD/MM/YYYY",
        number_format="STANDARD",
        fiscal_year_start_month=1,
        fiscal_year_start_day=1,
        accounting_framework="IFRS",  # SFRS(I)
        tax_label="GST",
        tax_rate=Decimal("9.00"),
        tax_is_inclusive=False,
        description="Singapore corporate profile with SFRS(I) compliance framework.",
    ),
}


# ==============================================================================
# 2. BUSINESS INDUSTRIES
# ==============================================================================

BUSINESS_INDUSTRIES: List[IndustryDefinition] = [
    IndustryDefinition(
        id="SAAS_TECH",
        name="SaaS & Technology",
        description="Subscription billings, deferred revenue, cloud infrastructure, R&D engineering, and high-margin software.",
        recommended_template="template_saas_tech",
    ),
    IndustryDefinition(
        id="GENERAL_TRADING",
        name="General Trading & Distribution",
        description="Import/export, wholesale distribution, inventory storage, customs duty, and mercantile trading.",
        recommended_template="template_pakistan_general",
    ),
    IndustryDefinition(
        id="RETAIL",
        name="Retail & Point of Sale",
        description="Store merchandise, card clearing, merchant fees, shop rent, POS cash registers, and physical stock.",
        recommended_template="template_retail_ecommerce",
    ),
    IndustryDefinition(
        id="ECOMMERCE",
        name="E-Commerce & Digital Commerce",
        description="Online storefronts, marketplace fees, shipping & fulfillment, return allowances, and payment gateways.",
        recommended_template="template_retail_ecommerce",
    ),
    IndustryDefinition(
        id="SERVICES",
        name="Professional & Client Services",
        description="Consulting, legal, engineering, agency retainers, direct professional labor, and client reimbursements.",
        recommended_template="template_professional_services",
    ),
    IndustryDefinition(
        id="MANUFACTURING",
        name="Manufacturing & Production",
        description="Raw materials, work-in-process (WIP), finished goods, factory overhead, direct labor, and plant depreciation.",
        recommended_template="template_manufacturing",
    ),
    IndustryDefinition(
        id="RESTAURANT",
        name="Restaurant & Hospitality",
        description="Food & beverage inventory, kitchen consumables, daily POS cash sales, wastage & spoilage, and hospitality staff.",
        recommended_template="template_restaurant_hospitality",
    ),
    IndustryDefinition(
        id="CONSTRUCTION",
        name="Construction & Real Estate",
        description="Job costing, construction in progress, subcontractor retentions, site equipment, and project billing.",
        recommended_template="template_construction",
    ),
    IndustryDefinition(
        id="CUSTOM",
        name="Other / Custom",
        description="General multi-purpose corporate Chart of Accounts suitable for bespoke customization.",
        recommended_template="template_saas_tech",
    ),
]


# ==============================================================================
# 3. CHART OF ACCOUNTS TEMPLATES
# ==============================================================================

COA_TEMPLATES: Dict[str, AccountTemplate] = {
    # 1. Pakistan General Mercantile & Trading Template
    "template_pakistan_general": AccountTemplate(
        id="template_pakistan_general",
        name="Pakistan Mercantile & Trading Chart of Accounts",
        industry="GENERAL_TRADING",
        country_focus="PK",
        description="Comprehensive mercantile chart of accounts modeled on Pakistani corporate trading standards with Cash in Hand, Bank, Sales Tax, and Local Opex.",
        accounts=[
            # Assets
            TemplateAccountItem(code="1000", name="Current Assets", type="ASSET", is_postable=False, description="Header group for short-term assets"),
            TemplateAccountItem(code="1010", name="Cash in Hand (Petty Cash)", type="ASSET", is_postable=True, parent_code="1000", description="Physical currency held at premises"),
            TemplateAccountItem(code="1020", name="Bank Account (Current/PLS)", type="ASSET", is_postable=True, parent_code="1000", description="Scheduled commercial bank operating account"),
            TemplateAccountItem(code="1100", name="Trade Debtors (Accounts Receivable)", type="ASSET", is_postable=True, parent_code="1000", description="Amounts due from credit customers"),
            TemplateAccountItem(code="1200", name="Merchandise Inventory", type="ASSET", is_postable=True, parent_code="1000", description="Trading goods held for resale"),
            TemplateAccountItem(code="1300", name="Advance Income Tax / Withholding", type="ASSET", is_postable=True, parent_code="1000", description="Adjustable withholding tax deducted at source"),
            TemplateAccountItem(code="1500", name="Non-Current Fixed Assets", type="ASSET", is_postable=False, description="Header group for tangible capital assets"),
            TemplateAccountItem(code="1510", name="Office Equipment & Computers", type="ASSET", is_postable=True, parent_code="1500", description="Hardware, printers, and office equipment"),
            TemplateAccountItem(code="1520", name="Furniture & Fixtures", type="ASSET", is_postable=True, parent_code="1500", description="Desks, chairs, and office improvements"),
            TemplateAccountItem(code="1590", name="Accumulated Depreciation", type="ASSET", is_postable=True, parent_code="1500", description="Contra-asset tracking cumulative depreciation"),
            # Liabilities
            TemplateAccountItem(code="2000", name="Current Liabilities", type="LIABILITY", is_postable=False, description="Header group for short-term obligations"),
            TemplateAccountItem(code="2010", name="Trade Creditors (Accounts Payable)", type="LIABILITY", is_postable=True, parent_code="2000", description="Amounts due to commercial suppliers"),
            TemplateAccountItem(code="2020", name="Sales Tax / GST Output Payable", type="LIABILITY", is_postable=True, parent_code="2000", description="FBR/Provincial sales tax collected on sales"),
            TemplateAccountItem(code="2030", name="Accrued Salaries & Wages", type="LIABILITY", is_postable=True, parent_code="2000", description="Earned staff payroll payable at month-end"),
            TemplateAccountItem(code="2500", name="Long-Term Liabilities", type="LIABILITY", is_postable=False, description="Header group for long-term debts"),
            TemplateAccountItem(code="2510", name="Bank Financing / Term Loans", type="LIABILITY", is_postable=True, parent_code="2500", description="Long-term commercial bank borrowing"),
            # Equity
            TemplateAccountItem(code="3000", name="Stockholders' Equity", type="EQUITY", is_postable=False, description="Header group for equity"),
            TemplateAccountItem(code="3010", name="Owner / Share Capital", type="EQUITY", is_postable=True, parent_code="3000", description="Paid-up equity contributed by founders/partners"),
            TemplateAccountItem(code="3100", name="Retained Earnings", type="EQUITY", is_postable=True, parent_code="3000", description="Cumulative undistributed net profit/loss"),
            # Revenue
            TemplateAccountItem(code="4000", name="Operating Revenue", type="REVENUE", is_postable=False, description="Header group for sales income"),
            TemplateAccountItem(code="4010", name="Sales Revenue (Trading Goods)", type="REVENUE", is_postable=True, parent_code="4000", description="Primary commercial sales turnover"),
            TemplateAccountItem(code="4020", name="Services Revenue", type="REVENUE", is_postable=True, parent_code="4000", description="Consulting and professional service fees"),
            # Cost of Sales
            TemplateAccountItem(code="5000", name="Cost of Goods Sold", type="EXPENSE", is_postable=False, description="Header group for direct product costs"),
            TemplateAccountItem(code="5010", name="Purchases & Direct Procurement", type="EXPENSE", is_postable=True, parent_code="5000", description="Cost of wholesale inventory purchased"),
            TemplateAccountItem(code="5020", name="Freight & Custom Clearing Charges", type="EXPENSE", is_postable=True, parent_code="5000", description="Shipping, port charges, and carriage inwards"),
            # Operating Expenses
            TemplateAccountItem(code="6000", name="Operating Expenses", type="EXPENSE", is_postable=False, description="Header group for administrative opex"),
            TemplateAccountItem(code="6010", name="Salaries & Employee Allowances", type="EXPENSE", is_postable=True, parent_code="6000", description="Staff compensation, provident fund, and stipends"),
            TemplateAccountItem(code="6020", name="Office & Warehouse Rent", type="EXPENSE", is_postable=True, parent_code="6000", description="Commercial lease payments"),
            TemplateAccountItem(code="6030", name="Electricity, Gas & Water Utilities", type="EXPENSE", is_postable=True, parent_code="6000", description="Utility bills and generator diesel costs"),
            TemplateAccountItem(code="6040", name="Marketing, Advertising & Branding", type="EXPENSE", is_postable=True, parent_code="6000", description="Promotions, print media, and social advertising"),
            TemplateAccountItem(code="6050", name="Internet, Telecommunications & IT", type="EXPENSE", is_postable=True, parent_code="6000", description="Fiber broadband, phone, and software tools"),
            TemplateAccountItem(code="6060", name="Printing, Stationery & Office Supplies", type="EXPENSE", is_postable=True, parent_code="6000", description="Paper, printer toner, and administrative consumables"),
            TemplateAccountItem(code="6070", name="Audit, Legal & Professional Fees", type="EXPENSE", is_postable=True, parent_code="6000", description="Chartered accountant, compliance, and legal counsel"),
        ],
    ),

    # 2. SaaS & Technology Standard Template
    "template_saas_tech": AccountTemplate(
        id="template_saas_tech",
        name="SaaS & Technology Startup Chart of Accounts",
        industry="SAAS_TECH",
        country_focus="GLOBAL",
        description="Optimized for recurring revenue, customer acquisition cost (CAC), AWS cloud hosting, and software engineering.",
        accounts=[
            TemplateAccountItem(code="1000", name="Current Assets", type="ASSET", is_postable=False),
            TemplateAccountItem(code="1010", name="Operating Checking Account", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1020", name="Stripe / Merchant Clearing Account", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1100", name="Accounts Receivable (B2B Billings)", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1400", name="Prepaid SaaS Subscriptions", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1500", name="Non-Current Assets", type="ASSET", is_postable=False),
            TemplateAccountItem(code="1510", name="Computer Hardware & Laptops", type="ASSET", is_postable=True, parent_code="1500"),
            TemplateAccountItem(code="1590", name="Accumulated Depreciation", type="ASSET", is_postable=True, parent_code="1500"),
            TemplateAccountItem(code="2000", name="Current Liabilities", type="LIABILITY", is_postable=False),
            TemplateAccountItem(code="2010", name="Accounts Payable", type="LIABILITY", is_postable=True, parent_code="2000"),
            TemplateAccountItem(code="2040", name="Deferred Subscription Revenue", type="LIABILITY", is_postable=True, parent_code="2000"),
            TemplateAccountItem(code="3000", name="Stockholders' Equity", type="EQUITY", is_postable=False),
            TemplateAccountItem(code="3010", name="Common Stock / Founder Capital", type="EQUITY", is_postable=True, parent_code="3000"),
            TemplateAccountItem(code="3100", name="Retained Earnings", type="EQUITY", is_postable=True, parent_code="3000"),
            TemplateAccountItem(code="4000", name="Operating Revenue", type="REVENUE", is_postable=False),
            TemplateAccountItem(code="4010", name="SaaS Subscription Revenue (MRR/ARR)", type="REVENUE", is_postable=True, parent_code="4000"),
            TemplateAccountItem(code="4020", name="Professional Services & Setup Fees", type="REVENUE", is_postable=True, parent_code="4000"),
            TemplateAccountItem(code="5000", name="Cost of Goods Sold (Hosting & Support)", type="EXPENSE", is_postable=False),
            TemplateAccountItem(code="5010", name="Cloud Infrastructure (AWS/GCP/Azure)", type="EXPENSE", is_postable=True, parent_code="5000"),
            TemplateAccountItem(code="5020", name="Third-Party APIs & Integration Costs", type="EXPENSE", is_postable=True, parent_code="5000"),
            TemplateAccountItem(code="6000", name="Operating Expenses", type="EXPENSE", is_postable=False),
            TemplateAccountItem(code="6010", name="Engineering & Product Development", type="EXPENSE", is_postable=True, parent_code="6000"),
            TemplateAccountItem(code="6020", name="Sales & Marketing (CAC Advertising)", type="EXPENSE", is_postable=True, parent_code="6000"),
            TemplateAccountItem(code="6030", name="Customer Success & Support Personnel", type="EXPENSE", is_postable=True, parent_code="6000"),
            TemplateAccountItem(code="6040", name="General & Administrative", type="EXPENSE", is_postable=True, parent_code="6000"),
        ],
    ),

    # 3. Retail & E-Commerce Template
    "template_retail_ecommerce": AccountTemplate(
        id="template_retail_ecommerce",
        name="Retail & E-Commerce Chart of Accounts",
        industry="RETAIL",
        country_focus="GLOBAL",
        description="Designed for inventory-centric business models, merchant gateway fees, point-of-sale cash, and warehousing costs.",
        accounts=[
            TemplateAccountItem(code="1000", name="Current Assets", type="ASSET", is_postable=False),
            TemplateAccountItem(code="1010", name="Store Register Cash (POS Float)", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1020", name="Bank Settlement Account", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1200", name="Merchandise Inventory - Finished Goods", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="2000", name="Current Liabilities", type="LIABILITY", is_postable=False),
            TemplateAccountItem(code="2010", name="Trade Vendors Payable", type="LIABILITY", is_postable=True, parent_code="2000"),
            TemplateAccountItem(code="2020", name="Sales Tax / VAT Payable", type="LIABILITY", is_postable=True, parent_code="2000"),
            TemplateAccountItem(code="3000", name="Stockholders' Equity", type="EQUITY", is_postable=False),
            TemplateAccountItem(code="3010", name="Owner's Capital", type="EQUITY", is_postable=True, parent_code="3000"),
            TemplateAccountItem(code="4000", name="Sales Revenue", type="REVENUE", is_postable=False),
            TemplateAccountItem(code="4010", name="Store & Online Retail Sales", type="REVENUE", is_postable=True, parent_code="4000"),
            TemplateAccountItem(code="4090", name="Sales Returns & Customer Refunds", type="REVENUE", is_postable=True, parent_code="4000"),
            TemplateAccountItem(code="5000", name="Cost of Goods Sold", type="EXPENSE", is_postable=False),
            TemplateAccountItem(code="5010", name="Cost of Merchandise Sold", type="EXPENSE", is_postable=True, parent_code="5000"),
            TemplateAccountItem(code="5030", name="Shipping, Packaging & Fulfillment", type="EXPENSE", is_postable=True, parent_code="5000"),
            TemplateAccountItem(code="5040", name="Payment Gateway & Credit Card Fees", type="EXPENSE", is_postable=True, parent_code="5000"),
            TemplateAccountItem(code="6000", name="Operating Expenses", type="EXPENSE", is_postable=False),
            TemplateAccountItem(code="6010", name="Retail Staff Wages", type="EXPENSE", is_postable=True, parent_code="6000"),
            TemplateAccountItem(code="6020", name="Store & Warehouse Lease", type="EXPENSE", is_postable=True, parent_code="6000"),
        ],
    ),

    # 4. Professional & Client Services Template
    "template_professional_services": AccountTemplate(
        id="template_professional_services",
        name="Professional Services & Consulting Chart of Accounts",
        industry="SERVICES",
        country_focus="GLOBAL",
        description="Focused on client billable time, unbilled work in progress, subcontractor fees, and travel expenses.",
        accounts=[
            TemplateAccountItem(code="1000", name="Current Assets", type="ASSET", is_postable=False),
            TemplateAccountItem(code="1010", name="Operating Bank Account", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1020", name="Client Trust / Retainer Account", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1100", name="Accounts Receivable - Client Billings", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="1150", name="Unbilled Work in Progress (WIP)", type="ASSET", is_postable=True, parent_code="1000"),
            TemplateAccountItem(code="2000", name="Current Liabilities", type="LIABILITY", is_postable=False),
            TemplateAccountItem(code="2010", name="Accounts Payable", type="LIABILITY", is_postable=True, parent_code="2000"),
            TemplateAccountItem(code="2040", name="Client Retainers / Unearned Revenue", type="LIABILITY", is_postable=True, parent_code="2000"),
            TemplateAccountItem(code="3000", name="Stockholders' Equity", type="EQUITY", is_postable=False),
            TemplateAccountItem(code="3010", name="Partner / Owner Capital", type="EQUITY", is_postable=True, parent_code="3000"),
            TemplateAccountItem(code="4000", name="Professional Fee Revenue", type="REVENUE", is_postable=False),
            TemplateAccountItem(code="4010", name="Advisory & Consulting Fees", type="REVENUE", is_postable=True, parent_code="4000"),
            TemplateAccountItem(code="4020", name="Project Milestone Billings", type="REVENUE", is_postable=True, parent_code="4000"),
            TemplateAccountItem(code="5000", name="Direct Service Delivery Costs", type="EXPENSE", is_postable=False),
            TemplateAccountItem(code="5010", name="Subcontractor & Specialist Consultant Fees", type="EXPENSE", is_postable=True, parent_code="5000"),
            TemplateAccountItem(code="5020", name="Billable Client Travel & Lodging", type="EXPENSE", is_postable=True, parent_code="5000"),
            TemplateAccountItem(code="6000", name="Administrative & Overhead Expenses", type="EXPENSE", is_postable=False),
            TemplateAccountItem(code="6010", name="Office Staff Salaries", type="EXPENSE", is_postable=True, parent_code="6000"),
            TemplateAccountItem(code="6020", name="Office Lease & Coworking Fees", type="EXPENSE", is_postable=True, parent_code="6000"),
        ],
    ),
}


# ==============================================================================
# 4. CURRENCY & NUMBER FORMATTING UTILITY
# ==============================================================================

CURRENCY_SYMBOLS: Dict[str, str] = {
    "PKR": "Rs",
    "USD": "$",
    "GBP": "£",
    "EUR": "€",
    "AED": "AED",
    "SAR": "SAR",
    "INR": "₹",
    "CAD": "C$",
    "AUD": "A$",
    "SGD": "S$",
    "JPY": "¥",
    "CNY": "¥",
}


def format_indian_pakistani_number(number: Decimal) -> str:
    """
    Formats a Decimal using the South Asian lakh / crore grouping:
    e.g. 1234567.89 -> 12,34,567.89
    """
    sign = "-" if number < 0 else ""
    abs_num = abs(number)
    formatted_dec = f"{abs_num:.2f}"
    int_part, dec_part = formatted_dec.split(".")

    if len(int_part) <= 3:
        return f"{sign}{int_part}.{dec_part}"

    last_three = int_part[-3:]
    remaining = int_part[:-3]

    groups = []
    while len(remaining) > 2:
        groups.insert(0, remaining[-2:])
        remaining = remaining[:-2]
    if remaining:
        groups.insert(0, remaining)

    grouped_int = ",".join(groups) + "," + last_three
    return f"{sign}{grouped_int}.{dec_part}"


def format_currency_amount(
    amount: Optional[Decimal],
    currency: str = "USD",
    number_format: str = "STANDARD",
    show_symbol: bool = True,
) -> str:
    """
    Universal locale-aware monetary amount formatter.
    Respects ISO 4217 currency, symbols, and Indian/Pakistani digit grouping.
    """
    if amount is None:
        return "—"

    symbol = CURRENCY_SYMBOLS.get(currency.upper(), currency.upper()) if show_symbol else ""

    if number_format.upper() == "INDIAN_PAKISTANI":
        num_str = format_indian_pakistani_number(amount)
        if show_symbol:
            return f"{symbol} {num_str}" if len(symbol) > 1 else f"{symbol}{num_str}"
        return num_str
    else:
        num = float(amount)
        if show_symbol:
            prefix = f"{symbol} " if len(symbol) > 1 else symbol
            if num < 0:
                return f"-{prefix}{abs(num):,.2f}"
            return f"{prefix}{num:,.2f}"
        return f"{num:,.2f}"

