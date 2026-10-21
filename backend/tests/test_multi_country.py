"""
FinSight Pro — Multi-Country / International Configuration Tests
Tests for country presets, currency formatting, fiscal year config,
COA templates, and base currency protection.
"""
import pytest
from fastapi.testclient import TestClient
from decimal import Decimal
from backend.app.core.internationalization import (
    COUNTRY_PRESETS,
    BUSINESS_INDUSTRIES,
    COA_TEMPLATES,
    format_currency_amount,
    format_indian_pakistani_number,
)


# ─────────────────────────────────────────────────────────────────────────────
# 1. COUNTRY PRESETS API
# ─────────────────────────────────────────────────────────────────────────────

class TestCountryPresetsAPI:
    def test_get_country_presets_returns_all(self, client: TestClient):
        resp = client.get("/api/v1/companies/presets")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        codes = [p["code"] for p in data]
        for expected in ["PK", "US", "GB", "AE", "SA", "IN"]:
            assert expected in codes

    def test_pakistan_preset_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/presets")
        pk = next(p for p in resp.json() if p["code"] == "PK")
        assert pk["currency"] == "PKR"
        assert pk["currency_symbol"] == "Rs"
        assert pk["timezone"] == "Asia/Karachi"
        assert pk["fiscal_year_start_month"] == 7
        assert pk["number_format"] == "INDIAN_PAKISTANI"
        assert pk["accounting_framework"] == "IFRS"
        assert pk["date_format"] == "DD/MM/YYYY"

    def test_us_preset_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/presets")
        us = next(p for p in resp.json() if p["code"] == "US")
        assert us["currency"] == "USD"
        assert us["fiscal_year_start_month"] == 1
        assert us["number_format"] == "STANDARD"
        assert us["date_format"] == "MM/DD/YYYY"
        assert us["accounting_framework"] == "US_GAAP"

    def test_india_preset_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/presets")
        india = next(p for p in resp.json() if p["code"] == "IN")
        assert india["currency"] == "INR"
        assert india["currency_symbol"] == "₹"
        assert india["fiscal_year_start_month"] == 4
        assert india["number_format"] == "INDIAN_PAKISTANI"

    def test_uae_preset_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/presets")
        ae = next(p for p in resp.json() if p["code"] == "AE")
        assert ae["currency"] == "AED"
        assert ae["tax_label"] == "VAT"

    def test_uk_preset_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/presets")
        gb = next(p for p in resp.json() if p["code"] == "GB")
        assert gb["currency"] == "GBP"
        assert gb["currency_symbol"] == "£"
        assert gb["fiscal_year_start_month"] == 4

    def test_saudi_preset_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/presets")
        sa = next(p for p in resp.json() if p["code"] == "SA")
        assert sa["currency"] == "SAR"
        assert sa["timezone"] == "Asia/Riyadh"


# ─────────────────────────────────────────────────────────────────────────────
# 2. BUSINESS INDUSTRIES API
# ─────────────────────────────────────────────────────────────────────────────

class TestBusinessIndustriesAPI:
    def test_get_industries_returns_list(self, client: TestClient):
        resp = client.get("/api/v1/companies/industries")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) >= 6

    def test_industry_has_required_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/industries")
        for industry in resp.json():
            assert "id" in industry
            assert "name" in industry
            assert "description" in industry
            assert "recommended_template" in industry

    def test_saas_tech_industry_exists(self, client: TestClient):
        resp = client.get("/api/v1/companies/industries")
        ids = [i["id"] for i in resp.json()]
        assert "SAAS_TECH" in ids

    def test_general_trading_industry_exists(self, client: TestClient):
        resp = client.get("/api/v1/companies/industries")
        ids = [i["id"] for i in resp.json()]
        assert "GENERAL_TRADING" in ids


# ─────────────────────────────────────────────────────────────────────────────
# 3. COA TEMPLATES API
# ─────────────────────────────────────────────────────────────────────────────

