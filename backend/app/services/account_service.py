import uuid
from typing import Dict, List, Optional, Set
from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session
from app.models.account import Account, AccountType
from app.models.journal import JournalLine
from app.schemas.account import AccountCreate, AccountUpdate, AccountResponse, AccountTreeResponse

class AccountServiceError(ValueError):
    """Base exception for account service errors."""
    pass

class DuplicateAccountCodeError(AccountServiceError):
    """Raised when an account code already exists for the company."""
    pass

class ParentAccountOwnershipError(AccountServiceError):
    """Raised when the specified parent account belongs to a different company or does not exist."""
    pass

class InactiveParentError(AccountServiceError):
    """Raised when attempting to place an active account under an inactive parent."""
    pass

class CircularReferenceError(AccountServiceError):
    """Raised when a parent assignment creates a cycle in the account hierarchy."""
    pass

class AccountInUseError(AccountServiceError):
    """Raised when attempting to delete an account with transactions or children."""
    pass


def _check_circular_reference(db: Session, account_id: uuid.UUID, proposed_parent_id: uuid.UUID) -> None:
    """Verifies that proposed_parent_id is not already a descendant of account_id."""
    current = proposed_parent_id
    visited: Set[uuid.UUID] = set()

    while current is not None:
        if current == account_id:
            raise CircularReferenceError("Circular account hierarchy detected: an account cannot be a child of its descendant.")
        if current in visited:
            break
        visited.add(current)
        parent_acct = db.get(Account, current)
        current = parent_acct.parent_id if parent_acct else None


