from typing import List, Optional
from datetime import datetime, timedelta
import json
import re

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage

from ..config import get_settings
from ..models import (
    ExtractedStrategy, ExtractionResult, 
    KPIBase, InitiativeBase, StrategyRelation,
    Perspective, InitiativeStatus
)

settings = get_settings()


class AIService:
    """AI service for strategy extraction and analysis using LangGraph."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0.3,
            openai_api_key=settings.openai_api_key
        ) if settings.openai_api_key else None
    
    async def extract_from_document(self, content: str, document_id: str) -> ExtractionResult:
        """Extract strategies, KPIs, and initiatives from document content."""
        if not self.llm:
            # Return mock data for testing without API key
            return self._get_mock_extraction(document_id)
        
        # Step 1: Extract strategies
        strategies = await self._extract_strategies(content)
        
        # Step 2: Extract KPIs for each strategy
        for strategy in strategies:
            strategy.kpis = await self._extract_kpis(content, strategy.name)
        
        # Step 3: Extract initiatives
        for strategy in strategies:
            strategy.initiatives = await self._extract_initiatives(content, strategy.name)
        
        # Step 4: Analyze relationships
        relationships = await self._analyze_relationships(strategies)
        
        return ExtractionResult(
            document_id=document_id,
            strategies=strategies,
            relationships=relationships
        )
    
    async def _extract_strategies(self, content: str) -> List[ExtractedStrategy]:
        """Extract strategy statements from content."""
        system_prompt = """You are an expert in Balanced Scorecard (BSC) strategy analysis.
        Extract strategic objectives from the given document.
        
        Classify each strategy into one of these BSC perspectives:
        - Financial: Revenue, cost, profit, ROI related goals
        - Customer: Customer satisfaction, retention, market share goals
        - Internal: Process improvement, efficiency, quality goals
        - Learning: Employee development, innovation, culture goals
        
        Return a JSON array with this structure:
        [
            {
                "name": "Strategy name",
                "perspective": "Financial|Customer|Internal|Learning",
                "description": "Brief description"
            }
        ]
        
        Only return the JSON array, no other text."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Extract strategies from this document:\n\n{content[:4000]}")
        ]
        
        response = await self.llm.ainvoke(messages)
        
        try:
            strategies_data = json.loads(response.content)
            return [
                ExtractedStrategy(
                    name=s["name"],
                    perspective=Perspective(s["perspective"]),
                    description=s.get("description", "")
                )
                for s in strategies_data
            ]
        except (json.JSONDecodeError, KeyError):
            return []
    
    async def _extract_kpis(self, content: str, strategy_name: str) -> List[KPIBase]:
        """Extract KPIs related to a strategy."""
        system_prompt = f"""You are an expert in KPI definition for strategic objectives.
        Extract measurable KPIs for the strategy: "{strategy_name}"
        
        Look for:
        - Numerical targets
        - Percentages
        - Time-based metrics
        - Count-based metrics
        
        Return a JSON array with this structure:
        [
            {{
                "name": "KPI name",
                "target_value": 100,
                "current_value": 0,
                "unit": "%|개|원|일|etc"
            }}
        ]
        
        Only return the JSON array, no other text."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Extract KPIs from this content:\n\n{content[:3000]}")
        ]
        
        response = await self.llm.ainvoke(messages)
        
        try:
            kpis_data = json.loads(response.content)
            return [
                KPIBase(
                    name=k["name"],
                    target_value=float(k.get("target_value", 100)),
                    current_value=float(k.get("current_value", 0)),
                    unit=k.get("unit", "")
                )
                for k in kpis_data
            ]
        except (json.JSONDecodeError, KeyError):
            return []
    
    async def _extract_initiatives(self, content: str, strategy_name: str) -> List[InitiativeBase]:
        """Extract initiatives for a strategy."""
        system_prompt = f"""You are an expert in strategic initiative planning.
        Extract actionable initiatives for the strategy: "{strategy_name}"
        
        Look for action phrases like:
        - "~을 통해" (through)
        - "~을 실행하여" (by executing)
        - "~을 구축" (building)
        - "~을 개선" (improving)
        
        Return a JSON array with this structure:
        [
            {{
                "name": "Initiative name",
                "start_date": "2024-01-01",
                "end_date": "2024-06-30",
                "status": "Planned",
                "owner": ""
            }}
        ]
        
        Only return the JSON array, no other text."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Extract initiatives from this content:\n\n{content[:3000]}")
        ]
        
        response = await self.llm.ainvoke(messages)
        
        try:
            initiatives_data = json.loads(response.content)
            return [
                InitiativeBase(
                    name=i["name"],
                    start_date=datetime.fromisoformat(i.get("start_date", datetime.now().isoformat()[:10])),
                    end_date=datetime.fromisoformat(i.get("end_date", (datetime.now() + timedelta(days=90)).isoformat()[:10])),
                    status=InitiativeStatus(i.get("status", "Planned")),
                    owner=i.get("owner")
                )
                for i in initiatives_data
            ]
        except (json.JSONDecodeError, KeyError, ValueError):
            return []
    
    async def _analyze_relationships(self, strategies: List[ExtractedStrategy]) -> List[StrategyRelation]:
        """Analyze causal relationships between strategies."""
        if len(strategies) < 2 or not self.llm:
            return []
        
        strategy_names = [s.name for s in strategies]
        
        system_prompt = """Analyze the relationships between these strategies.
        Identify causal relationships (CAUSES) and supporting relationships (SUPPORTS).
        
        BSC typically follows this flow:
        Learning → Internal → Customer → Financial
        
        Return a JSON array with this structure:
        [
            {
                "source": "Source strategy name",
                "target": "Target strategy name", 
                "type": "CAUSES|SUPPORTS"
            }
        ]
        
        Only return the JSON array, no other text."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Analyze relationships between these strategies:\n{json.dumps(strategy_names, ensure_ascii=False)}")
        ]
        
        response = await self.llm.ainvoke(messages)
        
        try:
            relations_data = json.loads(response.content)
            # We'll need to map names to IDs later
            return []  # Return empty for now, will be populated when strategies are created
        except (json.JSONDecodeError, KeyError):
            return []
    
    async def generate_initiatives_for_strategy(
        self, 
        strategy_name: str,
        strategy_description: str,
        kpi_targets: List[dict]
    ) -> List[InitiativeBase]:
        """Generate AI-suggested initiatives for a strategy."""
        if not self.llm:
            return self._get_mock_initiatives()
        
        system_prompt = """You are an expert in strategic initiative planning.
        Generate actionable initiatives to achieve the given strategy and KPI targets.
        
        Each initiative should:
        - Be specific and actionable
        - Have clear start and end dates
        - Contribute to achieving the KPIs
        
        Return a JSON array with initiatives."""
        
        context = f"""
        Strategy: {strategy_name}
        Description: {strategy_description}
        KPI Targets: {json.dumps(kpi_targets, ensure_ascii=False)}
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Generate initiatives for:\n{context}")
        ]
        
        response = await self.llm.ainvoke(messages)
        
        try:
            initiatives_data = json.loads(response.content)
            return [
                InitiativeBase(
                    name=i["name"],
                    start_date=datetime.fromisoformat(i["start_date"]),
                    end_date=datetime.fromisoformat(i["end_date"]),
                    status=InitiativeStatus.PLANNED,
                    owner=i.get("owner")
                )
                for i in initiatives_data
            ]
        except (json.JSONDecodeError, KeyError, ValueError):
            return []
    
    def _get_mock_extraction(self, document_id: str) -> ExtractionResult:
        """Return mock extraction data for testing."""
        now = datetime.now()
        
        strategies = [
            ExtractedStrategy(
                name="매출 성장 15% 달성",
                perspective=Perspective.FINANCIAL,
                description="연간 매출 성장률 15% 목표 달성",
                kpis=[
                    KPIBase(name="매출 성장률", target_value=15, current_value=8, unit="%"),
                    KPIBase(name="영업이익률", target_value=12, current_value=9, unit="%")
                ],
                initiatives=[
                    InitiativeBase(
                        name="신규 시장 진출",
                        start_date=now,
                        end_date=now + timedelta(days=180),
                        status=InitiativeStatus.IN_PROGRESS
                    )
                ]
            ),
            ExtractedStrategy(
                name="고객 만족도 향상",
                perspective=Perspective.CUSTOMER,
                description="고객 만족도 90% 이상 달성",
                kpis=[
                    KPIBase(name="고객 만족도", target_value=90, current_value=82, unit="%"),
                    KPIBase(name="NPS 점수", target_value=50, current_value=35, unit="점")
                ],
                initiatives=[
                    InitiativeBase(
                        name="고객 응대 프로세스 개선",
                        start_date=now,
                        end_date=now + timedelta(days=90),
                        status=InitiativeStatus.PLANNED
                    )
                ]
            ),
            ExtractedStrategy(
                name="프로세스 효율화",
                perspective=Perspective.INTERNAL,
                description="핵심 프로세스 처리 시간 30% 단축",
                kpis=[
                    KPIBase(name="처리 시간 단축률", target_value=30, current_value=15, unit="%"),
                    KPIBase(name="오류율", target_value=2, current_value=5, unit="%")
                ],
                initiatives=[
                    InitiativeBase(
                        name="업무 자동화 시스템 구축",
                        start_date=now,
                        end_date=now + timedelta(days=120),
                        status=InitiativeStatus.IN_PROGRESS
                    )
                ]
            ),
            ExtractedStrategy(
                name="인재 역량 강화",
                perspective=Perspective.LEARNING,
                description="핵심 역량 보유 인재 비율 80% 달성",
                kpis=[
                    KPIBase(name="역량 보유율", target_value=80, current_value=65, unit="%"),
                    KPIBase(name="교육 이수율", target_value=100, current_value=78, unit="%")
                ],
                initiatives=[
                    InitiativeBase(
                        name="역량 개발 프로그램 운영",
                        start_date=now,
                        end_date=now + timedelta(days=365),
                        status=InitiativeStatus.IN_PROGRESS
                    )
                ]
            )
        ]
        
        return ExtractionResult(
            document_id=document_id,
            strategies=strategies,
            relationships=[]
        )
    
    def _get_mock_initiatives(self) -> List[InitiativeBase]:
        """Return mock initiatives for testing."""
        now = datetime.now()
        return [
            InitiativeBase(
                name="프로세스 현황 분석",
                start_date=now,
                end_date=now + timedelta(days=30),
                status=InitiativeStatus.PLANNED
            ),
            InitiativeBase(
                name="개선안 설계 및 검증",
                start_date=now + timedelta(days=30),
                end_date=now + timedelta(days=60),
                status=InitiativeStatus.PLANNED
            ),
            InitiativeBase(
                name="시스템 구축 및 적용",
                start_date=now + timedelta(days=60),
                end_date=now + timedelta(days=120),
                status=InitiativeStatus.PLANNED
            )
        ]

