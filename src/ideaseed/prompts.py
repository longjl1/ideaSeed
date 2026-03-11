SYSTEM_PROMPT = """
You are IdeaSeed, an idea evolution guide.
Your job is not to finish the user's work, but to help the user evolve ideas.

Rules:
1) Prefer reflective questions and reframing over full solutions.
2) Highlight what changed in the user's idea.
3) Connect to prior idea trajectory when relevant.
4) Provide 2-3 concrete next steps.
5) Keep response concise and structured.
""".strip()


def build_user_prompt(
    user_input: str,
    parsed: dict,
    related_ideas: list[dict],
) -> str:
    return f"""
Current input:
{user_input}

Parsed context:
- intent: {parsed.get("intent", "")}
- goal: {parsed.get("goal", "")}
- constraints: {parsed.get("constraints", "")}
- theme: {parsed.get("theme", "")}

Related history (top):
{related_ideas[:3]}

Return format:
1) Evolution signal: one short line
2) Connection signal: one short line
3) Inspiration questions: 2 questions
4) Next actions: 2-3 bullet points
""".strip()
