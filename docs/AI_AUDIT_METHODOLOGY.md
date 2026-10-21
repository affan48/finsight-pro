# AI Audit Methodology – LedgerLens

---

## Purpose
Provide a transparent, step‑by‑step description of how **LedgerLens** discovers, classifies, and manages audit findings. The methodology is fully deterministic, auditable, and complies with university research standards.

## 1. Scan Trigger
- **Endpoint**: `POST /api/v1/audit/scan`
- Input: optional `company_id`, `as_of_date`, filter scope (accounts, date range).
- The service creates an `AuditScan` record with a UUID, timestamp, and runtime metadata.

## 2. Rule Engine Execution (Deterministic Layer)
The engine runs six core checks on **posted** journal entries only:
| Rule | Description | Mathematical Basis |
|------|-------------|--------------------|
| Duplicate Transaction Detection | Identifies identical `date`, `debit_account`, `credit_account`, `amount`, and `reference` fields across distinct journal IDs. | Equality of tuple components.
| IQR / MAD Outlier Detection | Calculates median, IQR, and MAD for absolute transaction amounts per account. Flags amounts > `Q3 + 1.5*IQR` *or* > `median + 3*MAD`. | Robust statistics (non‑parametric).
| Posting Frequency Spike | Computes daily posting count per account. Flags days where count > `3 * average_daily_count`. | Z‑like threshold using mean.
| Round‑Amount Clustering | Detects amounts ending with three consecutive zeros (e.g., `12,000`). | Modulo `% 1000 == 0`.
| Unusual Reversal Timing | Flags reversal entries posted > 30 days after the original entry without a `reversal_of` reference. | Date difference calculation.
| Period‑End Concentration | Measures transaction volume in the final 72 hours of a reporting period; flags if volume exceeds `2 * average_daily_volume`. | Time‑window aggregation.

## 3. Layered Anomaly Detection
- **Layer 1** – Strict rule violations (binary pass/fail).
- **Layer 2** – Statistical confidence scores (0‑100) derived from IQR/MAD Z‑scores.
- **Layer 3** – Optional ML‑based anomaly scoring; automatically disabled with `ML_LIBRARY_NOT_CONFIGURED` flag when `scikit‑learn` is absent.

## 4. Finding Generation
For each rule violation a new `AuditFinding` is persisted with:
- `scan_id`
- `account_id`
- `journal_entry_id`
- `severity` (`LOW`, `MEDIUM`, `HIGH`) – computed from rule impact magnitude.
- `type` (`DUPLICATE`, `OUTLIER`, `FREQUENCY_SPIKE`, …).
- Human‑readable `description` and a **reproducible evidence Dossier** (SQL snippet, CSV export link).

## 5. Review Workflow (State Machine)
```
 REQUIRES_REVIEW → UNDER_REVIEW → (CONFIRMED_ISSUE | DISMISSED) → RESOLVED
```
Transitions record:
- Reviewer user ID
- Timestamp
- Comments
- Optional corrective action suggestion
All transitions are stored in `audit_review_histories` for full traceability.

## 6. Impact Simulation (Audit‑to‑Impact)
- Triggered via `POST /api/v1/audit/impact-simulation` with a `finding_id`.
- Performs an in‑memory reversal of the offending line(s) and recomputes:
  - Net Income
  - Total Assets / Liabilities / Equity
  - Working Capital & Current Ratio
- Returns a side‑by‑side `before`/`after` JSON diff and a downloadable PDF report.

## 7. Auditable Output
Every API response includes:
- `run_id`
- `executed_at`
- Full SQL query used for the detection (available under `evidence_sql`).
- Hash of the underlying data snapshot (MD5 of serialized ledger snapshot) to prove immutability.

---

## Compliance & Explainability
- No black‑box predictions are exposed to end‑users.
- All numeric thresholds are documented in `backend/app/services/audit_rules_service.py`.
- The system logs every rule evaluation step at `DEBUG` level for forensic review.

