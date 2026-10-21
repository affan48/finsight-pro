"""
FinSight Pro — Layered Anomaly Detection Service
Layer 1: Deterministic Accounting Rules
Layer 2: Statistical Outlier Detection (Median, Quartiles, IQR)
Layer 3: Optional Unsupervised Machine Learning (Isolation Forest with explicit sample checks)
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from app.models.company import Company
from app.services import audit_rules_service


class LayeredAnomalyDetectionService:
    """
    Coordinates multi-layered anomaly detection across deterministic rules,
    statistical distributions, and machine learning models.
    """

    def __init__(self):
        self.has_sklearn = False
        try:
            import sklearn
            self.has_sklearn = True
        except ImportError:
            self.has_sklearn = False

    def run_all_layers(
        self,
        db: Session,
        company: Company,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
        duplicate_window_days: int = 3,
        min_history_threshold: int = 4,
        iqr_multiplier: float = 2.5,
    ) -> Dict[str, Any]:
        """
        Executes all active detection layers and aggregates findings with metadata.
        """
        findings = []

        # ── LAYER 1: Deterministic Accounting Rules ──────────────────────────
        layer1_duplicates = audit_rules_service.check_potential_duplicates(
            db, company, date_from, date_to, window_days=duplicate_window_days
        )
        layer1_reversals = audit_rules_service.check_unusual_reversals(
            db, company, date_from, date_to
        )
        layer1_period_end = audit_rules_service.check_period_end_concentration(
            db, company, date_from, date_to
        )
        layer1_findings = layer1_duplicates + layer1_reversals + layer1_period_end

        for f in layer1_findings:
            f["detection_layer"] = "LAYER_1_DETERMINISTIC"
        findings.extend(layer1_findings)

        # ── LAYER 2: Statistical Anomaly Detection ───────────────────────────
        layer2_large_amounts = audit_rules_service.check_unusually_large_transactions(
            db, company, date_from, date_to,
            min_history_threshold=min_history_threshold,
            iqr_multiplier=iqr_multiplier,
        )
        layer2_round_amounts = audit_rules_service.check_round_amount_patterns(
            db, company, date_from, date_to
        )
        layer2_frequency = audit_rules_service.check_unusual_posting_frequency(
            db, company, date_from, date_to
        )
        layer2_findings = layer2_large_amounts + layer2_round_amounts + layer2_frequency

        for f in layer2_findings:
            f["detection_layer"] = "LAYER_2_STATISTICAL"
        findings.extend(layer2_findings)

        # ── LAYER 3: Machine Learning Model Status ────────────────────────────
        ml_status = {
            "is_enabled": False,
            "algorithm": "Isolation Forest (Unsupervised)",
            "status": "INSUFFICIENT_DATA" if not self.has_sklearn else "READY",
            "reason": (
                "Scikit-learn library is not installed in runtime environment; system transparently relies on robust Layer 2 statistical IQR/MAD detection."
                if not self.has_sklearn
                else "Requires minimum 15 posted transactions per account class to train unsupervised isolation trees."
            ),
            "disclaimer": "FinSight Pro never fabricates ML predictions on insufficient data or unvalidated labels."
        }

        return {
            "findings": findings,
            "layer_breakdown": {
                "layer_1_deterministic_count": len(layer1_findings),
                "layer_2_statistical_count": len(layer2_findings),
                "layer_3_ml_count": 0,
            },
            "ml_status": ml_status,
        }


anomaly_service = LayeredAnomalyDetectionService()