class TestCoaTemplatesAPI:
    def test_get_templates_returns_list(self, client: TestClient):
        resp = client.get("/api/v1/companies/templates")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) >= 2

    def test_template_has_required_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/templates")
        for tpl in resp.json():
            assert "id" in tpl
            assert "name" in tpl
            assert "industry" in tpl
            assert "country_focus" in tpl
            assert "description" in tpl
            assert "total_accounts" in tpl

    def test_pakistan_template_exists(self, client: TestClient):
        resp = client.get("/api/v1/companies/templates")
        ids = [t["id"] for t in resp.json()]
        assert "template_pakistan_general" in ids

    def test_saas_template_exists(self, client: TestClient):
        resp = client.get("/api/v1/companies/templates")
        ids = [t["id"] for t in resp.json()]
        assert "template_saas_tech" in ids

    def test_template_preview_returns_accounts(self, client: TestClient):
        resp = client.get("/api/v1/companies/templates/template_pakistan_general/preview")
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert isinstance(data["items"], list)
        assert len(data["items"]) > 0
        assert "existing_accounts_count" in data
        assert "missing_accounts_to_add" in data

    def test_template_preview_invalid_id_returns_404(self, client: TestClient):
        resp = client.get("/api/v1/companies/templates/nonexistent_template_xyz/preview")
        assert resp.status_code == 404

    def test_template_apply_adds_accounts(self, client: TestClient):
        # Preview first to see counts
        preview_resp = client.get("/api/v1/companies/templates/template_saas_tech/preview")
        assert preview_resp.status_code == 200

        # Apply
        apply_resp = client.post("/api/v1/companies/templates/template_saas_tech/apply")
        assert apply_resp.status_code == 200
        result = apply_resp.json()
        assert "added_count" in result
        assert "skipped_count" in result
        assert result["added_count"] >= 0

    def test_template_apply_is_idempotent(self, client: TestClient):
        # First apply
        client.post("/api/v1/companies/templates/template_retail_ecommerce/apply")
        # Second apply — all should be skipped
        resp = client.post("/api/v1/companies/templates/template_retail_ecommerce/apply")
        assert resp.status_code == 200
        result = resp.json()
        assert result["added_count"] == 0

    def test_template_apply_invalid_id_returns_404(self, client: TestClient):
        resp = client.post("/api/v1/companies/templates/nonexistent_xyz/apply")
        assert resp.status_code == 404


# ─────────────────────────────────────────────────────────────────────────────
# 4. COMPANY MULTI-COUNTRY SETTINGS
# ─────────────────────────────────────────────────────────────────────────────

