from typing import List, Optional
from datetime import datetime
import uuid

from ..database import Neo4jDatabase
from ..models import (
    Strategy, StrategyCreate, StrategyUpdate,
    KPI, KPICreate, KPIUpdate,
    Initiative, InitiativeCreate, InitiativeUpdate,
    StrategyRelation, StrategyGraph, StrategyNode, StrategyEdge, NodePosition
)


class StrategyService:
    """Service for managing strategies and related entities."""
    
    def __init__(self, db: Neo4jDatabase):
        self.db = db
    
    # ============ Strategy CRUD ============
    
    def create_strategy(self, strategy: StrategyCreate) -> Strategy:
        """Create a new strategy."""
        strategy_id = str(uuid.uuid4())
        created_at = datetime.utcnow()
        
        with self.db.get_session() as session:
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
                name=strategy.name,
                perspective=strategy.perspective.value,
                description=strategy.description or "",
                position_x=self._get_default_x(strategy.perspective.value),
                position_y=self._get_default_y(strategy.perspective.value),
                created_at=created_at.isoformat()
            )
            record = result.single()
            node = record["s"]
            
            return Strategy(
                id=node["id"],
                name=node["name"],
                perspective=node["perspective"],
                description=node["description"],
                position_x=node["position_x"],
                position_y=node["position_y"],
                created_at=datetime.fromisoformat(node["created_at"])
            )
    
    def _get_default_x(self, perspective: str) -> float:
        """Get default X position based on perspective."""
        return 100
    
    def _get_default_y(self, perspective: str) -> float:
        """Get default Y position based on perspective."""
        positions = {
            "Financial": 50,
            "Customer": 200,
            "Internal": 350,
            "Learning": 500
        }
        return positions.get(perspective, 100)
    
    def get_strategy(self, strategy_id: str) -> Optional[Strategy]:
        """Get a strategy by ID."""
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (s:Strategy {id: $id})
                OPTIONAL MATCH (s)-[:HAS_KPI]->(k:KPI)
                OPTIONAL MATCH (s)-[:EXECUTED_BY]->(i:Initiative)
                RETURN s, count(DISTINCT k) as kpi_count, count(DISTINCT i) as initiative_count
                """,
                id=strategy_id
            )
            record = result.single()
            if not record:
                return None
            
            node = record["s"]
            return Strategy(
                id=node["id"],
                name=node["name"],
                perspective=node["perspective"],
                description=node.get("description", ""),
                position_x=node.get("position_x", 0),
                position_y=node.get("position_y", 0),
                created_at=datetime.fromisoformat(node["created_at"]),
                kpi_count=record["kpi_count"],
                initiative_count=record["initiative_count"]
            )
    
    def get_all_strategies(self, perspective: Optional[str] = None) -> List[Strategy]:
        """Get all strategies, optionally filtered by perspective."""
        with self.db.get_session() as session:
            if perspective:
                query = """
                    MATCH (s:Strategy {perspective: $perspective})
                    OPTIONAL MATCH (s)-[:HAS_KPI]->(k:KPI)
                    OPTIONAL MATCH (s)-[:EXECUTED_BY]->(i:Initiative)
                    RETURN s, count(DISTINCT k) as kpi_count, count(DISTINCT i) as initiative_count
                    ORDER BY s.position_y, s.position_x
                """
                result = session.run(query, perspective=perspective)
            else:
                query = """
                    MATCH (s:Strategy)
                    OPTIONAL MATCH (s)-[:HAS_KPI]->(k:KPI)
                    OPTIONAL MATCH (s)-[:EXECUTED_BY]->(i:Initiative)
                    RETURN s, count(DISTINCT k) as kpi_count, count(DISTINCT i) as initiative_count
                    ORDER BY s.position_y, s.position_x
                """
                result = session.run(query)
            
            strategies = []
            for record in result:
                node = record["s"]
                strategies.append(Strategy(
                    id=node["id"],
                    name=node["name"],
                    perspective=node["perspective"],
                    description=node.get("description", ""),
                    position_x=node.get("position_x", 0),
                    position_y=node.get("position_y", 0),
                    created_at=datetime.fromisoformat(node["created_at"]),
                    kpi_count=record["kpi_count"],
                    initiative_count=record["initiative_count"]
                ))
            
            return strategies
    
    def update_strategy(self, strategy_id: str, update: StrategyUpdate) -> Optional[Strategy]:
        """Update a strategy."""
        with self.db.get_session() as session:
            # Build dynamic update query
            set_clauses = []
            params = {"id": strategy_id}
            
            if update.name is not None:
                set_clauses.append("s.name = $name")
                params["name"] = update.name
            if update.perspective is not None:
                set_clauses.append("s.perspective = $perspective")
                params["perspective"] = update.perspective.value
            if update.description is not None:
                set_clauses.append("s.description = $description")
                params["description"] = update.description
            if update.position_x is not None:
                set_clauses.append("s.position_x = $position_x")
                params["position_x"] = update.position_x
            if update.position_y is not None:
                set_clauses.append("s.position_y = $position_y")
                params["position_y"] = update.position_y
            
            if not set_clauses:
                return self.get_strategy(strategy_id)
            
            query = f"""
                MATCH (s:Strategy {{id: $id}})
                SET {', '.join(set_clauses)}
                RETURN s
            """
            result = session.run(query, **params)
            record = result.single()
            
            if not record:
                return None
            
            return self.get_strategy(strategy_id)
    
    def delete_strategy(self, strategy_id: str, cascade: bool = False) -> bool:
        """Delete a strategy."""
        with self.db.get_session() as session:
            if cascade:
                # Delete strategy and all related nodes
                session.run(
                    """
                    MATCH (s:Strategy {id: $id})
                    OPTIONAL MATCH (s)-[:HAS_KPI]->(k:KPI)
                    OPTIONAL MATCH (s)-[:EXECUTED_BY]->(i:Initiative)
                    OPTIONAL MATCH (i)-[:HAS_MILESTONE]->(m:Milestone)
                    DETACH DELETE s, k, i, m
                    """,
                    id=strategy_id
                )
            else:
                # Only delete the strategy
                session.run(
                    "MATCH (s:Strategy {id: $id}) DETACH DELETE s",
                    id=strategy_id
                )
            return True
    
    # ============ Strategy Relationships ============
    
    def create_relation(self, relation: StrategyRelation) -> bool:
        """Create a relationship between strategies."""
        with self.db.get_session() as session:
            query = f"""
                MATCH (source:Strategy {{id: $source_id}})
                MATCH (target:Strategy {{id: $target_id}})
                MERGE (source)-[r:{relation.relation_type}]->(target)
                RETURN r
            """
            result = session.run(
                query,
                source_id=relation.source_id,
                target_id=relation.target_id
            )
            return result.single() is not None
    
    def delete_relation(self, source_id: str, target_id: str) -> bool:
        """Delete a relationship between strategies."""
        with self.db.get_session() as session:
            session.run(
                """
                MATCH (source:Strategy {id: $source_id})-[r]->(target:Strategy {id: $target_id})
                DELETE r
                """,
                source_id=source_id,
                target_id=target_id
            )
            return True
    
    # ============ Graph View ============
    
    def get_strategy_graph(self, perspective: Optional[str] = None) -> StrategyGraph:
        """Get the strategy graph for VueFlow rendering."""
        strategies = self.get_all_strategies(perspective)
        
        # Build nodes
        nodes = []
        for strategy in strategies:
            kpis = self.get_kpis_for_strategy(strategy.id)
            avg_achievement = 0
            if kpis:
                avg_achievement = sum(k.achievement_rate for k in kpis) / len(kpis)
            
            nodes.append(StrategyNode(
                id=strategy.id,
                type="strategy",
                position=NodePosition(x=strategy.position_x, y=strategy.position_y),
                data={
                    "name": strategy.name,
                    "perspective": strategy.perspective,
                    "description": strategy.description,
                    "kpi_count": strategy.kpi_count,
                    "initiative_count": strategy.initiative_count,
                    "achievement_rate": round(avg_achievement, 1),
                    "kpis": [{"name": k.name, "current": k.current_value, "target": k.target_value, "unit": k.unit} for k in kpis]
                }
            ))
        
        # Build edges
        edges = []
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (source:Strategy)-[r]->(target:Strategy)
                WHERE type(r) IN ['CAUSES', 'SUPPORTS', 'CHILD_OF']
                RETURN source.id as source_id, target.id as target_id, type(r) as relation_type
                """
            )
            for record in result:
                edges.append(StrategyEdge(
                    id=f"{record['source_id']}-{record['target_id']}",
                    source=record["source_id"],
                    target=record["target_id"],
                    type="smoothstep",
                    label=record["relation_type"]
                ))
        
        return StrategyGraph(nodes=nodes, edges=edges)
    
    # ============ KPI Methods ============
    
    def create_kpi(self, kpi: KPICreate) -> KPI:
        """Create a new KPI linked to a strategy."""
        kpi_id = str(uuid.uuid4())
        
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (s:Strategy {id: $strategy_id})
                CREATE (k:KPI {
                    id: $id,
                    name: $name,
                    target_value: $target_value,
                    current_value: $current_value,
                    unit: $unit
                })
                CREATE (s)-[:HAS_KPI]->(k)
                RETURN k, s.id as strategy_id
                """,
                id=kpi_id,
                strategy_id=kpi.strategy_id,
                name=kpi.name,
                target_value=kpi.target_value,
                current_value=kpi.current_value,
                unit=kpi.unit
            )
            record = result.single()
            node = record["k"]
            
            achievement = (node["current_value"] / node["target_value"] * 100) if node["target_value"] > 0 else 0
            
            return KPI(
                id=node["id"],
                name=node["name"],
                target_value=node["target_value"],
                current_value=node["current_value"],
                unit=node["unit"],
                strategy_id=record["strategy_id"],
                achievement_rate=round(achievement, 1)
            )
    
    def get_kpis_for_strategy(self, strategy_id: str) -> List[KPI]:
        """Get all KPIs for a strategy."""
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (s:Strategy {id: $strategy_id})-[:HAS_KPI]->(k:KPI)
                RETURN k, s.id as strategy_id
                """,
                strategy_id=strategy_id
            )
            
            kpis = []
            for record in result:
                node = record["k"]
                achievement = (node["current_value"] / node["target_value"] * 100) if node["target_value"] > 0 else 0
                
                kpis.append(KPI(
                    id=node["id"],
                    name=node["name"],
                    target_value=node["target_value"],
                    current_value=node["current_value"],
                    unit=node["unit"],
                    strategy_id=record["strategy_id"],
                    achievement_rate=round(achievement, 1)
                ))
            
            return kpis
    
    def update_kpi(self, kpi_id: str, update: KPIUpdate) -> Optional[KPI]:
        """Update a KPI."""
        with self.db.get_session() as session:
            set_clauses = []
            params = {"id": kpi_id}
            
            if update.name is not None:
                set_clauses.append("k.name = $name")
                params["name"] = update.name
            if update.target_value is not None:
                set_clauses.append("k.target_value = $target_value")
                params["target_value"] = update.target_value
            if update.current_value is not None:
                set_clauses.append("k.current_value = $current_value")
                params["current_value"] = update.current_value
            if update.unit is not None:
                set_clauses.append("k.unit = $unit")
                params["unit"] = update.unit
            
            if not set_clauses:
                return None
            
            query = f"""
                MATCH (s:Strategy)-[:HAS_KPI]->(k:KPI {{id: $id}})
                SET {', '.join(set_clauses)}
                RETURN k, s.id as strategy_id
            """
            result = session.run(query, **params)
            record = result.single()
            
            if not record:
                return None
            
            node = record["k"]
            achievement = (node["current_value"] / node["target_value"] * 100) if node["target_value"] > 0 else 0
            
            return KPI(
                id=node["id"],
                name=node["name"],
                target_value=node["target_value"],
                current_value=node["current_value"],
                unit=node["unit"],
                strategy_id=record["strategy_id"],
                achievement_rate=round(achievement, 1)
            )
    
    # ============ Initiative Methods ============
    
    def create_initiative(self, initiative: InitiativeCreate) -> Initiative:
        """Create a new initiative linked to a strategy."""
        initiative_id = str(uuid.uuid4())
        
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (s:Strategy {id: $strategy_id})
                CREATE (i:Initiative {
                    id: $id,
                    name: $name,
                    start_date: $start_date,
                    end_date: $end_date,
                    status: $status,
                    owner: $owner
                })
                CREATE (s)-[:EXECUTED_BY]->(i)
                RETURN i, s.id as strategy_id
                """,
                id=initiative_id,
                strategy_id=initiative.strategy_id,
                name=initiative.name,
                start_date=initiative.start_date.isoformat(),
                end_date=initiative.end_date.isoformat(),
                status=initiative.status.value,
                owner=initiative.owner or ""
            )
            record = result.single()
            node = record["i"]
            
            return Initiative(
                id=node["id"],
                name=node["name"],
                start_date=datetime.fromisoformat(node["start_date"]),
                end_date=datetime.fromisoformat(node["end_date"]),
                status=node["status"],
                owner=node["owner"],
                strategy_id=record["strategy_id"]
            )
    
    def get_initiatives_for_strategy(self, strategy_id: str) -> List[Initiative]:
        """Get all initiatives for a strategy."""
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (s:Strategy {id: $strategy_id})-[:EXECUTED_BY]->(i:Initiative)
                RETURN i, s.id as strategy_id
                ORDER BY i.start_date
                """,
                strategy_id=strategy_id
            )
            
            initiatives = []
            for record in result:
                node = record["i"]
                initiatives.append(Initiative(
                    id=node["id"],
                    name=node["name"],
                    start_date=datetime.fromisoformat(node["start_date"]),
                    end_date=datetime.fromisoformat(node["end_date"]),
                    status=node["status"],
                    owner=node.get("owner", ""),
                    strategy_id=record["strategy_id"]
                ))
            
            return initiatives
    
    def get_all_initiatives(self) -> List[Initiative]:
        """Get all initiatives."""
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (s:Strategy)-[:EXECUTED_BY]->(i:Initiative)
                RETURN i, s.id as strategy_id
                ORDER BY i.start_date
                """
            )
            
            initiatives = []
            for record in result:
                node = record["i"]
                initiatives.append(Initiative(
                    id=node["id"],
                    name=node["name"],
                    start_date=datetime.fromisoformat(node["start_date"]),
                    end_date=datetime.fromisoformat(node["end_date"]),
                    status=node["status"],
                    owner=node.get("owner", ""),
                    strategy_id=record["strategy_id"]
                ))
            
            return initiatives
    
    def update_initiative(self, initiative_id: str, update: InitiativeUpdate) -> Optional[Initiative]:
        """Update an initiative."""
        with self.db.get_session() as session:
            set_clauses = []
            params = {"id": initiative_id}
            
            if update.name is not None:
                set_clauses.append("i.name = $name")
                params["name"] = update.name
            if update.start_date is not None:
                set_clauses.append("i.start_date = $start_date")
                params["start_date"] = update.start_date.isoformat()
            if update.end_date is not None:
                set_clauses.append("i.end_date = $end_date")
                params["end_date"] = update.end_date.isoformat()
            if update.status is not None:
                set_clauses.append("i.status = $status")
                params["status"] = update.status.value
            if update.owner is not None:
                set_clauses.append("i.owner = $owner")
                params["owner"] = update.owner
            
            if not set_clauses:
                return None
            
            query = f"""
                MATCH (s:Strategy)-[:EXECUTED_BY]->(i:Initiative {{id: $id}})
                SET {', '.join(set_clauses)}
                RETURN i, s.id as strategy_id
            """
            result = session.run(query, **params)
            record = result.single()
            
            if not record:
                return None
            
            node = record["i"]
            return Initiative(
                id=node["id"],
                name=node["name"],
                start_date=datetime.fromisoformat(node["start_date"]),
                end_date=datetime.fromisoformat(node["end_date"]),
                status=node["status"],
                owner=node.get("owner", ""),
                strategy_id=record["strategy_id"]
            )

