from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional

from ..database import Neo4jDatabase, get_db
from ..models import (
    Strategy, StrategyCreate, StrategyUpdate,
    KPI, KPICreate, KPIUpdate,
    Initiative, InitiativeCreate, InitiativeUpdate,
    StrategyRelation, StrategyGraph
)
from ..services.strategy_service import StrategyService

router = APIRouter(prefix="/strategies", tags=["strategies"])


def get_strategy_service(db: Neo4jDatabase = Depends(get_db)) -> StrategyService:
    return StrategyService(db)


# ============ Strategy Endpoints ============

@router.post("/", response_model=Strategy)
async def create_strategy(
    strategy: StrategyCreate,
    service: StrategyService = Depends(get_strategy_service)
):
    """Create a new strategy."""
    return service.create_strategy(strategy)


@router.get("/", response_model=List[Strategy])
async def get_strategies(
    perspective: Optional[str] = Query(None, description="Filter by BSC perspective"),
    service: StrategyService = Depends(get_strategy_service)
):
    """Get all strategies, optionally filtered by perspective."""
    return service.get_all_strategies(perspective)


@router.get("/graph", response_model=StrategyGraph)
async def get_strategy_graph(
    perspective: Optional[str] = Query(None, description="Filter by BSC perspective"),
    service: StrategyService = Depends(get_strategy_service)
):
    """Get the strategy graph for VueFlow rendering."""
    return service.get_strategy_graph(perspective)


@router.get("/{strategy_id}", response_model=Strategy)
async def get_strategy(
    strategy_id: str,
    service: StrategyService = Depends(get_strategy_service)
):
    """Get a strategy by ID."""
    strategy = service.get_strategy(strategy_id)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return strategy


@router.patch("/{strategy_id}", response_model=Strategy)
async def update_strategy(
    strategy_id: str,
    update: StrategyUpdate,
    service: StrategyService = Depends(get_strategy_service)
):
    """Update a strategy."""
    strategy = service.update_strategy(strategy_id, update)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return strategy


@router.delete("/{strategy_id}")
async def delete_strategy(
    strategy_id: str,
    cascade: bool = Query(False, description="Delete related KPIs and initiatives"),
    service: StrategyService = Depends(get_strategy_service)
):
    """Delete a strategy."""
    service.delete_strategy(strategy_id, cascade)
    return {"message": "Strategy deleted successfully"}


# ============ Relationship Endpoints ============

@router.post("/relations")
async def create_relation(
    relation: StrategyRelation,
    service: StrategyService = Depends(get_strategy_service)
):
    """Create a relationship between strategies."""
    success = service.create_relation(relation)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to create relation")
    return {"message": "Relation created successfully"}


@router.delete("/relations/{source_id}/{target_id}")
async def delete_relation(
    source_id: str,
    target_id: str,
    service: StrategyService = Depends(get_strategy_service)
):
    """Delete a relationship between strategies."""
    service.delete_relation(source_id, target_id)
    return {"message": "Relation deleted successfully"}


# ============ KPI Endpoints ============

@router.post("/{strategy_id}/kpis", response_model=KPI)
async def create_kpi(
    strategy_id: str,
    kpi: KPICreate,
    service: StrategyService = Depends(get_strategy_service)
):
    """Create a KPI for a strategy."""
    kpi.strategy_id = strategy_id
    return service.create_kpi(kpi)


@router.get("/{strategy_id}/kpis", response_model=List[KPI])
async def get_kpis(
    strategy_id: str,
    service: StrategyService = Depends(get_strategy_service)
):
    """Get all KPIs for a strategy."""
    return service.get_kpis_for_strategy(strategy_id)


@router.patch("/kpis/{kpi_id}", response_model=KPI)
async def update_kpi(
    kpi_id: str,
    update: KPIUpdate,
    service: StrategyService = Depends(get_strategy_service)
):
    """Update a KPI."""
    kpi = service.update_kpi(kpi_id, update)
    if not kpi:
        raise HTTPException(status_code=404, detail="KPI not found")
    return kpi


# ============ Initiative Endpoints ============

@router.post("/{strategy_id}/initiatives", response_model=Initiative)
async def create_initiative(
    strategy_id: str,
    initiative: InitiativeCreate,
    service: StrategyService = Depends(get_strategy_service)
):
    """Create an initiative for a strategy."""
    initiative.strategy_id = strategy_id
    return service.create_initiative(initiative)


@router.get("/{strategy_id}/initiatives", response_model=List[Initiative])
async def get_initiatives(
    strategy_id: str,
    service: StrategyService = Depends(get_strategy_service)
):
    """Get all initiatives for a strategy."""
    return service.get_initiatives_for_strategy(strategy_id)


@router.get("/initiatives/all", response_model=List[Initiative])
async def get_all_initiatives(
    service: StrategyService = Depends(get_strategy_service)
):
    """Get all initiatives."""
    return service.get_all_initiatives()


@router.patch("/initiatives/{initiative_id}", response_model=Initiative)
async def update_initiative(
    initiative_id: str,
    update: InitiativeUpdate,
    service: StrategyService = Depends(get_strategy_service)
):
    """Update an initiative."""
    initiative = service.update_initiative(initiative_id, update)
    if not initiative:
        raise HTTPException(status_code=404, detail="Initiative not found")
    return initiative