class TestCompanyMultiCountrySettings:
    def test_company_has_country_field(self, client: TestClient):
        resp = client.get("/api/v1/companies/current")
        assert resp.status_code == 200
        data = resp.json()
        assert "country" in data

    def test_company_has_all_new_fields(self, client: TestClient):
        resp = client.get("/api/v1/companies/current")
        data = resp.json()
        for field in ["country", "date_format", "number_format", "fiscal_year_start_day",
                       "accounting_framework", "industry", "tax_label", "tax_rate", "tax_is_inclusive"]:
            assert field in data, f"Missing field: {field}"

    def test_update_company_country_to_pakistan(self, client: TestClient):
        resp = client.put("/api/v1/companies/current", json={
            "country": "PK",
            "currency": "PKR",
            "timezone": "Asia/Karachi",
            "number_format": "INDIAN_PAKISTANI",
            "date_format": "DD/MM/YYYY",
            "fiscal_year_start_month": 7,
            "accounting_framework": "IFRS",
            "tax_label": "Sales Tax / GST",
            "tax_rate": "18.00",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["country"] == "PK"
        assert data["currency"] == "PKR"
        assert data["number_format"] == "INDIAN_PAKISTANI"

    def test_update_company_country_to_uae(self, client: TestClient):
        resp = client.put("/api/v1/companies/current", json={
            "country": "AE",
            "currency": "AED",
            "timezone": "Asia/Dubai",
            "accounting_framework": "IFRS",
            "tax_label": "VAT",
            "tax_rate": "5.00",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["country"] == "AE"
        assert data["currency"] == "AED"

    def test_update_company_industry(self, client: TestClient):
        resp = client.put("/api/v1/companies/current", json={"industry": "GENERAL_TRADING"})
        assert resp.status_code == 200
        assert resp.json()["industry"] == "GENERAL_TRADING"

    def test_update_company_accounting_framework(self, client: TestClient):
        resp = client.put("/api/v1/companies/current", json={"accounting_framework": "IFRS"})
        assert resp.status_code == 200
        assert resp.json()["accounting_framework"] == "IFRS"

    def test_update_company_fiscal_year_day(self, client: TestClient):
        resp = client.put("/api/v1/companies/current", json={"fiscal_year_start_day": 1})
        assert resp.status_code == 200
        assert resp.json()["fiscal_year_start_day"] == 1

    def test_update_tax_settings(self, client: TestClient):
        resp = client.put("/api/v1/companies/current", json={
            "tax_label": "GST",
            "tax_rate": "17.00",
            "tax_is_inclusive": False,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["tax_label"] == "GST"
        assert data["tax_is_inclusive"] is False


# ─────────────────────────────────────────────────────────────────────────────
# 5. CURRENCY FORMATTING UNIT TESTS
# ─────────────────────────────────────────────────────────────────────────────

class TestCurrencyFormatting:
    def test_standard_format_large_amount(self):
        result = format_currency_amount(Decimal("1234567.89"), "USD", "STANDARD")
        assert "1,234,567.89" in result
        assert "$" in result

    def test_indian_pakistani_format_lakh(self):
        result = format_indian_pakistani_number(Decimal("1234567.89"))
        assert result == "12,34,567.89"

    def test_indian_pakistani_format_crore(self):
        result = format_indian_pakistani_number(Decimal("12345678.00"))
        assert result == "1,23,45,678.00"

    def test_indian_pakistani_format_small(self):
        result = format_indian_pakistani_number(Decimal("999.50"))
        assert result == "999.50"

    def test_indian_pakistani_format_thousands(self):
        result = format_indian_pakistani_number(Decimal("12345.67"))
        assert result == "12,345.67"

    def test_pkr_currency_symbol(self):
        result = format_currency_amount(Decimal("50000"), "PKR", "INDIAN_PAKISTANI")
        assert "Rs" in result
        assert "50,000.00" in result

    def test_inr_currency_symbol(self):
        result = format_currency_amount(Decimal("100000"), "INR", "INDIAN_PAKISTANI")
        assert "₹" in result
        assert "1,00,000.00" in result

    def test_gbp_currency_symbol(self):
        result = format_currency_amount(Decimal("10000"), "GBP", "STANDARD")
        assert "£" in result
        assert "10,000.00" in result

    def test_negative_amount_standard(self):
        result = format_currency_amount(Decimal("-5000.00"), "USD", "STANDARD")
        assert "-" in result
        assert "5,000.00" in result

    def test_zero_amount(self):
        result = format_currency_amount(Decimal("0.00"), "USD", "STANDARD")
        assert "0.00" in result

    def test_none_amount_returns_dash(self):
        result = format_currency_amount(None, "USD", "STANDARD")
        assert result == "—"

    def test_no_symbol_mode(self):
        result = format_currency_amount(Decimal("1000"), "USD", "STANDARD", show_symbol=False)
        assert "$" not in result
        assert "1,000.00" in result


# ─────────────────────────────────────────────────────────────────────────────
# 6. COUNTRY PRESET DATA INTEGRITY
# ─────────────────────────────────────────────────────────────────────────────

class TestCountryPresetDataIntegrity:
    def test_all_presets_have_required_fields(self):
        for code, preset in COUNTRY_PRESETS.items():
            assert preset.code == code
            assert len(preset.currency) == 3
            assert preset.fiscal_year_start_month in range(1, 13)
            assert preset.fiscal_year_start_day in range(1, 32)
            assert preset.number_format in ("STANDARD", "INDIAN_PAKISTANI")

    def test_pk_july_fiscal_year(self):
        assert COUNTRY_PRESETS["PK"].fiscal_year_start_month == 7

    def test_in_april_fiscal_year(self):
        assert COUNTRY_PRESETS["IN"].fiscal_year_start_month == 4

    def test_gb_april_fiscal_year(self):
        assert COUNTRY_PRESETS["GB"].fiscal_year_start_month == 4

    def test_us_january_fiscal_year(self):
        assert COUNTRY_PRESETS["US"].fiscal_year_start_month == 1

    def test_ae_january_fiscal_year(self):
        assert COUNTRY_PRESETS["AE"].fiscal_year_start_month == 1

    def test_pk_in_use_indian_pakistani_format(self):
        assert COUNTRY_PRESETS["PK"].number_format == "INDIAN_PAKISTANI"
        assert COUNTRY_PRESETS["IN"].number_format == "INDIAN_PAKISTANI"

    def test_all_industries_have_recommended_template(self):
        for industry in BUSINESS_INDUSTRIES:
            assert industry.recommended_template, f"Industry {industry.id} missing recommended_template"
