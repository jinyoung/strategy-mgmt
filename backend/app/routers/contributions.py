from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List

from ..database import Neo4jDatabase, get_db
from ..models import Contribution, StrategyContribution
from ..services.contribution_service import ContributionService

router = APIRouter(prefix="/contributions", tags=["contributions"])


def get_contribution_service(db: Neo4jDatabase = Depends(get_db)) -> ContributionService:
    return ContributionService(db)


@router.get("/kpi/{kpi_id}", response_model=List[Contribution])
async def get_kpi_contributions(
    kpi_id: str,
    service: ContributionService = Depends(get_contribution_service)
):
    """Get all contributions to a specific KPI."""
    return service.calculate_kpi_contribution(kpi_id)


@router.get("/strategy/{strategy_id}", response_model=List[Contribution])
async def get_strategy_contributors(
    strategy_id: str,
    limit: int = Query(10, ge=1, le=100),
    service: ContributionService = Depends(get_contribution_service)
):
    """Get top contributors to a strategy."""
    return service.get_strategy_contributors(strategy_id, limit)


@router.get("/employee/{employee_id}/strategies", response_model=List[StrategyContribution])
async def get_employee_strategy_contributions(
    employee_id: str,
    service: ContributionService = Depends(get_contribution_service)
):
    """Get an employee's contributions to all strategies."""
    return service.get_employee_strategy_contributions(employee_id)


@router.get("/employee/{employee_id}/dashboard")
async def get_employee_dashboard(
    employee_id: str,
    service: ContributionService = Depends(get_contribution_service)
):
    """Get the personal dashboard for an employee."""
    dashboard = service.get_employee_dashboard(employee_id)
    if not dashboard:
        raise HTTPException(status_code=404, detail="Employee not found")
    return dashboard


@router.post("/record")
async def record_contribution(
    employee_id: str,
    kpi_id: str,
    value: float,
    weight: float = 1.0,
    service: ContributionService = Depends(get_contribution_service)
):
    """Record a contribution from an employee to a KPI."""
    contribution = service.record_contribution(employee_id, kpi_id, value, weight)
    return {"message": "Contribution recorded", "contribution": contribution}


@router.post("/employees")
async def create_employee(
    name: str,
    role: str,
    department: str = "",
    service: ContributionService = Depends(get_contribution_service)
):
    """Create an employee record."""
    employee = service.create_employee(name, role, department)
    return employee

