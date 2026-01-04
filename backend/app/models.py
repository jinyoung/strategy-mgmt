from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime
from enum import Enum


class Perspective(str, Enum):
    """BSC Perspectives."""
    FINANCIAL = "Financial"
    CUSTOMER = "Customer"
    INTERNAL = "Internal"
    LEARNING = "Learning"


class InitiativeStatus(str, Enum):
    """Initiative status options."""
    PLANNED = "Planned"
    IN_PROGRESS = "In Progress"
    DONE = "Done"
    CANCELLED = "Cancelled"


# ============ Strategy Models ============

class StrategyBase(BaseModel):
    """Base strategy model."""
    name: str
    perspective: Perspective
    description: Optional[str] = None


class StrategyCreate(StrategyBase):
    """Strategy creation model."""
    pass


class StrategyUpdate(BaseModel):
    """Strategy update model."""
    name: Optional[str] = None
    perspective: Optional[Perspective] = None
    description: Optional[str] = None
    position_x: Optional[float] = None
    position_y: Optional[float] = None


class Strategy(StrategyBase):
    """Strategy response model."""
    id: str
    position_x: float = 0
    position_y: float = 0
    created_at: datetime
    kpi_count: int = 0
    initiative_count: int = 0


# ============ KPI Models ============

class KPIBase(BaseModel):
    """Base KPI model."""
    name: str
    target_value: float
    current_value: float = 0
    unit: str = ""


class KPICreate(KPIBase):
    """KPI creation model."""
    strategy_id: str


class KPIUpdate(BaseModel):
    """KPI update model."""
    name: Optional[str] = None
    target_value: Optional[float] = None
    current_value: Optional[float] = None
    unit: Optional[str] = None


class KPI(KPIBase):
    """KPI response model."""
    id: str
    strategy_id: Optional[str] = None
    achievement_rate: float = 0  # currentValue / targetValue * 100


# ============ Initiative Models ============

class InitiativeBase(BaseModel):
    """Base initiative model."""
    name: str
    start_date: datetime
    end_date: datetime
    status: InitiativeStatus = InitiativeStatus.PLANNED
    owner: Optional[str] = None


class InitiativeCreate(InitiativeBase):
    """Initiative creation model."""
    strategy_id: str


class InitiativeUpdate(BaseModel):
    """Initiative update model."""
    name: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: Optional[InitiativeStatus] = None
    owner: Optional[str] = None


class Initiative(InitiativeBase):
    """Initiative response model."""
    id: str
    strategy_id: Optional[str] = None


# ============ Milestone Models ============

class MilestoneBase(BaseModel):
    """Base milestone model."""
    name: str
    due_date: datetime
    description: Optional[str] = None


class MilestoneCreate(MilestoneBase):
    """Milestone creation model."""
    initiative_id: str


class Milestone(MilestoneBase):
    """Milestone response model."""
    id: str
    initiative_id: Optional[str] = None
    is_completed: bool = False


# ============ Relationship Models ============

class StrategyRelation(BaseModel):
    """Strategy relationship model."""
    source_id: str
    target_id: str
    relation_type: Literal["CAUSES", "SUPPORTS", "CHILD_OF"]


# ============ Document Models ============

class DocumentBase(BaseModel):
    """Base document model."""
    title: str
    doc_type: str  # pdf, note, etc.


class Document(DocumentBase):
    """Document response model."""
    id: str
    uploaded_at: datetime


# ============ Graph View Models ============

class NodePosition(BaseModel):
    """Node position for VueFlow."""
    x: float
    y: float


class StrategyNode(BaseModel):
    """Strategy node for VueFlow rendering."""
    id: str
    type: str = "strategy"
    position: NodePosition
    data: dict


class StrategyEdge(BaseModel):
    """Strategy edge for VueFlow rendering."""
    id: str
    source: str
    target: str
    type: str = "default"
    label: Optional[str] = None


class StrategyGraph(BaseModel):
    """Complete strategy graph for VueFlow."""
    nodes: List[StrategyNode]
    edges: List[StrategyEdge]


# ============ AI Extraction Models ============

class ExtractedStrategy(BaseModel):
    """AI-extracted strategy."""
    name: str
    perspective: Perspective
    description: Optional[str] = None
    kpis: List[KPIBase] = []
    initiatives: List[InitiativeBase] = []


class ExtractionResult(BaseModel):
    """Document extraction result."""
    document_id: str
    strategies: List[ExtractedStrategy]
    relationships: List[StrategyRelation] = []


# ============ Contribution Models ============

class Contribution(BaseModel):
    """Individual contribution to KPI."""
    employee_id: str
    employee_name: str
    kpi_id: str
    value: float
    weight: float
    contribution_rate: float  # percentage


class StrategyContribution(BaseModel):
    """Strategy contribution summary."""
    strategy_id: str
    strategy_name: str
    total_contribution: float
    rank: int
    team_average: float

