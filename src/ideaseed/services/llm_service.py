from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from src.ideaseed.config import settings
from src.ideaseed.prompts import SYSTEM_PROMPT


class LLMService:
    def __init__(self) -> None:
        self._enabled = bool(settings.openai_api_key)
        self._llm = None
        if self._enabled:
            self._llm = ChatOpenAI(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
                temperature=0.4,
            )

    @property
    def enabled(self) -> bool:
        return self._enabled

    def respond(self, user_prompt: str) -> str:
        if not self._enabled or self._llm is None:
            return (
                "Evolution signal: your idea gained a clearer focus.\n\n"
                "Connection signal: it can be linked to your prior exploration trajectory.\n\n"
                "Inspiration questions:\n"
                "1. Which assumption in this idea is most uncertain?\n"
                "2. What is the smallest experiment you can run in 24 hours?\n\n"
                "Next actions:\n"
                "- Rewrite the idea in one sentence with a concrete user outcome.\n"
                "- List one constraint and one resource you already have.\n"
                "- Define a tiny validation step and a success signal."
            )

        response = self._llm.invoke(
            [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_prompt)]
        )
        return response.content
