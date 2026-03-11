from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class BaseGraphStore(ABC):
    name: str = "base"

    @abstractmethod
    def upsert_idea_node(
        self,
        node_id: str,
        session_id: str,
        text: str,
        theme: str,
        timestamp: str,
        parent_idea_id: Optional[str] = None,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def create_action_node(
        self,
        action_id: str,
        session_id: str,
        action_type: str,
        detail: str,
        idea_id: str,
        timestamp: str,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_idea_nodes(self, session_id: str) -> List[Dict[str, str]]:
        raise NotImplementedError

    @abstractmethod
    def get_action_nodes(self, session_id: str) -> List[Dict[str, str]]:
        raise NotImplementedError

    @abstractmethod
    def find_related_ideas(self, session_id: str, text: str, limit: int = 5) -> List[Dict[str, str]]:
        raise NotImplementedError
