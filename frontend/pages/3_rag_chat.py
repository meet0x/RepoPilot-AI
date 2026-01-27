"""
RepoPilot AI - RAG Chat (Grounded)
Chat with AI grounded in your repository content.
"""

import streamlit as st
import sys
from pathlib import Path
import json
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css

st.set_page_config(
    page_title="RAG Chat | RepoPilot AI",
    page_icon="🎯",
    layout="wide",
)

inject_custom_css()


def render_index_status():
    """Render repository index status."""
    repo_name = st.session_state.get("active_repo")
    
    if not repo_name:
        st.warning("⚠️ No repository selected")
        if st.button("🏠 Select Repository"):
            st.switch_page("pages/1_home.py")
        return False
    
    from backend.indexer import get_indexer
    from backend.repo_manager import get_repo_manager
    
    indexer = get_indexer()
    manager = get_repo_manager()
    
    chunks = indexer.get_chunks(repo_name)
    repo = manager.get_repository(repo_name)
    
    chunk_count = len(chunks) if chunks else 0
    
    if chunk_count == 0:
        st.warning("⚠️ Repository not indexed")
        if st.button("📚 Index Now"):
            with st.spinner("Indexing..."):
                stats = indexer.index_repository(repo_name, repo.local_path)
                st.success(f"Indexed {stats['chunks_created']} chunks!")
                st.rerun()
        return False
    
    # Count by type
    type_counts = {}
    for c in chunks:
        type_counts[c.chunk_type] = type_counts.get(c.chunk_type, 0) + 1
    
    st.success(f"✅ **{repo_name}** indexed")
    
    cols = st.columns(4)
    with cols[0]:
        st.metric("Chunks", chunk_count)
    with cols[1]:
        st.metric("Functions", type_counts.get('function', 0))
    with cols[2]:
        st.metric("Classes", type_counts.get('class', 0))
    with cols[3]:
        st.metric("Docs", type_counts.get('doc', 0))
    
    return True


def render_confidence_badge(confidence):
    """Render confidence indicator."""
    from backend.rag_engine import Confidence
    
    badges = {
        Confidence.HIGH: ("🎯 HIGH CONFIDENCE", "green"),
        Confidence.MEDIUM: ("⚡ MEDIUM CONFIDENCE", "orange"),
        Confidence.LOW: ("❓ LOW CONFIDENCE", "red"),
        Confidence.NONE: ("🚫 NO GROUNDING", "gray"),
    }
    
    if isinstance(confidence, str):
        try:
            confidence = Confidence(confidence)
        except:
            confidence = Confidence.LOW
    
    icon, color = badges.get(confidence, ("❓", "gray"))
    st.markdown(f":{color}[**{icon}**]")


def render_sources(sources):
    """Render source citations."""
    if not sources:
        return
    
    with st.expander(f"📎 **Sources** ({len(sources)} files)", expanded=True):
        for source in sources[:7]:
            file_path = source.file_path if hasattr(source, 'file_path') else source.get('file_path', '')
            start = source.start_line if hasattr(source, 'start_line') else source.get('start_line', 0)
            end = source.end_line if hasattr(source, 'end_line') else source.get('end_line', 0)
            name = source.name if hasattr(source, 'name') else source.get('name', '')
            chunk_type = source.chunk_type if hasattr(source, 'chunk_type') else source.get('chunk_type', '')
            
            st.code(f"{file_path}:L{start}-{end}  ({chunk_type}: {name})", language=None)


def render_explainability(response):
    """Render explainability panel."""
    with st.expander("📖 **Explainability**", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            if response.sub_queries and len(response.sub_queries) > 1:
                st.markdown("**🔍 Query Breakdown:**")
                for sq in response.sub_queries:
                    st.markdown(f"- {sq}")
            
            if response.assumptions:
                st.markdown("**⚠️ Assumptions:**")
                for a in response.assumptions:
                    st.markdown(f"- {a}")
        
        with col2:
            if response.missing_info:
                st.markdown("**❌ Missing Info:**")
                for m in response.missing_info:
                    st.markdown(f"- {m}")
            
            if response.risks:
                st.markdown("**⚡ Risks:**")
                for r in response.risks:
                    st.markdown(f"- {r}")


def render_refusal(response):
    """Render safe refusal message."""
    st.error("### 🛑 Cannot Answer Confidently")
    st.markdown(response.answer)


AGENTS = {
    "qa": {"icon": "❓", "name": "Q&A", "desc": "Answer questions about code"},
    "explainer": {"icon": "📖", "name": "Explainer", "desc": "Explain code in detail"},
    "codegen": {"icon": "⚡", "name": "CodeGen", "desc": "Generate code"},
    "testgen": {"icon": "🧪", "name": "TestGen", "desc": "Generate tests"},
    "reviewer": {"icon": "🔍", "name": "Reviewer", "desc": "Review code"},
    "docs": {"icon": "📝", "name": "DocGen", "desc": "Generate docs"},
}


def process_query(prompt: str):
    """Process query using RAG engine."""
    repo_name = st.session_state.get("active_repo")
    
    if not repo_name:
        return None, "Please select a repository first."
    
    from backend.rag_engine import get_rag_engine
    
    engine = get_rag_engine()
    response = engine.process_query(
        repo_name=repo_name,
        query=prompt,
        agent_type=st.session_state.get("rag_agent", "qa")
    )
    
    return response, None


def main():
    if "rag_history" not in st.session_state:
        st.session_state.rag_history = []
    if "rag_agent" not in st.session_state:
        st.session_state.rag_agent = "qa"
    
    st.markdown("# 🎯 RAG Chat")
    st.caption("**Grounded answers** from your repository - every response cites sources")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 📊 Index Status")
        is_ready = render_index_status()
        
        st.markdown("---")
        
        st.markdown("### 🤖 Agent")
        agent_choice = st.selectbox(
            "Select agent",
            options=list(AGENTS.keys()),
            format_func=lambda x: f"{AGENTS[x]['icon']} {AGENTS[x]['name']}",
            key="rag_agent"
        )
        st.caption(AGENTS[agent_choice]['desc'])
        
        st.markdown("---")
        
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.rag_history = []
            st.rerun()
    
    if not is_ready:
        st.info("👆 Index your repository to start using RAG Chat")
        return
    
    # Chat history
    for msg in st.session_state.rag_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg.get("content", msg.get("answer", "")))
            if msg["role"] == "assistant" and msg.get("confidence"):
                render_confidence_badge(msg["confidence"])
    
    # Chat input
    prompt = st.chat_input("Ask about your codebase...")
    
    if prompt:
        st.session_state.rag_history.append({
            "role": "user",
            "content": prompt,
        })
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("🔍 Searching repository..."):
                try:
                    response, error = process_query(prompt)
                    
                    if error:
                        st.error(error)
                    elif response:
                        if response.is_refusal:
                            render_refusal(response)
                        else:
                            st.markdown(response.answer)
                            render_confidence_badge(response.confidence)
                            render_sources(response.sources)
                            render_explainability(response)
                        
                        st.session_state.rag_history.append({
                            "role": "assistant",
                            "answer": response.answer,
                            "confidence": response.confidence.value if hasattr(response.confidence, 'value') else str(response.confidence),
                            "is_refusal": response.is_refusal,
                        })
                
                except Exception as e:
                    st.error(f"❌ {str(e)}")


if __name__ == "__main__":
    main()
