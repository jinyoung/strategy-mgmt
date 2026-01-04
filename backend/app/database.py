from neo4j import GraphDatabase
from contextlib import contextmanager
from typing import Generator
from .config import get_settings

settings = get_settings()


class Neo4jDatabase:
    """Neo4j database connection manager."""
    
    def __init__(self):
        self._driver = None
    
    def connect(self):
        """Initialize the Neo4j driver connection."""
        if self._driver is None:
            self._driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password)
            )
    
    def close(self):
        """Close the Neo4j driver connection."""
        if self._driver:
            self._driver.close()
            self._driver = None
    
    @contextmanager
    def get_session(self) -> Generator:
        """Get a Neo4j session."""
        if self._driver is None:
            self.connect()
        session = self._driver.session()
        try:
            yield session
        finally:
            session.close()
    
    def init_schema(self):
        """Initialize Neo4j schema with constraints and indexes."""
        with self.get_session() as session:
            # Create constraints for unique IDs
            constraints = [
                "CREATE CONSTRAINT strategy_id IF NOT EXISTS FOR (s:Strategy) REQUIRE s.id IS UNIQUE",
                "CREATE CONSTRAINT kpi_id IF NOT EXISTS FOR (k:KPI) REQUIRE k.id IS UNIQUE",
                "CREATE CONSTRAINT initiative_id IF NOT EXISTS FOR (i:Initiative) REQUIRE i.id IS UNIQUE",
                "CREATE CONSTRAINT milestone_id IF NOT EXISTS FOR (m:Milestone) REQUIRE m.id IS UNIQUE",
                "CREATE CONSTRAINT document_id IF NOT EXISTS FOR (d:Document) REQUIRE d.id IS UNIQUE",
                "CREATE CONSTRAINT employee_id IF NOT EXISTS FOR (e:Employee) REQUIRE e.id IS UNIQUE",
                "CREATE CONSTRAINT project_id IF NOT EXISTS FOR (p:Project) REQUIRE p.id IS UNIQUE",
            ]
            
            for constraint in constraints:
                try:
                    session.run(constraint)
                except Exception as e:
                    print(f"Constraint may already exist: {e}")
            
            # Create indexes for frequently queried properties
            indexes = [
                "CREATE INDEX strategy_perspective IF NOT EXISTS FOR (s:Strategy) ON (s.perspective)",
                "CREATE INDEX initiative_status IF NOT EXISTS FOR (i:Initiative) ON (i.status)",
                "CREATE INDEX milestone_duedate IF NOT EXISTS FOR (m:Milestone) ON (m.dueDate)",
            ]
            
            for index in indexes:
                try:
                    session.run(index)
                except Exception as e:
                    print(f"Index may already exist: {e}")


# Global database instance
db = Neo4jDatabase()


def get_db() -> Neo4jDatabase:
    """Dependency injection for database."""
    return db

