import uuid
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_company
from app.models.company import Company
from app.schemas.simulation import (
    SimulationScenarioRequest,
    SimulationResultResponse,
)
from app.services import financial_simulation_service

router = APIRouter(prefix="/simulations", tags=["Financial Digital Twin"])


@router.post("/run", response_model=SimulationResultResponse)
def run_simulation(
    request: SimulationScenarioRequest,
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Executes a deterministic What-If business simulation.
    Models hypothetical business events (e.g. equipment purchases, loans, capital injections, expense changes),
    evaluating impact on cash, assets, liabilities, equity, net income, and ratios without mutating real ledgers.
    """
    try:
        return financial_simulation_service.run_digital_twin_simulation(
            db, company,
            scenario_type=request.scenario_type,
            scenario_name=request.scenario_name,
            amount=request.amount,
            reporting_date=request.reporting_date,
            debit_account_code=request.debit_account_code,
            credit_account_code=request.credit_account_code,
            notes=request.notes,
            save_scenario=request.save_scenario,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=List[Dict[str, Any]])
def list_simulations(
    company: Company = Depends(get_current_company),
    db: Session = Depends(get_db),
):
    """
    Lists saved simulation scenarios for the active company.
    """
    return financial_simulation_service.list_saved_scenarios(db, company.id)

