from typing import Dict, List, Optional

from neo4j import GraphDatabase

from src.ideaseed.config import Settings

from .base import BaseGraphStore


class Neo4jGraphStore(BaseGraphStore):
    name = "neo4j"

    def __init__(self, uri: str, username: str, password: str) -> None:
        self._driver = GraphDatabase.driver(uri, auth=(username, password))
        self._init_constraints()

    @classmethod
    def from_settings(cls, settings: Settings) -> "Neo4jGraphStore":
        return cls(
            uri=settings.neo4j_uri,
            username=settings.neo4j_username,
            password=settings.neo4j_password,
        )

    def close(self) -> None:
        self._driver.close()

    def _init_constraints(self) -> None:
        with self._driver.session() as session:
            session.run(
                "CREATE CONSTRAINT idea_id_unique IF NOT EXISTS FOR (i:IdeaNode) REQUIRE i.id IS UNIQUE"
            )
            session.run(
                "CREATE CONSTRAINT action_id_unique IF NOT EXISTS FOR (a:ActionNode) REQUIRE a.id IS UNIQUE"
            )

    def upsert_idea_node(
        self,
        node_id: str,
        session_id: str,
        text: str,
        theme: str,
        timestamp: str,
        parent_idea_id: Optional[str] = None,
    ) -> None:
        query = """
        MERGE (i:IdeaNode {id: $id})
        SET i.session_id = $session_id,
            i.text = $text,
            i.theme = $theme,
            i.timestamp = $timestamp,
            i.parent_idea_id = $parent_idea_id
        """
        with self._driver.session() as session:
            session.run(
                query,
                id=node_id,
                session_id=session_id,
                text=text,
                theme=theme,
                timestamp=timestamp,
                parent_idea_id=parent_idea_id,
            )
            if parent_idea_id:
                session.run(
                    """
                    MATCH (p:IdeaNode {id: $parent_id}), (c:IdeaNode {id: $child_id})
                    MERGE (p)-[:EVOLVES_TO]->(c)
                    """,
                    parent_id=parent_idea_id,
                    child_id=node_id,
                )

    def create_action_node(
        self,
        action_id: str,
        session_id: str,
        action_type: str,
        detail: str,
        idea_id: str,
        timestamp: str,
    ) -> None:
        with self._driver.session() as session:
            session.run(
                """
                MERGE (a:ActionNode {id: $action_id})
                SET a.session_id = $session_id,
                    a.action_type = $action_type,
                    a.detail = $detail,
                    a.idea_id = $idea_id,
                    a.timestamp = $timestamp
                WITH a
                MATCH (i:IdeaNode {id: $idea_id})
                MERGE (a)-[:ACTS_ON]->(i)
                """,
                action_id=action_id,
                session_id=session_id,
                action_type=action_type,
                detail=detail,
                idea_id=idea_id,
                timestamp=timestamp,
            )

    def get_idea_nodes(self, session_id: str) -> List[Dict[str, str]]:
        with self._driver.session() as session:
            rows = session.run(
                """
                MATCH (i:IdeaNode {session_id: $session_id})
                RETURN i.id AS id, i.text AS text, i.theme AS theme, i.timestamp AS timestamp, i.parent_idea_id AS parent_idea_id
                ORDER BY i.timestamp ASC
                """,
                session_id=session_id,
            )
            return [r.data() for r in rows]

    def get_action_nodes(self, session_id: str) -> List[Dict[str, str]]:
        with self._driver.session() as session:
            rows = session.run(
                """
                MATCH (a:ActionNode {session_id: $session_id})
                RETURN a.id AS id, a.action_type AS action_type, a.detail AS detail, a.idea_id AS idea_id, a.timestamp AS timestamp
                ORDER BY a.timestamp ASC
                """,
                session_id=session_id,
            )
            return [r.data() for r in rows]

    def find_related_ideas(self, session_id: str, text: str, limit: int = 5) -> List[Dict[str, str]]:
        with self._driver.session() as session:
            rows = session.run(
                """
                MATCH (i:IdeaNode {session_id: $session_id})
                WHERE toLower(i.text) CONTAINS toLower($text)
                RETURN i.id AS id, i.text AS text, i.theme AS theme, i.timestamp AS timestamp, i.parent_idea_id AS parent_idea_id
                ORDER BY i.timestamp DESC
                LIMIT $limit
                """,
                session_id=session_id,
                text=text[:30],
                limit=limit,
            )
            return [r.data() for r in rows]
