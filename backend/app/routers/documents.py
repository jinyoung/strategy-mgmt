from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
import uuid
from datetime import datetime

from ..database import Neo4jDatabase, get_db
from ..models import Document, ExtractionResult, ExtractedStrategy
from ..services.ai_service import AIService
from ..services.strategy_service import StrategyService

router = APIRouter(prefix="/documents", tags=["documents"])


def get_ai_service() -> AIService:
    return AIService()


def get_strategy_service(db: Neo4jDatabase = Depends(get_db)) -> StrategyService:
    return StrategyService(db)


@router.post("/upload", response_model=Document)
async def upload_document(
    file: UploadFile = File(...),
    db: Neo4jDatabase = Depends(get_db)
):
    """Upload a document for AI extraction."""
    doc_id = str(uuid.uuid4())
    uploaded_at = datetime.utcnow()
    
    # Determine document type
    doc_type = "unknown"
    if file.filename:
        if file.filename.endswith(".pdf"):
            doc_type = "pdf"
        elif file.filename.endswith((".md", ".txt")):
            doc_type = "note"
        elif file.filename.endswith((".doc", ".docx")):
            doc_type = "word"
    
    # Save document reference in Neo4j
    with db.get_session() as session:
        session.run(
            """
            CREATE (d:Document {
                id: $id,
                title: $title,
                doc_type: $doc_type,
                uploaded_at: $uploaded_at
            })
            """,
            id=doc_id,
            title=file.filename or "Untitled",
            doc_type=doc_type,
            uploaded_at=uploaded_at.isoformat()
        )
    
    return Document(
        id=doc_id,
        title=file.filename or "Untitled",
        doc_type=doc_type,
        uploaded_at=uploaded_at
    )


@router.post("/extract/{document_id}", response_model=ExtractionResult)
async def extract_from_document(
    document_id: str,
    content: str,
    ai_service: AIService = Depends(get_ai_service)
):
    """Extract strategies, KPIs, and initiatives from document content using AI."""
    result = await ai_service.extract_from_document(content, document_id)
    return result


@router.post("/extract/preview")
async def preview_extraction(
    content: str,
    ai_service: AIService = Depends(get_ai_service)
):
    """Preview AI extraction without saving."""
    result = await ai_service.extract_from_document(content, "preview")
    return result


@router.post("/apply/{document_id}")
async def apply_extraction(
    document_id: str,
    strategies: List[ExtractedStrategy],
    service: StrategyService = Depends(get_strategy_service),
    db: Neo4jDatabase = Depends(get_db)
):
    """Apply extracted strategies to Neo4j database."""
    created_strategies = []
    
    for extracted in strategies:
        # Create strategy
        from ..models import StrategyCreate, KPICreate, InitiativeCreate
        
        strategy_create = StrategyCreate(
            name=extracted.name,
            perspective=extracted.perspective,
            description=extracted.description
        )
        strategy = service.create_strategy(strategy_create)
        
        # Create KPIs
        for kpi_data in extracted.kpis:
            kpi_create = KPICreate(
                strategy_id=strategy.id,
                name=kpi_data.name,
                target_value=kpi_data.target_value,
                current_value=kpi_data.current_value,
                unit=kpi_data.unit
            )
            service.create_kpi(kpi_create)
        
        # Create Initiatives
        for initiative_data in extracted.initiatives:
            initiative_create = InitiativeCreate(
                strategy_id=strategy.id,
                name=initiative_data.name,
                start_date=initiative_data.start_date,
                end_date=initiative_data.end_date,
                status=initiative_data.status,
                owner=initiative_data.owner
            )
            service.create_initiative(initiative_create)
        
        # Link document to strategy
        with db.get_session() as session:
            session.run(
                """
                MATCH (d:Document {id: $doc_id})
                MATCH (s:Strategy {id: $strategy_id})
                MERGE (d)-[:SOURCE_OF]->(s)
                """,
                doc_id=document_id,
                strategy_id=strategy.id
            )
        
        created_strategies.append(strategy)
    
    return {"message": f"Created {len(created_strategies)} strategies", "strategies": created_strategies}


@router.post("/generate-initiatives/{strategy_id}")
async def generate_initiatives(
    strategy_id: str,
    service: StrategyService = Depends(get_strategy_service),
    ai_service: AIService = Depends(get_ai_service)
):
    """Generate AI-suggested initiatives for a strategy."""
    strategy = service.get_strategy(strategy_id)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    kpis = service.get_kpis_for_strategy(strategy_id)
    kpi_targets = [
        {"name": k.name, "target": k.target_value, "current": k.current_value, "unit": k.unit}
        for k in kpis
    ]
    
    initiatives = await ai_service.generate_initiatives_for_strategy(
        strategy.name,
        strategy.description or "",
        kpi_targets
    )
    
    return {"initiatives": initiatives}

