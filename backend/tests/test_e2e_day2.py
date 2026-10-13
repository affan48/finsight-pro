import uuid
from decimal import Decimal
from fastapi.testclient import TestClient
from app.main import app

def test_full_day2_e2e_accounting_workflow():
    client = TestClient(app)

    # 1. Get current company
    company_res = client.get("/api/v1/companies/current")
    assert company_res.status_code == 200
    company_id = company_res.json()["id"]

    # 2. Seed demo accounts if not already seeded
    seed_res = client.post("/api/v1/accounts/seed")
    assert seed_res.status_code == 200

    # 3. Get postable accounts for Cash and Common Stock
    accounts_res = client.get("/api/v1/accounts?is_postable=true")
    assert accounts_res.status_code == 200
    accounts = accounts_res.json()
    cash_acct = next((a for a in accounts if a["code"] == "1010"), None)
    stock_acct = next((a for a in accounts if a["code"] == "3010"), None)
    rev_acct = next((a for a in accounts if a["code"] == "4010"), None)

    assert cash_acct is not None, "Cash account 1010 missing"
    assert stock_acct is not None, "Stock account 3010 missing"

    # 4. Check initial ledger for Cash
    init_ledger = client.get(f"/api/v1/ledger/accounts/{cash_acct['id']}")
    assert init_ledger.status_code == 200
    init_cash_bal = Decimal(str(init_ledger.json()["closing_balance"]))

    # 5. Create a DRAFT Journal Entry
    draft_payload = {
        "date": "2026-10-14",
        "description": "Initial Capital Contribution from Founders",
        "reference": "FOUNDER-CONTRIB-01",
        "auto_post": False,
        "lines": [
            {
                "account_id": cash_acct["id"],
                "description": "Cash deposited to operating account",
                "debit": "15000.0000",
                "credit": "0.0000",
                "line_number": 1
            },
            {
                "account_id": stock_acct["id"],
                "description": "Issuance of Common Stock",
                "debit": "0.0000",
                "credit": "15000.0000",
                "line_number": 2
            }
        ]
    }
    create_res = client.post("/api/v1/journal-entries", json=draft_payload)
    assert create_res.status_code == 201, create_res.text
    draft_entry = create_res.json()
    assert draft_entry["status"] == "DRAFT"
    journal_id = draft_entry["id"]

    # 6. Verify General Ledger still omits DRAFT entry
    ledger_after_draft = client.get(f"/api/v1/ledger/accounts/{cash_acct['id']}").json()
    assert Decimal(str(ledger_after_draft["closing_balance"])) == init_cash_bal, "Draft must NOT affect ledger"

    # 7. Post the entry to General Ledger
    post_res = client.post(f"/api/v1/journal-entries/{journal_id}/post", json={"posted_by": "Senior Accountant"})
    assert post_res.status_code == 200, post_res.text
    posted_entry = post_res.json()
    assert posted_entry["status"] == "POSTED"
    assert posted_entry["posted_by"] == "Senior Accountant"
    assert posted_entry["posted_at"] is not None

    # 8. Verify General Ledger reflects the POSTED transaction
    ledger_after_post = client.get(f"/api/v1/ledger/accounts/{cash_acct['id']}").json()
    expected_cash_bal = init_cash_bal + Decimal("15000.0000")
    assert Decimal(str(ledger_after_post["closing_balance"])) == expected_cash_bal
    assert any(tx["journal_entry_id"] == journal_id for tx in ledger_after_post["transactions"])

    # 9. Verify posted immutability: Cannot edit or delete posted entry
    edit_res = client.put(f"/api/v1/journal-entries/{journal_id}", json={"description": "Hacked memo"})
    assert edit_res.status_code == 409
    assert "immutable" in edit_res.json()["detail"].lower()

    del_res = client.delete(f"/api/v1/journal-entries/{journal_id}")
    assert del_res.status_code == 409
    assert "immutable" in del_res.json()["detail"].lower()


    # 10. Verify duplicate posting prevention
    dup_post_res = client.post(f"/api/v1/journal-entries/{journal_id}/post", json={})
    assert dup_post_res.status_code == 409
    assert "already posted" in dup_post_res.json()["detail"].lower()

    # 11. Reverse the journal entry
    rev_res = client.post(
        f"/api/v1/journal-entries/{journal_id}/reverse",
        json={"date": "2026-10-14", "description": "Voiding founder contribution due to account change"}
    )
    assert rev_res.status_code == 201, rev_res.text
    reversal_entry = rev_res.json()
    assert reversal_entry["status"] == "POSTED"
    assert reversal_entry["reversal_of_id"] == journal_id

    # 12. Verify original entry is now flagged as reversed
    refetched_orig = client.get(f"/api/v1/journal-entries/{journal_id}").json()
    assert refetched_orig["is_reversed"] is True
    assert refetched_orig["reversed_by_id"] == reversal_entry["id"]

    # 13. Verify General Ledger running balance offsets back to init_cash_bal
    ledger_after_reversal = client.get(f"/api/v1/ledger/accounts/{cash_acct['id']}").json()
    assert Decimal(str(ledger_after_reversal["closing_balance"])) == init_cash_bal

    # 14. Verify duplicate reversal prevention
    dup_rev_res = client.post(f"/api/v1/journal-entries/{journal_id}/reverse", json={})
    assert dup_rev_res.status_code == 409
    assert "already been reversed" in dup_rev_res.json()["detail"].lower()



    print("All Day 2 E2E Accounting Scenarios PASSED successfully!")

if __name__ == "__main__":
    test_full_day2_e2e_accounting_workflow()
