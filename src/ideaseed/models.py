from typing import Dict, List, Optional, TypedDict

from pydantic import BaseModel, Field


class IdeaNode(BaseModel):
    id: str
    session_id: str
    text: str
    theme: str = "general"
    timestamp: str
    parent_idea_id: Optional[str] = None


class ActionNode(BaseModel):
    id: str
    session_id: str
    action_type: str
    detail: str
    idea_id: str
    timestamp: str


class WorkflowState(TypedDict):
    session_id: str
    user_input: str
    parsed: Dict[str, str]
    related_ideas: List[Dict[str, str]]
    assistant_reply: str
    created_idea_id: str
    created_action_ids: List[str]


class ParsedInput(BaseModel):
    intent: str = Field(default="explore")
    goal: str = Field(default="clarify idea")
    constraints: str = Field(default="none")
    theme: str = Field(default="general")
