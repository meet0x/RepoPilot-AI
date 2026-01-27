"""
RepoPilot AI - Main Application
Premium multi-page Streamlit app for repository analysis and AI chat.
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from frontend.static.styles import inject_custom_css

# Page configuration
st.set_page_config(
    page_title="RepoPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "# RepoPilot AI\nYour intelligent code companion.",
    }
)

# Initialize theme
if "app_theme" not in st.session_state:
    st.session_state.app_theme = "dark"

# Inject custom CSS with theme
inject_custom_css(st.session_state.app_theme)


def init_session_state():
    """Initialize all session state variables."""
    defaults = {
        # Repository state
        "active_repo": None,
        "repos_loaded": False,
        "selected_file": None,
        
        # Chat state
        "ai_chat_history": [],
        "active_agent": "qa",
        
        # UI state
        "show_stats": False,
        "export_chat": False,
        "delete_repo": None,
        
        # Settings
        "enable_reasoning": True,
        "temperature": 0.7,
        "theme": "dark",
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar():
    """Render the main sidebar navigation."""
    with st.sidebar:
        # Logo and title
        st.markdown("""
            <div style="text-align: center; padding: 1rem 0;">
                <h1 style="font-size: 2rem; margin: 0;">🚀 RepoPilot</h1>
                <p style="color: var(--text-muted); margin-top: 0.25rem;">AI-Powered Code Analysis</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Active repository indicator
        if st.session_state.active_repo:
            st.markdown(f"""
                <div class="glass-card" style="padding: 0.75rem; margin-bottom: 1rem;">
                    <div style="font-size: 0.75rem; color: var(--text-muted);">ACTIVE REPOSITORY</div>
                    <div style="font-weight: 600; color: var(--accent-primary);">
                        📁 {st.session_state.active_repo}
                    </div>
                </div>
            """, unsafe_allow_html=True)
        
        # Quick stats
        if st.session_state.active_repo:
            try:
                from backend.repo_manager import get_repo_manager
                manager = get_repo_manager()
                repo = manager.get_repository(st.session_state.active_repo)
                
                if repo:
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Files", repo.file_count)
                    with col2:
                        langs = len(repo.languages)
                        st.metric("Languages", langs)
            except:
                pass
        
        st.markdown("---")
        
        # AI Settings
        st.markdown("### ⚙️ AI Settings")
        
        st.session_state.enable_reasoning = st.toggle(
            "Enable Reasoning",
            value=st.session_state.enable_reasoning,
            help="Show step-by-step thinking process"
        )
        
        st.session_state.temperature = st.slider(
            "Creativity",
            min_value=0.0,
            max_value=1.0,
            value=st.session_state.temperature,
            step=0.1,
            help="Higher = more creative, Lower = more focused"
        )
        
        st.markdown("---")
        
        # Quick actions
        st.markdown("### ⚡ Quick Actions")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄", help="Refresh", use_container_width=True):
                st.rerun()
        with col2:
            if st.button("🗑️", help="Clear Chat", use_container_width=True):
                st.session_state.ai_chat_history = []
                st.rerun()
        
        # Footer
        st.markdown("---")
        st.caption("Powered by NVIDIA Nemotron-3")
        st.caption("via OpenRouter")


