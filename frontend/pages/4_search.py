"""
RepoPilot AI - Code Search Page
Full-text search across repository.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css
from frontend.components.ui_components import get_file_icon

st.set_page_config(
    page_title="Search | RepoPilot AI",
    page_icon="🔍",
    layout="wide",
)

inject_custom_css()


def highlight_match(text: str, query: str) -> str:
    """Highlight matching text in search results."""
    if not query:
        return text
    
    import re
    pattern = re.compile(f"({re.escape(query)})", re.IGNORECASE)
    return pattern.sub(r"**\1**", text)


def render_search_result(result: dict, query: str, repo_name: str):
    """Render a single search result."""
    file_path = result['file']
    line_num = result['line']
    content = result['content']
    context = result.get('context', [])
    
    icon = get_file_icon(file_path)
    highlighted = highlight_match(content[:150], query)
    
    with st.container():
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.markdown(f"""
                <div class="glass-card" style="padding: 1rem;">
                    <div style="display: flex; align-items: center; gap: 0.5rem;">
                        <span>{icon}</span>
                        <span style="font-weight: 600;">{file_path}</span>
                        <span style="color: var(--accent-primary);">: {line_num}</span>
                    </div>
                    <div style="margin-top: 0.5rem; font-family: monospace; font-size: 0.85rem;">
                        {highlighted}
                    </div>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            if st.button("📂 Open", key=f"open_{file_path}_{line_num}", use_container_width=True):
                st.session_state.selected_file = file_path
                st.session_state.active_repo = repo_name
                st.switch_page("pages/2_explorer.py")
            
            if st.button("💬 Ask AI", key=f"ask_{file_path}_{line_num}", use_container_width=True):
                st.session_state.chat_context = {
                    'file': file_path,
                    'content': '\n'.join(context) if context else content
                }
                st.switch_page("pages/3_chat.py")


def render_no_repo_message():
    """Show message when no repository is selected."""
    st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 3rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">🔍</div>
            <h2>No Repository Selected</h2>
            <p style="color: var(--text-muted);">
                Select a repository first to search through its code.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    if st.button("🏠 Go to Home", use_container_width=True):
        st.switch_page("pages/1_home.py")


def main():
    st.markdown("# 🔍 Code Search")
    
    repo_name = st.session_state.get("active_repo")
    
    if not repo_name:
        render_no_repo_message()
        return
    
    st.markdown(f"Searching in: **{repo_name}**")
    st.markdown("---")
    
    from backend.repo_manager import get_repo_manager
    manager = get_repo_manager()
    
    # Search form
    col1, col2 = st.columns([4, 1])
    
    with col1:
        query = st.text_input(
            "Search query",
            placeholder="Enter search term...",
            label_visibility="collapsed",
            key="search_query"
        )
    
    with col2:
        search_clicked = st.button("Search", type="primary", use_container_width=True)
    
    # Search options
    with st.expander("🔧 Search Options", expanded=False):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            case_sensitive = st.checkbox("Case Sensitive", value=False)
        
        with col2:
            file_types = st.multiselect(
                "File Types",
                options=['.py', '.js', '.ts', '.jsx', '.tsx', '.html', '.css', '.json', '.md'],
                default=[]
            )
        
        with col3:
            max_results = st.slider("Max Results", min_value=10, max_value=100, value=50)
    
    # Perform search
    if (search_clicked or query) and query.strip():
        with st.spinner("Searching..."):
            results = manager.search_files(
                repo_name,
                query.strip(),
                file_types=file_types if file_types else None,
                case_sensitive=case_sensitive,
                max_results=max_results
            )
        
        st.markdown("---")
        
        if results:
            st.success(f"Found **{len(results)}** matches")
            
            # Group results by file
            by_file = {}
            for result in results:
                file_path = result['file']
                if file_path not in by_file:
                    by_file[file_path] = []
                by_file[file_path].append(result)
            
            # Render grouped results
            for file_path, file_results in by_file.items():
                icon = get_file_icon(file_path)
                
                with st.expander(f"{icon} {file_path} ({len(file_results)} matches)", expanded=True):
                    for result in file_results:
                        render_search_result(result, query, repo_name)
        else:
            st.info(f"No matches found for '{query}'")
            
            # Suggestions
            st.markdown("### 💡 Suggestions")
            st.markdown("""
                - Try different keywords
                - Check spelling
                - Use broader search terms
                - Try searching without file type filters
            """)
    
    # Recent searches
    if "recent_searches" not in st.session_state:
        st.session_state.recent_searches = []
    
    if query and query.strip() and search_clicked:
        if query not in st.session_state.recent_searches:
            st.session_state.recent_searches.insert(0, query)
            st.session_state.recent_searches = st.session_state.recent_searches[:5]
    
    if st.session_state.recent_searches and not query:
        st.markdown("### 🕐 Recent Searches")
        
        for recent in st.session_state.recent_searches:
            if st.button(f"🔍 {recent}", key=f"recent_{recent}"):
                st.session_state.search_query = recent
                st.rerun()


if __name__ == "__main__":
    main()
