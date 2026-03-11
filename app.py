import uuid
from datetime import datetime

import streamlit as st

from src.ideaseed.config import settings
from src.ideaseed.graph_workflow import IdeaSeedWorkflow
from src.ideaseed.store.memory_store import MemoryGraphStore
from src.ideaseed.store.neo4j_store import Neo4jGraphStore


def init_state() -> None:
    if "session_id" not in st.session_state:
        st.session_state.session_id = f"session-{uuid.uuid4().hex[:8]}"
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "store" not in st.session_state:
        if settings.use_neo4j:
            try:
                st.session_state.store = Neo4jGraphStore.from_settings(settings)
            except Exception:
                st.session_state.store = MemoryGraphStore()
                st.sidebar.warning("Neo4j connection failed. Switched to memory store.")
        else:
            st.session_state.store = MemoryGraphStore()
    if "workflow" not in st.session_state:
        st.session_state.workflow = IdeaSeedWorkflow(store=st.session_state.store)


def render_sidebar() -> None:
    st.sidebar.title("IdeaSeed")
    st.sidebar.caption("Evolve ideas through interaction.")
    st.sidebar.write(f"Session: `{st.session_state.session_id}`")
    st.sidebar.write(f"Store: `{st.session_state.store.name}`")
    st.sidebar.write(f"Time: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`")

    if st.sidebar.button("Reset Session"):
        st.session_state.messages = []
        st.session_state.session_id = f"session-{uuid.uuid4().hex[:8]}"
        st.rerun()


def render_history() -> None:
    st.subheader("Conversation")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


def render_graph_views() -> None:
    st.subheader("Idea Tree / Action Timeline")
    ideas = st.session_state.store.get_idea_nodes(st.session_state.session_id)
    actions = st.session_state.store.get_action_nodes(st.session_state.session_id)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Idea Nodes**")
        if not ideas:
            st.caption("No idea nodes yet.")
        else:
            for node in ideas:
                st.write(f"- [{node['id']}] {node['text']}  (`{node['theme']}`)")
    with col2:
        st.markdown("**Action Nodes**")
        if not actions:
            st.caption("No action nodes yet.")
        else:
            for node in actions:
                st.write(
                    f"- [{node['id']}] {node['action_type']} -> {node['idea_id']} ({node['timestamp']})"
                )


def main() -> None:
    st.set_page_config(page_title="IdeaSeed", page_icon="🌱", layout="wide")
    st.title("IdeaSeed")
    st.caption("A system for evolving your ideas, not replacing your thinking.")

    init_state()
    render_sidebar()
    render_history()
    render_graph_views()

    if prompt := st.chat_input("Share your current seed idea or next thought..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        result = st.session_state.workflow.run(
            session_id=st.session_state.session_id, user_input=prompt
        )
        reply = result["assistant_reply"]
        st.session_state.messages.append({"role": "assistant", "content": reply})

        with st.chat_message("assistant"):
            st.markdown(reply)

        st.rerun()


if __name__ == "__main__":
    main()