def main():
    """Main application entry point."""
    init_session_state()
    render_sidebar()
    
    # Main content - Welcome page
    st.markdown("""
        <div style="text-align: center; padding: 3rem 0;">
            <h1 style="font-size: 3rem; margin-bottom: 0.5rem;">Welcome to RepoPilot AI</h1>
            <p style="font-size: 1.25rem; color: var(--text-secondary);">
                Clone repositories, analyze code, and chat with AI about your codebase
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Feature cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
            <div class="glass-card animate-slide-up" style="text-align: center; height: 200px;">
                <div style="font-size: 2.5rem; margin-bottom: 1rem;">📥</div>
                <h3>Clone Repos</h3>
                <p style="font-size: 0.9rem;">Enter any GitHub URL and clone repositories instantly</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Get Started", key="clone_btn", use_container_width=True):
            st.switch_page("pages/1_home.py")
    
    with col2:
        st.markdown("""
            <div class="glass-card animate-slide-up" style="text-align: center; height: 200px; animation-delay: 0.1s;">
                <div style="font-size: 2.5rem; margin-bottom: 1rem;">💬</div>
                <h3>AI Chat</h3>
                <p style="font-size: 0.9rem;">Ask questions about your code with context-aware AI</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Start Chatting", key="chat_btn", use_container_width=True):
            st.switch_page("pages/3_chat.py")
    
    with col3:
        st.markdown("""
            <div class="glass-card animate-slide-up" style="text-align: center; height: 200px; animation-delay: 0.2s;">
                <div style="font-size: 2.5rem; margin-bottom: 1rem;">🔍</div>
                <h3>Code Search</h3>
                <p style="font-size: 0.9rem;">Search across your entire codebase instantly</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Search Code", key="search_btn", use_container_width=True):
            st.switch_page("pages/4_search.py")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Advanced Features Section
    st.markdown("### 🚀 Advanced Capabilities")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Rainbow gradient for ROYGBIV theme
        gradient = "linear-gradient(135deg, #ff0000, #ff7f00, #ffff00, #00ff00, #0000ff, #4b0082, #9400d3)" if st.session_state.app_theme == "roygbiv" else "var(--gradient-primary)"
        
        st.markdown(f"""
            <div class="feature-card animate-fade-in" style="text-align: center; min-height: 180px;">
                <div style="
                    font-size: 2.5rem;
                    background: {gradient};
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    margin-bottom: 0.75rem;
                ">🚀</div>
                <h3 style="margin: 0 0 0.5rem 0;">Advanced Features</h3>
                <p style="font-size: 0.9rem; margin: 0;">
                    Query decomposition, pattern analysis, aligned code generation, PyTest generation, and more
                </p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Explore Features", key="adv_btn", use_container_width=True, type="primary"):
            st.switch_page("pages/7_advanced_features.py")
    
    with col2:
        st.markdown("""
            <div class="glass-card animate-fade-in" style="padding: 1.5rem;">
                <h4 style="margin-top: 0;">🎯 6 Advanced RAG Features</h4>
                <ul style="margin: 0; padding-left: 1.25rem; color: var(--text-secondary);">
                    <li>📚 Repository-aware Q&A</li>
                    <li>🔀 Automatic Query Decomposition</li>
                    <li>⚡ Pattern-aligned Code Generation</li>
                    <li>🧪 PyTest Generation</li>
                    <li>🔍 Pattern Consistency Analysis</li>
                    <li>🛡️ Safe Refusal / Hallucination Control</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Recent activity section
    try:
        from backend.repo_manager import get_repo_manager
        manager = get_repo_manager()
        repos = manager.list_repositories()
        
        if repos:
            st.markdown("### 📚 Recent Repositories")
            
            for repo in repos[:3]:
                langs = list(repo.languages.keys())[:3]
                lang_str = ", ".join(langs) if langs else "Unknown"
                
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"""
                        <div style="padding: 0.5rem 0;">
                            <span style="font-weight: 600;">📁 {repo.name}</span>
                            <span style="color: var(--text-muted); margin-left: 0.5rem;">{lang_str}</span>
                        </div>
                    """, unsafe_allow_html=True)
                with col2:
                    if st.button("Open", key=f"open_{repo.name}"):
                        st.session_state.active_repo = repo.name
                        st.switch_page("pages/2_explorer.py")
                with col3:
                    if st.button("Chat", key=f"chat_{repo.name}"):
                        st.session_state.active_repo = repo.name
                        st.switch_page("pages/3_chat.py")
    except:
        pass
    
    # Keyboard shortcuts hint
    st.markdown("""
        <div style="position: fixed; bottom: 1rem; right: 1rem; 
                    background: var(--bg-card); padding: 0.75rem 1rem; 
                    border-radius: 8px; border: 1px solid var(--border-color);">
            <span style="color: var(--text-muted); font-size: 0.8rem;">
                Use the sidebar to navigate between pages
            </span>
        </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