def create_account(db: Session, company_id: uuid.UUID, account_in: AccountCreate) -> Account:
    """Create a new account with strict financial validation."""
    # 1. Uniqueness check for code within the same company
    existing = db.execute(
        select(Account).where(
            Account.company_id == company_id,
            Account.code == account_in.code
        )
    ).scalar_one_or_none()
    if existing:
        raise DuplicateAccountCodeError(
            f"Account code '{account_in.code}' already exists for this company."
        )

    # 2. Parent validation
    if account_in.parent_id is not None:
        parent = db.get(Account, account_in.parent_id)
        if not parent or parent.company_id != company_id:
            raise ParentAccountOwnershipError(
                "Parent account does not exist or does not belong to this company."
            )
        
        # Parent and child should share the same major account type
        if parent.type != account_in.type:
            raise AccountServiceError(
                f"Account type mismatch: Child is '{account_in.type.value}' but parent is '{parent.type.value}'."
            )

        if not parent.is_active and account_in.is_active:
            raise InactiveParentError(
                f"Cannot create an active account under inactive parent '{parent.code} - {parent.name}'."
            )

    account = Account(
        company_id=company_id,
        code=account_in.code,
        name=account_in.name,
        type=account_in.type,
        parent_id=account_in.parent_id,
        is_active=account_in.is_active,
        is_postable=account_in.is_postable,
        description=account_in.description,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def get_account(db: Session, company_id: uuid.UUID, account_id: uuid.UUID) -> Optional[Account]:
    """Retrieve account ensuring company ownership."""
    stmt = select(Account).where(
        Account.id == account_id,
        Account.company_id == company_id
    )
    return db.execute(stmt).scalar_one_or_none()


def list_accounts(
    db: Session,
    company_id: uuid.UUID,
    search: Optional[str] = None,
    account_type: Optional[AccountType] = None,
    is_active: Optional[bool] = None,
    is_postable: Optional[bool] = None,
) -> List[AccountResponse]:
    """List and filter accounts with company isolation."""
    query = select(Account).where(Account.company_id == company_id)

    if account_type:
        query = query.where(Account.type == account_type)

    if is_active is not None:
        query = query.where(Account.is_active == is_active)

    if is_postable is not None:
        query = query.where(Account.is_postable == is_postable)

    if search:
        search_pattern = f"%{search.strip()}%"
        query = query.where(
            (Account.code.ilike(search_pattern)) | 
            (Account.name.ilike(search_pattern)) |
            (Account.description.ilike(search_pattern))
        )

    query = query.order_by(Account.code.asc())
    accounts = db.execute(query).scalars().all()

    # Pre-fetch parent names and child counts
    account_map: Dict[uuid.UUID, Account] = {a.id: a for a in accounts}
    child_counts: Dict[uuid.UUID, int] = {}
    for a in accounts:
        if a.parent_id:
            child_counts[a.parent_id] = child_counts.get(a.parent_id, 0) + 1

    responses = []
    for a in accounts:
        parent_obj = account_map.get(a.parent_id) if a.parent_id else None
        responses.append(AccountResponse(
            id=a.id,
            company_id=a.company_id,
            code=a.code,
            name=a.name,
            type=a.type,
            parent_id=a.parent_id,
            is_active=a.is_active,
            is_postable=a.is_postable,
            description=a.description,
            created_at=a.created_at,
            updated_at=a.updated_at,
            parent_code=parent_obj.code if parent_obj else None,
            parent_name=parent_obj.name if parent_obj else None,
            children_count=child_counts.get(a.id, 0),
        ))
    return responses


def update_account(
    db: Session,
    company_id: uuid.UUID,
    account_id: uuid.UUID,
    account_in: AccountUpdate,
) -> Account:
    """Update an existing account with integrity validations."""
    account = get_account(db, company_id, account_id)
    if not account:
        raise AccountServiceError(f"Account {account_id} not found in this company.")

    update_dict = account_in.model_dump(exclude_unset=True)

    # 1. Duplicate code validation if code is changing
    new_code = update_dict.get("code")
    if new_code and new_code != account.code:
        duplicate = db.execute(
            select(Account).where(
                Account.company_id == company_id,
                Account.code == new_code,
                Account.id != account_id,
            )
        ).scalar_one_or_none()
        if duplicate:
            raise DuplicateAccountCodeError(f"Account code '{new_code}' already exists.")

    # 2. Parent hierarchy check
    if "parent_id" in update_dict:
        new_parent_id = update_dict["parent_id"]
        if new_parent_id == account_id:
            raise CircularReferenceError("An account cannot be its own parent.")

        if new_parent_id is not None:
            parent = db.get(Account, new_parent_id)
            if not parent or parent.company_id != company_id:
                raise ParentAccountOwnershipError("Parent account does not belong to this company.")

            # Validate type match
            effective_type = update_dict.get("type", account.type)
            if parent.type != effective_type:
                raise AccountServiceError(
                    f"Account type mismatch: Child is '{effective_type.value}' but parent is '{parent.type.value}'."
                )

            effective_is_active = update_dict.get("is_active", account.is_active)
            if not parent.is_active and effective_is_active:
                raise InactiveParentError("Cannot assign an active account to an inactive parent.")

            _check_circular_reference(db, account_id, new_parent_id)

    # 3. Inactive check: if deactivating, check active children
    if update_dict.get("is_active") is False and account.is_active:
        active_children = db.execute(
            select(func.count(Account.id)).where(
                Account.parent_id == account_id,
                Account.is_active == True
            )
        ).scalar() or 0
        if active_children > 0:
            raise InactiveParentError(
                f"Cannot deactivate account '{account.code}' because it has {active_children} active child accounts. Please deactivate child accounts first."
            )

    for field, val in update_dict.items():
        setattr(account, field, val)

    db.commit()
    db.refresh(account)
    return account


def delete_account(db: Session, company_id: uuid.UUID, account_id: uuid.UUID) -> None:
    """Safely delete or reject if account is referenced by children or journals."""
    account = get_account(db, company_id, account_id)
    if not account:
        raise AccountServiceError(f"Account {account_id} not found in this company.")

    # Check child accounts
    child_count = db.execute(
        select(func.count(Account.id)).where(Account.parent_id == account_id)
    ).scalar() or 0
    if child_count > 0:
        raise AccountInUseError(f"Cannot delete account '{account.code}' because it has {child_count} child account(s).")

    # Check journal lines
    lines_count = db.execute(
        select(func.count(JournalLine.id)).where(JournalLine.account_id == account_id)
    ).scalar() or 0
    if lines_count > 0:
        raise AccountInUseError(
            f"Cannot delete account '{account.code}' because it has {lines_count} journal transaction line(s). Deactivate it instead."
        )

    db.delete(account)
    db.commit()


def get_account_tree(db: Session, company_id: uuid.UUID) -> List[AccountTreeResponse]:
    """Return accounts organized as a nested hierarchy."""
    all_accounts = db.execute(
        select(Account)
        .where(Account.company_id == company_id)
        .order_by(Account.code.asc())
    ).scalars().all()

    # Build node map
    node_map: Dict[uuid.UUID, AccountTreeResponse] = {}
    for a in all_accounts:
        node_map[a.id] = AccountTreeResponse(
            id=a.id,
            company_id=a.company_id,
            code=a.code,
            name=a.name,
            type=a.type,
            parent_id=a.parent_id,
            is_active=a.is_active,
            is_postable=a.is_postable,
            description=a.description,
            created_at=a.created_at,
            updated_at=a.updated_at,
            children=[],
        )

    root_nodes: List[AccountTreeResponse] = []
    for a in all_accounts:
        node = node_map[a.id]
        if a.parent_id and a.parent_id in node_map:
            node_map[a.parent_id].children.append(node)
        else:
            root_nodes.append(node)

    return root_nodes


def seed_default_chart_of_accounts(db: Session, company_id: uuid.UUID) -> int:
    """Seed realistic standard GAAP / IFRS SaaS demo chart of accounts."""
    existing_count = db.execute(
        select(func.count(Account.id)).where(Account.company_id == company_id)
    ).scalar() or 0

    if existing_count > 0:
        return existing_count

    # Template definitions: code, name, type, parent_code, is_postable, description
    accounts_data = [
        # --- ASSETS (1000s) ---
        ("1000", "Current Assets", AccountType.ASSET, None, False, "Header for short-term liquid assets"),
        ("1010", "Cash on Hand", AccountType.ASSET, "1000", True, "Physical currency and petty cash reserves"),
        ("1020", "Silicon Valley Bank - Operating Checking", AccountType.ASSET, "1000", True, "Primary operational checking account for vendor and payroll payments"),
        ("1030", "Chase Treasury - Money Market", AccountType.ASSET, "1000", True, "Interest-bearing liquid reserves and short-term treasury investments"),
        ("1100", "Accounts Receivable", AccountType.ASSET, "1000", True, "Uncollected customer invoices for software contracts"),
        ("1110", "Allowance for Doubtful Accounts", AccountType.ASSET, "1000", True, "Contra-asset estimate for uncollectible customer balances"),
        ("1200", "Prepaid Expenses", AccountType.ASSET, "1000", True, "Prepaid software licenses, insurance, and annual subscriptions"),
        ("1500", "Non-Current Assets", AccountType.ASSET, None, False, "Header for long-term tangible and intangible assets"),
        ("1510", "Computer Equipment & Servers", AccountType.ASSET, "1500", True, "Laptops, workstations, and server hardware"),
        ("1520", "Accumulated Depreciation - Equipment", AccountType.ASSET, "1500", True, "Contra-asset for cumulative equipment depreciation"),
        ("1600", "Capitalized Software Development", AccountType.ASSET, "1500", True, "Capitalized internal development costs for core SaaS platform"),

        # --- LIABILITIES (2000s) ---
        ("2000", "Current Liabilities", AccountType.LIABILITY, None, False, "Header for obligations due within 12 months"),
        ("2010", "Accounts Payable", AccountType.LIABILITY, "2000", True, "Unpaid vendor bills and supplier invoices"),
        ("2020", "Accrued Payroll & Bonuses", AccountType.LIABILITY, "2000", True, "Earned but unpaid employee wages, payroll taxes, and bonuses"),
        ("2030", "Corporate Credit Card Payable", AccountType.LIABILITY, "2000", True, "Ramp / Brex card outstanding balances"),
        ("2100", "Deferred Revenue - Short Term", AccountType.LIABILITY, "2000", True, "Unearned subscription revenue collected in advance for annual contracts"),
        ("2500", "Long-Term Liabilities", AccountType.LIABILITY, None, False, "Header for debt and obligations due beyond 12 months"),
        ("2510", "Venture Debt Term Loan", AccountType.LIABILITY, "2500", True, "Principal balance on long-term venture debt facility"),

        # --- EQUITY (3000s) ---
        ("3000", "Stockholders' Equity", AccountType.EQUITY, None, False, "Header for net worth and owner investments"),
        ("3010", "Common Stock", AccountType.EQUITY, "3000", True, "Par value of issued common voting shares"),
        ("3020", "Preferred Stock - Series A", AccountType.EQUITY, "3000", True, "Series A institutional preferred shares"),
        ("3030", "Additional Paid-In Capital", AccountType.EQUITY, "3000", True, "Capital invested above par value"),
        ("3100", "Retained Earnings", AccountType.EQUITY, "3000", True, "Cumulative net income or loss from prior periods"),

        # --- REVENUE (4000s) ---
        ("4000", "Gross Revenue", AccountType.REVENUE, None, False, "Header for all operating revenue streams"),
        ("4010", "SaaS Platform Subscriptions", AccountType.REVENUE, "4000", True, "Recurring monthly and annual cloud subscription revenue"),
        ("4020", "Enterprise Implementation & Services", AccountType.REVENUE, "4000", True, "Professional onboarding, architecture consulting, and custom integration fees"),
        ("4030", "API Consumption & Overage Charges", AccountType.REVENUE, "4000", True, "Usage-based tier overage fees and metered API calls"),
        ("4900", "Interest Income", AccountType.REVENUE, "4000", True, "Interest earned on high-yield cash and treasury instruments"),

        # --- EXPENSES (5000s & 6000s) ---
        ("5000", "Cost of Goods Sold (COGS)", AccountType.EXPENSE, None, False, "Header for direct costs required to deliver the software service"),
        ("5010", "Cloud Infrastructure (AWS / GCP)", AccountType.EXPENSE, "5000", True, "Compute, storage, bandwidth, and database hosting bills"),
        ("5020", "Third-Party Developer APIs & Tools", AccountType.EXPENSE, "5000", True, "Direct embedded services such as Stripe, Twilio, OpenAI, and Auth0"),
        ("5030", "Customer Support & Reliability Engineering", AccountType.EXPENSE, "5000", True, "Direct technical support engineers and DevOps team salaries"),
        ("6000", "Operating Expenses (OPEX)", AccountType.EXPENSE, None, False, "Header for SG&A and research expenditures"),
        ("6010", "R&D - Software Engineering Salaries", AccountType.EXPENSE, "6000", True, "Engineering, product management, and QA payroll"),
        ("6020", "Sales & Marketing Salaries", AccountType.EXPENSE, "6000", True, "Account executive, SDR, and marketing team compensation"),
        ("6030", "Paid Performance Advertising", AccountType.EXPENSE, "6000", True, "Search engine, LinkedIn, and conference sponsorships"),
        ("6040", "Executive & Administrative Salaries", AccountType.EXPENSE, "6000", True, "General management, legal, and finance team compensation"),
        ("6050", "Software Subscriptions & Tooling", AccountType.EXPENSE, "6000", True, "Internal SaaS tools: Slack, GitHub, Jira, Figma, Google Workspace"),
        ("6060", "Office Rent & Utilities", AccountType.EXPENSE, "6000", True, "Physical headquarters lease and coworking spaces"),
        ("6070", "Legal, Audit & Accounting Fees", AccountType.EXPENSE, "6000", True, "CPA tax filing, audit fees, and external corporate counsel"),
        ("6080", "Depreciation Expense", AccountType.EXPENSE, "6000", True, "Monthly depreciation charge on physical hardware"),
    ]

    code_to_account: Dict[str, Account] = {}

    # Pass 1: create headers (parent_code is None)
    for code, name, acct_type, parent_code, is_postable, desc in accounts_data:
        if parent_code is None:
            acct = Account(
                company_id=company_id,
                code=code,
                name=name,
                type=acct_type,
                parent_id=None,
                is_active=True,
                is_postable=is_postable,
                description=desc
            )
            db.add(acct)
            code_to_account[code] = acct

    db.flush()

    # Pass 2: create child accounts with parent FK
    for code, name, acct_type, parent_code, is_postable, desc in accounts_data:
        if parent_code is not None:
            parent = code_to_account.get(parent_code)
            acct = Account(
                company_id=company_id,
                code=code,
                name=name,
                type=acct_type,
                parent_id=parent.id if parent else None,
                is_active=True,
                is_postable=is_postable,
                description=desc
            )
            db.add(acct)
            code_to_account[code] = acct

    db.commit()
    return len(accounts_data)

