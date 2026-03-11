from collections import defaultdict
from typing import Dict, List, Optional

from .base import BaseGraphStore


class MemoryGraphStore(BaseGraphStore):
    name = "memory"

    def __init__(self) -> None:
        self._ideas: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        self._actions: Dict[str, List[Dict[str, str]]] = defaultdict(list)

    def upsert_idea_node(
        self,
        node_id: str,
        session_id: str,
        text: str,
        theme: str,
        timestamp: str,
        parent_idea_id: Optional[str] = None,
    ) -> None:
        self._ideas[session_id].append(
            {
                "id": node_id,
                "session_id": session_id,
                "text": text,
                "theme": theme,
                "timestamp": timestamp,
                "parent_idea_id": parent_idea_id or "",
            }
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
        self._actions[session_id].append(
            {
                "id": action_id,
                "session_id": session_id,
                "action_type": action_type,
                "detail": detail,
                "idea_id": idea_id,
                "timestamp": timestamp,
            }
        )

    def get_idea_nodes(self, session_id: str) -> List[Dict[str, str]]:
        return self._ideas[session_id]

    def get_action_nodes(self, session_id: str) -> List[Dict[str, str]]:
        return self._actions[session_id]

    def find_related_ideas(self, session_id: str, text: str, limit: int = 5) -> List[Dict[str, str]]:
        tokens = {t.lower() for t in text.split() if len(t) > 2}
        candidates = []
        for item in self._ideas[session_id]:
            content_tokens = set(item["text"].lower().split())
            score = len(tokens.intersection(content_tokens))
            if score > 0:
                candidates.append((score, item))
        candidates.sort(key=lambda x: x[0], reverse=True)
        return [item for _, item in candidates[:limit]]
