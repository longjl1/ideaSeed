# IdeaSeed MVP

IdeaSeed is an idea evolution system, not an idea generation system.
It tracks user-agent interaction as graph memory and uses that trajectory to inspire next moves.

## Stack

- Streamlit (UI)
- LangGraph (agent workflow)
- Neo4j (graph memory, optional in MVP)
- OpenAI-compatible LLM via `langchain-openai`

## Quick Start

1. Sync environment with `uv`:

```powershell
uv sync
```

2. Configure env:

```powershell
Copy-Item .env.example .env
```

Fill `OPENAI_API_KEY`.  
Set `IDEASEED_USE_NEO4J=true` only when your Neo4j is up and credentials are correct.

3. Run app:

```powershell
uv run streamlit run app.py
```

4. Optional: generate/update lockfile

```powershell
uv lock
```

## MVP Features

- Conversational idea evolution
- Action tracing (questioning, reframing, linking history)
- Idea/Action nodes persisted to graph store
- Inspiration hints and next-step suggestions
- Tree view and session timeline in UI

## Project Structure

```text
app.py
src/
  ideaseed/
    config.py
    models.py
    prompts.py
    graph_workflow.py
    services/
      llm_service.py
    store/
      base.py
      memory_store.py
      neo4j_store.py
```

## Notes

- If Neo4j is disabled or unavailable, app runs with in-memory store.
- This MVP is intentionally opinionated: it pushes reflective prompts over full-solution generation.
