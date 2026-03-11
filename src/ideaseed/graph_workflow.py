import uuid
from datetime import datetime, timezone
from typing import Any, Dict

from langgraph.graph import END, StateGraph

from src.ideaseed.models import ParsedInput, WorkflowState
from src.ideaseed.prompts import build_user_prompt
from src.ideaseed.services.llm_service import LLMService
from src.ideaseed.store.base import BaseGraphStore


class IdeaSeedWorkflow:
    def __init__(self, store: BaseGraphStore) -> None:
        self._store = store
        self._llm = LLMService()
        self._graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(WorkflowState)

        graph.add_node("parse_input", self._parse_input)
        graph.add_node("link_history", self._link_history)
        graph.add_node("generate_reply", self._generate_reply)
        graph.add_node("write_graph", self._write_graph)

        graph.set_entry_point("parse_input")
        graph.add_edge("parse_input", "link_history")
        graph.add_edge("link_history", "generate_reply")
        graph.add_edge("generate_reply", "write_graph")
        graph.add_edge("write_graph", END)
        return graph.compile()

    def run(self, session_id: str, user_input: str) -> Dict[str, Any]:
        init_state: WorkflowState = {
            "session_id": session_id,
            "user_input": user_input,
            "parsed": {},
            "related_ideas": [],
            "assistant_reply": "",
            "created_idea_id": "",
            "created_action_ids": [],
        }
        return self._graph.invoke(init_state)

    def _parse_input(self, state: WorkflowState) -> Dict[str, Any]:
        text = state["user_input"].strip()
        parsed = ParsedInput(
            intent="explore" if "?" in text else "evolve",
            goal=text[:120],
            constraints="unknown",
            theme=_infer_theme(text),
        )
        return {"parsed": parsed.model_dump()}

    def _link_history(self, state: WorkflowState) -> Dict[str, Any]:
        related = self._store.find_related_ideas(
            session_id=state["session_id"], text=state["user_input"], limit=5
        )
        return {"related_ideas": related}

    def _generate_reply(self, state: WorkflowState) -> Dict[str, Any]:
        prompt = build_user_prompt(
            user_input=state["user_input"],
            parsed=state["parsed"],
            related_ideas=state["related_ideas"],
        )
        reply = self._llm.respond(prompt)
        return {"assistant_reply": reply}

    def _write_graph(self, state: WorkflowState) -> Dict[str, Any]:
        now = datetime.now(timezone.utc).isoformat()
        idea_id = f"idea-{uuid.uuid4().hex[:10]}"
        action_ids = [
            f"action-{uuid.uuid4().hex[:10]}",
            f"action-{uuid.uuid4().hex[:10]}",
        ]
        parent_id = state["related_ideas"][0]["id"] if state["related_ideas"] else None

        self._store.upsert_idea_node(
            node_id=idea_id,
            session_id=state["session_id"],
            text=state["user_input"],
            theme=state["parsed"].get("theme", "general"),
            timestamp=now,
            parent_idea_id=parent_id,
        )
        self._store.create_action_node(
            action_id=action_ids[0],
            session_id=state["session_id"],
            action_type="question",
            detail="Agent asked reflective questions.",
            idea_id=idea_id,
            timestamp=now,
        )
        self._store.create_action_node(
            action_id=action_ids[1],
            session_id=state["session_id"],
            action_type="reframe",
            detail="Agent reframed idea with next actions.",
            idea_id=idea_id,
            timestamp=now,
        )
        return {"created_idea_id": idea_id, "created_action_ids": action_ids}


def _infer_theme(text: str) -> str:
    lowered = text.lower()
    if any(k in lowered for k in ["product", "app", "feature", "用户", "产品"]):
        return "product"
    if any(k in lowered for k in ["market", "business", "增长", "商业"]):
        return "business"
    if any(k in lowered for k in ["research", "study", "实验", "研究"]):
        return "research"
    return "general"
