"""
Chart of Accounts Template Service
Provides previewing and additive application of industry & country-specific COA templates.
"""
import uuid
from typing import Dict, List, Any
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.company import Company
from app.models.account import Account, AccountType
from app.core.internationalization import COA_TEMPLATES, AccountTemplate, TemplateAccountItem


def get_template(template_id: str) -> AccountTemplate:
    if template_id not in COA_TEMPLATES:
        raise ValueError(f"Template '{template_id}' not found. Available: {list(COA_TEMPLATES.keys())}")
    return COA_TEMPLATES[template_id]


def list_templates() -> List[Dict[str, Any]]:
    return [
        {
            "id": t.id,
            "name": t.name,
            "industry": t.industry,
            "country_focus": t.country_focus,
            "description": t.description,
            "total_accounts": len(t.accounts),
        }
        for t in COA_TEMPLATES.values()
    ]


def preview_template_against_company(db: Session, company_id: uuid.UUID, template_id: str) -> Dict[str, Any]:
    template = get_template(template_id)

    # Fetch existing company accounts
    existing_accounts = db.execute(
        select(Account).where(Account.company_id == company_id)
    ).scalars().all()
    existing_codes = {a.code for a in existing_accounts}

    items = []
    missing_count = 0
    existing_count = 0

    for item in template.accounts:
        already_exists = item.code in existing_codes
        if already_exists:
            existing_count += 1
            action = "SKIP (Already Present)"
        else:
            missing_count += 1
            action = "ADD (New Account)"

        items.append({
            "code": item.code,
            "name": item.name,
            "type": item.type,
            "is_postable": item.is_postable,
            "parent_code": item.parent_code,
            "description": item.description,
            "already_exists": already_exists,
            "exists_in_company": already_exists,
            "action": action,
        })

    return {
        "template_id": template.id,
        "template_name": template.name,
        "industry": template.industry,
        "country_focus": template.country_focus,
        "description": template.description,
        "total_template_accounts": len(template.accounts),
        "existing_accounts_count": existing_count,
        "existing_count": existing_count,
        "missing_accounts_to_add": missing_count,
        "new_count": missing_count,
        "items": items,
        "accounts": items,
    }


def apply_template_to_company(db: Session, company_id: uuid.UUID, template_id: str) -> Dict[str, Any]:
    """
    Safely and additively applies missing accounts from a template to the company.
    Existing accounts and journal entries are strictly preserved and never overwritten.
    """
    template = get_template(template_id)

    # 1. Fetch current accounts
    existing = db.execute(
        select(Account).where(Account.company_id == company_id)
    ).scalars().all()
    code_to_account: Dict[str, Account] = {a.code: a for a in existing}

    added_codes = []
    skipped_codes = []

    # Sort template items: headers first (parent_code is None) to ensure parent accounts exist
    sorted_accounts = sorted(template.accounts, key=lambda x: (x.parent_code is not None, x.code))

    for item in sorted_accounts:
        if item.code in code_to_account:
            skipped_codes.append(item.code)
            continue

        # Resolve parent ID if parent_code specified
        parent_id = None
        if item.parent_code:
            parent_acct = code_to_account.get(item.parent_code)
            if parent_acct:
                parent_id = parent_acct.id

        # Map type string to AccountType enum
        acct_type = AccountType(item.type)

        new_acct = Account(
            company_id=company_id,
            code=item.code,
            name=item.name,
            type=acct_type,
            parent_id=parent_id,
            is_active=True,
            is_postable=item.is_postable,
            description=item.description,
        )
        db.add(new_acct)
        db.flush()
        db.refresh(new_acct)

        code_to_account[item.code] = new_acct
        added_codes.append(item.code)

    db.commit()

    return {
        "template_id": template.id,
        "template_name": template.name,
        "total_processed": len(template.accounts),
        "added_count": len(added_codes),
        "accounts_added": len(added_codes),
        "skipped_count": len(skipped_codes),
        "accounts_skipped": len(skipped_codes),
        "added_codes": added_codes,
        "skipped_codes": skipped_codes,
        "message": f"Successfully added {len(added_codes)} accounts, skipped {len(skipped_codes)} existing.",
    }

