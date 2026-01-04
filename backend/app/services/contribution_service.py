from typing import List, Optional
from datetime import datetime
import uuid

from ..database import Neo4jDatabase
from ..models import Contribution, StrategyContribution


class ContributionService:
    """Service for calculating and managing contribution metrics."""
    
    def __init__(self, db: Neo4jDatabase):
        self.db = db
    
    def calculate_kpi_contribution(self, kpi_id: str) -> List[Contribution]:
        """Calculate individual contributions to a KPI."""
        with self.db.get_session() as session:
            # Get all task instances that contributed to this KPI
            result = session.run(
                """
                MATCH (k:KPI {id: $kpi_id})<-[:CONTRIBUTES_TO]-(t:TaskInstance)-[:PERFORMED_BY]->(e:Employee)
                OPTIONAL MATCH (e)-[:HAS_CONTRIBUTION]->(c:Contribution)-[:IMPACTS]->(k)
                RETURN e.id as employee_id, e.name as employee_name, 
                       sum(coalesce(c.value, 1)) as total_value,
                       sum(coalesce(c.weight, 1)) as total_weight
                """,
                kpi_id=kpi_id
            )
            
            contributions = []
            total_contribution = 0
            
            records = list(result)
            for record in records:
                total_contribution += record["total_value"] * record["total_weight"]
            
            for record in records:
                value = record["total_value"] * record["total_weight"]
                rate = (value / total_contribution * 100) if total_contribution > 0 else 0
                
                contributions.append(Contribution(
                    employee_id=record["employee_id"],
                    employee_name=record["employee_name"],
                    kpi_id=kpi_id,
                    value=record["total_value"],
                    weight=record["total_weight"],
                    contribution_rate=round(rate, 2)
                ))
            
            return sorted(contributions, key=lambda x: x.contribution_rate, reverse=True)
    
    def get_employee_strategy_contributions(self, employee_id: str) -> List[StrategyContribution]:
        """Get an employee's contributions to all strategies."""
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (e:Employee {id: $employee_id})
                MATCH (s:Strategy)-[:HAS_KPI]->(k:KPI)
                OPTIONAL MATCH (e)-[:HAS_CONTRIBUTION]->(c:Contribution)-[:IMPACTS]->(k)
                WITH s, sum(coalesce(c.value * c.weight, 0)) as my_contribution
                WHERE my_contribution > 0
                
                // Calculate team average
                MATCH (s)-[:HAS_KPI]->(k2:KPI)
                OPTIONAL MATCH (e2:Employee)-[:HAS_CONTRIBUTION]->(c2:Contribution)-[:IMPACTS]->(k2)
                WITH s, my_contribution, avg(coalesce(c2.value * c2.weight, 0)) as team_avg
                
                // Get total contribution for ranking
                MATCH (s)-[:HAS_KPI]->(k3:KPI)
                OPTIONAL MATCH (e3:Employee)-[:HAS_CONTRIBUTION]->(c3:Contribution)-[:IMPACTS]->(k3)
                WITH s, my_contribution, team_avg, 
                     collect({emp_id: e3.id, contribution: sum(c3.value * c3.weight)}) as all_contributions
                
                RETURN s.id as strategy_id, s.name as strategy_name,
                       my_contribution, team_avg, all_contributions
                ORDER BY my_contribution DESC
                """,
                employee_id=employee_id
            )
            
            contributions = []
            for record in result:
                # Calculate rank
                all_contribs = record["all_contributions"]
                sorted_contribs = sorted(
                    [c for c in all_contribs if c["contribution"] > 0],
                    key=lambda x: x["contribution"],
                    reverse=True
                )
                rank = next(
                    (i + 1 for i, c in enumerate(sorted_contribs) if c["emp_id"] == employee_id),
                    0
                )
                
                contributions.append(StrategyContribution(
                    strategy_id=record["strategy_id"],
                    strategy_name=record["strategy_name"],
                    total_contribution=record["my_contribution"],
                    rank=rank,
                    team_average=record["team_avg"] or 0
                ))
            
            return contributions
    
    def record_contribution(
        self,
        employee_id: str,
        kpi_id: str,
        value: float,
        weight: float = 1.0
    ) -> Contribution:
        """Record a contribution from an employee to a KPI."""
        contribution_id = str(uuid.uuid4())
        
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (e:Employee {id: $employee_id})
                MATCH (k:KPI {id: $kpi_id})
                CREATE (c:Contribution {
                    id: $id,
                    value: $value,
                    weight: $weight,
                    created_at: $created_at
                })
                CREATE (e)-[:HAS_CONTRIBUTION]->(c)
                CREATE (c)-[:IMPACTS]->(k)
                RETURN e.id as employee_id, e.name as employee_name, k.id as kpi_id
                """,
                id=contribution_id,
                employee_id=employee_id,
                kpi_id=kpi_id,
                value=value,
                weight=weight,
                created_at=datetime.utcnow().isoformat()
            )
            record = result.single()
            
            return Contribution(
                employee_id=record["employee_id"],
                employee_name=record["employee_name"],
                kpi_id=record["kpi_id"],
                value=value,
                weight=weight,
                contribution_rate=0  # Will be calculated when needed
            )
    
    def get_strategy_contributors(self, strategy_id: str, limit: int = 10) -> List[Contribution]:
        """Get top contributors to a strategy."""
        with self.db.get_session() as session:
            result = session.run(
                """
                MATCH (s:Strategy {id: $strategy_id})-[:HAS_KPI]->(k:KPI)
                MATCH (e:Employee)-[:HAS_CONTRIBUTION]->(c:Contribution)-[:IMPACTS]->(k)
                WITH e, k, sum(c.value * c.weight) as contribution
                WITH e, sum(contribution) as total_contribution
                ORDER BY total_contribution DESC
                LIMIT $limit
                
                // Calculate contribution rate
                WITH collect({employee: e, contribution: total_contribution}) as contributors,
                     sum(total_contribution) as grand_total
                UNWIND contributors as contrib
                RETURN contrib.employee.id as employee_id,
                       contrib.employee.name as employee_name,
                       contrib.contribution as total_contribution,
                       CASE WHEN grand_total > 0 
                            THEN contrib.contribution / grand_total * 100 
                            ELSE 0 END as contribution_rate
                """,
                strategy_id=strategy_id,
                limit=limit
            )
            
            contributions = []
            for record in result:
                contributions.append(Contribution(
                    employee_id=record["employee_id"],
                    employee_name=record["employee_name"],
                    kpi_id="",  # Aggregated across all KPIs
                    value=record["total_contribution"],
                    weight=1.0,
                    contribution_rate=round(record["contribution_rate"], 2)
                ))
            
            return contributions
    
    def create_employee(self, name: str, role: str, department: str = "") -> dict:
        """Create an employee record."""
        employee_id = str(uuid.uuid4())
        
        with self.db.get_session() as session:
            result = session.run(
                """
                CREATE (e:Employee {
                    id: $id,
                    name: $name,
                    role: $role,
                    department: $department,
                    created_at: $created_at
                })
                RETURN e
                """,
                id=employee_id,
                name=name,
                role=role,
                department=department,
                created_at=datetime.utcnow().isoformat()
            )
            record = result.single()
            node = record["e"]
            
            return {
                "id": node["id"],
                "name": node["name"],
                "role": node["role"],
                "department": node["department"]
            }
    
    def get_employee_dashboard(self, employee_id: str) -> dict:
        """Get dashboard data for an employee."""
        with self.db.get_session() as session:
            # Get employee info
            employee_result = session.run(
                "MATCH (e:Employee {id: $id}) RETURN e",
                id=employee_id
            )
            emp_record = employee_result.single()
            if not emp_record:
                return None
            
            employee = emp_record["e"]
            
            # Get contributed strategies
            strategies = self.get_employee_strategy_contributions(employee_id)
            
            # Get recent contributions
            recent_result = session.run(
                """
                MATCH (e:Employee {id: $id})-[:HAS_CONTRIBUTION]->(c:Contribution)-[:IMPACTS]->(k:KPI)
                MATCH (s:Strategy)-[:HAS_KPI]->(k)
                RETURN c, k.name as kpi_name, s.name as strategy_name
                ORDER BY c.created_at DESC
                LIMIT 10
                """,
                id=employee_id
            )
            
            recent = []
            for record in recent_result:
                c = record["c"]
                recent.append({
                    "kpi_name": record["kpi_name"],
                    "strategy_name": record["strategy_name"],
                    "value": c["value"],
                    "created_at": c["created_at"]
                })
            
            # Calculate summary stats
            total_contribution = sum(s.total_contribution for s in strategies)
            strategies_count = len(strategies)
            
            return {
                "employee": {
                    "id": employee["id"],
                    "name": employee["name"],
                    "role": employee["role"],
                    "department": employee.get("department", "")
                },
                "summary": {
                    "total_contribution": total_contribution,
                    "strategies_count": strategies_count,
                    "top_rank": min((s.rank for s in strategies), default=0)
                },
                "strategies": [
                    {
                        "id": s.strategy_id,
                        "name": s.strategy_name,
                        "contribution": s.total_contribution,
                        "rank": s.rank,
                        "team_average": s.team_average
                    }
                    for s in strategies[:5]
                ],
                "recent_contributions": recent
            }

