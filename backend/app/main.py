from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .database import db
from .routers import strategies, documents, contributions


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    db.connect()
    db.init_schema()
    yield
    # Shutdown
    db.close()


app = FastAPI(
    title="BSC Strategy Editor API",
    description="AI-powered Balanced Scorecard Strategy Management System",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(strategies.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(contributions.router, prefix="/api")


@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "message": "BSC Strategy Editor API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Clear all data endpoint
@app.delete("/api/clear")
async def clear_all_data():
    """Clear all data from Neo4j database."""
    with db.get_session() as session:
        session.run("MATCH (n) DETACH DELETE n")
    return {"message": "All data cleared"}


# Sample data endpoint for testing
@app.post("/api/seed")
async def seed_sample_data():
    """Seed sample BSC data for testing. Clears existing data first."""
    from .services.strategy_service import StrategyService
    from .models import StrategyCreate, StrategyUpdate, KPICreate, InitiativeCreate, Perspective, InitiativeStatus, StrategyRelation
    from datetime import datetime, timedelta
    
    # Clear existing data first
    with db.get_session() as session:
        session.run("MATCH (n) DETACH DELETE n")
    
    service = StrategyService(db)
    
    # BSC Layout positions - each perspective gets a row
    # Financial at top, Learning at bottom
    perspective_positions = {
        "Financial": {"y": 0, "strategies": []},
        "Customer": {"y": 200, "strategies": []},
        "Internal": {"y": 400, "strategies": []},
        "Learning": {"y": 600, "strategies": []}
    }
    
    # Create sample strategies for each perspective
    strategies_data = [
        {
            "name": "매출 15% 성장 달성",
            "perspective": Perspective.FINANCIAL,
            "description": "연간 매출 성장률 15% 달성",
            "kpis": [
                {"name": "매출 성장률", "target": 15, "current": 8.5, "unit": "%"},
                {"name": "영업이익률", "target": 12, "current": 9.2, "unit": "%"}
            ],
            "initiatives": [
                {"name": "신규 시장 진출", "days": 60},
                {"name": "프리미엄 상품 확대", "days": 90}
            ]
        },
        {
            "name": "비용 효율화 10% 달성",
            "perspective": Perspective.FINANCIAL,
            "description": "운영비용 10% 절감",
            "kpis": [
                {"name": "비용 절감률", "target": 10, "current": 5, "unit": "%"}
            ],
            "initiatives": [
                {"name": "비용 최적화 프로젝트", "days": 120}
            ]
        },
        {
            "name": "고객 만족도 90% 달성",
            "perspective": Perspective.CUSTOMER,
            "description": "고객 경험 혁신을 통한 만족도 향상",
            "kpis": [
                {"name": "고객 만족도", "target": 90, "current": 82, "unit": "%"},
                {"name": "NPS 점수", "target": 50, "current": 35, "unit": "점"}
            ],
            "initiatives": [
                {"name": "VOC 분석 시스템 구축", "days": 45},
                {"name": "고객 응대 프로세스 혁신", "days": 75}
            ]
        },
        {
            "name": "신규 고객 확보 20% 증가",
            "perspective": Perspective.CUSTOMER,
            "description": "마케팅 강화로 신규 고객 유치",
            "kpis": [
                {"name": "신규 고객 수", "target": 1000, "current": 650, "unit": "명"}
            ],
            "initiatives": [
                {"name": "디지털 마케팅 캠페인", "days": 60}
            ]
        },
        {
            "name": "핵심 프로세스 효율화",
            "perspective": Perspective.INTERNAL,
            "description": "업무 프로세스 자동화",
            "kpis": [
                {"name": "처리시간 단축률", "target": 30, "current": 18, "unit": "%"},
                {"name": "자동화율", "target": 60, "current": 35, "unit": "%"}
            ],
            "initiatives": [
                {"name": "RPA 도입", "days": 120}
            ]
        },
        {
            "name": "품질 관리 강화",
            "perspective": Perspective.INTERNAL,
            "description": "오류율 감소 및 품질 향상",
            "kpis": [
                {"name": "오류 발생률", "target": 2, "current": 4.5, "unit": "%"}
            ],
            "initiatives": [
                {"name": "품질 관리 시스템 구축", "days": 90}
            ]
        },
        {
            "name": "디지털 역량 강화",
            "perspective": Perspective.LEARNING,
            "description": "구성원 디지털 역량 개발",
            "kpis": [
                {"name": "디지털 역량 보유율", "target": 80, "current": 55, "unit": "%"},
                {"name": "교육 이수율", "target": 100, "current": 72, "unit": "%"}
            ],
            "initiatives": [
                {"name": "디지털 아카데미 운영", "days": 180}
            ]
        },
        {
            "name": "혁신 문화 조성",
            "perspective": Perspective.LEARNING,
            "description": "혁신 아이디어 제안 활성화",
            "kpis": [
                {"name": "혁신 제안 건수", "target": 200, "current": 85, "unit": "건"}
            ],
            "initiatives": [
                {"name": "혁신 챌린지 프로그램", "days": 90}
            ]
        }
    ]
    
    created_strategies = []
    now = datetime.now()
    
    # Count strategies per perspective for X positioning
    perspective_counts = {"Financial": 0, "Customer": 0, "Internal": 0, "Learning": 0}
    
    for data in strategies_data:
        perspective = data["perspective"].value
        count = perspective_counts[perspective]
        perspective_counts[perspective] += 1
        
        # Calculate position
        x_pos = 100 + count * 280
        y_pos = perspective_positions[perspective]["y"]
        
        # Create strategy with position
        with db.get_session() as session:
            import uuid
            strategy_id = str(uuid.uuid4())
            result = session.run(
                """
                CREATE (s:Strategy {
                    id: $id,
                    name: $name,
                    perspective: $perspective,
                    description: $description,
                    position_x: $position_x,
                    position_y: $position_y,
                    created_at: $created_at
                })
                RETURN s
                """,
                id=strategy_id,
                name=data["name"],
                perspective=perspective,
                description=data["description"],
                position_x=float(x_pos),
                position_y=float(y_pos),
                created_at=now.isoformat()
            )
            record = result.single()
        
        # Create KPIs
        for kpi_data in data["kpis"]:
            service.create_kpi(KPICreate(
                strategy_id=strategy_id,
                name=kpi_data["name"],
                target_value=kpi_data["target"],
                current_value=kpi_data["current"],
                unit=kpi_data["unit"]
            ))
        
        # Create Initiatives
        for init_data in data["initiatives"]:
            service.create_initiative(InitiativeCreate(
                strategy_id=strategy_id,
                name=init_data["name"],
                start_date=now,
                end_date=now + timedelta(days=init_data["days"]),
                status=InitiativeStatus.IN_PROGRESS
            ))
        
        created_strategies.append({"id": strategy_id, "name": data["name"], "perspective": perspective})
    
    # Create hierarchical CHILD_OF relationships between strategies
    # Build strategy lookup by name for easy reference
    strategy_by_name = {s["name"]: s["id"] for s in created_strategies}
    
    # Define parent-child relationships (child -> parent using CHILD_OF)
    # Structure:
    # - "매출 15% 성장 달성" (Top-level Financial goal)
    #   ├── "비용 효율화 10% 달성" (Sub Financial goal)
    #   └── "고객 만족도 90% 달성" (Customer supports Financial)
    #       ├── "신규 고객 확보 20% 증가" (Sub Customer goal)
    #       └── "핵심 프로세스 효율화" (Internal supports Customer)
    #           ├── "품질 관리 강화" (Sub Internal goal)
    #           └── "디지털 역량 강화" (Learning supports Internal)
    #               └── "혁신 문화 조성" (Sub Learning goal)
    
    child_relations = [
        # Financial hierarchy
        ("비용 효율화 10% 달성", "매출 15% 성장 달성"),
        # Customer -> Financial
        ("고객 만족도 90% 달성", "매출 15% 성장 달성"),
        # Customer hierarchy
        ("신규 고객 확보 20% 증가", "고객 만족도 90% 달성"),
        # Internal -> Customer
        ("핵심 프로세스 효율화", "고객 만족도 90% 달성"),
        # Internal hierarchy
        ("품질 관리 강화", "핵심 프로세스 효율화"),
        # Learning -> Internal
        ("디지털 역량 강화", "핵심 프로세스 효율화"),
        # Learning hierarchy
        ("혁신 문화 조성", "디지털 역량 강화"),
    ]
    
    for child_name, parent_name in child_relations:
        if child_name in strategy_by_name and parent_name in strategy_by_name:
            service.create_relation(StrategyRelation(
                source_id=strategy_by_name[child_name],
                target_id=strategy_by_name[parent_name],
                relation_type="CHILD_OF"
            ))
    
    return {
        "message": f"Created {len(created_strategies)} sample strategies with hierarchical CHILD_OF relationships",
        "strategies": [s["name"] for s in created_strategies]
    }
