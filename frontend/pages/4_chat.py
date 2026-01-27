"""
RepoPilot AI - Regular Chat
General AI chat without repository grounding.
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css

st.set_page_config(
    page_title="AI Chat | RepoPilot AI",
    page_icon="💬",
    layout="wide",
)

inject_custom_css()


def get_llm_response(messages: list, temperature: float = 0.7) -> str:
    """Get response from LLM without RAG grounding."""
    from ml_models.llm_client import get_llm_client
    
    client = get_llm_client()
    
    system_prompt = """You are a helpful AI coding assistant. 
You help developers with:
- Code explanation
- Bug fixing
- Best practices
- Architecture advice
- General programming questions

Be concise and helpful. Use markdown formatting for code blocks."""
    
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    
    result = client.chat(
        messages=full_messages,
        temperature=temperature,
    )
    
    return result.get("content", "No response generated.")


def main():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    st.markdown("# 💬 AI Chat")
    st.caption("**General AI assistant** - not grounded to any repository")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Settings")
        
        temperature = st.slider(
            "Creativity",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="Higher = more creative, Lower = more focused"
        )
        
        st.markdown("---")
        
        st.markdown("### ℹ️ About")
        st.info("""
**AI Chat** is for general coding questions.

For repository-specific questions with source citations, use **🎯 RAG Chat** instead.
        """)
        
        st.markdown("---")
        
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    
    # Suggestion chips for empty chat
    if not st.session_state.chat_history:
        st.markdown("### 💡 Try asking:")
        
        suggestions = [
            "Explain async/await in Python",
            "What's the difference between REST and GraphQL?",
            "How do I handle errors in JavaScript?",
            "Best practices for API design",
        ]
        
        cols = st.columns(2)
        for i, suggestion in enumerate(suggestions):
            with cols[i % 2]:
                if st.button(suggestion, key=f"sug_{i}", use_container_width=True):
                    st.session_state.pending_chat = suggestion
                    st.rerun()
    
    # Chat history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    
    # Handle pending
    pending = st.session_state.pop("pending_chat", None)
    
    # Chat input
    prompt = pending or st.chat_input("Ask anything about coding...")
    
    if prompt:
        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt,
        })
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Build messages for context
                    messages = [
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.chat_history[-10:]  # Last 10 messages
                    ]
                    
                    response = get_llm_response(messages, temperature)
                    st.markdown(response)
                    
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response,
                    })
                
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    if "401" in str(e):
                        st.info("💡 Check your API key in .env")


if __name__ == "__main__":
    main()
