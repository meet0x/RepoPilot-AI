"""
RepoPilot AI - UI Components
Reusable UI components for the application
"""

import streamlit as st
from typing import List, Dict, Optional, Callable
from pathlib import Path


def render_header(title: str, subtitle: str = ""):
    """Render a styled page header."""
    st.markdown(f"# {title}")
    if subtitle:
        st.markdown(f"*{subtitle}*")
    st.markdown("---")


def render_stat_cards(stats: List[Dict[str, any]]):
    """
    Render a row of statistic cards.
    
    Args:
        stats: List of dicts with 'label', 'value', and optional 'icon'
    """
    cols = st.columns(len(stats))
    for col, stat in zip(cols, stats):
        with col:
            icon = stat.get('icon', '📊')
            st.markdown(f"""
                <div class="stat-card">
                    <div style="font-size: 1.5rem; margin-bottom: 0.5rem;">{icon}</div>
                    <div class="stat-number">{stat['value']}</div>
                    <div class="stat-label">{stat['label']}</div>
                </div>
            """, unsafe_allow_html=True)


def render_glass_card(title: str, content: str, icon: str = ""):
    """Render a glass-morphism style card."""
    st.markdown(f"""
        <div class="glass-card animate-slide-up">
            <h3>{icon} {title}</h3>
            <p>{content}</p>
        </div>
    """, unsafe_allow_html=True)


def render_repo_card(repo_name: str, repo_url: str, file_count: int, 
                     languages: List[str], on_select: Optional[Callable] = None):
    """Render a repository card with metadata."""
    lang_badges = " ".join([f"`{lang}`" for lang in languages[:3]])
    
    with st.container():
        st.markdown(f"""
            <div class="glass-card">
                <h4 style="margin-bottom: 0.5rem;">📁 {repo_name}</h4>
                <p style="font-size: 0.875rem; color: var(--text-muted);">{repo_url}</p>
                <div style="display: flex; gap: 1rem; margin-top: 0.75rem;">
                    <span>📄 {file_count} files</span>
                    <span>{lang_badges}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("Open", key=f"open_{repo_name}", use_container_width=True):
                if on_select:
                    on_select(repo_name)
        with col2:
            if st.button("Chat", key=f"chat_{repo_name}", use_container_width=True):
                st.session_state.active_repo = repo_name
                st.switch_page("pages/3_chat.py")
        with col3:
            if st.button("Delete", key=f"del_{repo_name}", use_container_width=True):
                st.session_state.delete_repo = repo_name


def render_file_tree(files: List[str], selected_file: Optional[str] = None) -> Optional[str]:
    """
    Render an interactive file tree.
    
    Args:
        files: List of file paths
        selected_file: Currently selected file
        
    Returns:
        Selected file path or None
    """
    # Group files by directory
    tree = {}
    for file_path in sorted(files):
        parts = Path(file_path).parts
        current = tree
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        current[parts[-1]] = None  # File marker
    
    selected = None
    
    def render_node(name: str, node: any, path: str = "", depth: int = 0):
        nonlocal selected
        indent = "&nbsp;" * (depth * 4)
        full_path = f"{path}/{name}" if path else name
        
        if node is None:  # File
            icon = get_file_icon(name)
            is_selected = full_path == selected_file
            class_name = "file-tree-item file-tree-file" + (" active" if is_selected else "")
            
            if st.button(f"{indent}{icon} {name}", key=f"file_{full_path}", 
                        use_container_width=True, type="secondary"):
                selected = full_path
        else:  # Directory
            with st.expander(f"{indent}📁 {name}", expanded=depth < 2):
                for child_name, child_node in sorted(node.items()):
                    render_node(child_name, child_node, full_path, depth + 1)
    
    for name, node in sorted(tree.items()):
        render_node(name, node)
    
    return selected


def get_file_icon(filename: str) -> str:
    """Get icon for file type."""
    ext = Path(filename).suffix.lower()
    icons = {
        '.py': '🐍',
        '.js': '📜',
        '.ts': '📘',
        '.jsx': '⚛️',
        '.tsx': '⚛️',
        '.html': '🌐',
        '.css': '🎨',
        '.json': '📋',
        '.md': '📝',
        '.yml': '⚙️',
        '.yaml': '⚙️',
        '.txt': '📄',
        '.sql': '🗃️',
        '.go': '🔷',
        '.rs': '🦀',
        '.java': '☕',
        '.cpp': '⚡',
        '.c': '⚡',
        '.h': '📎',
        '.sh': '💻',
        '.dockerfile': '🐳',
        '.gitignore': '🔒',
    }
    return icons.get(ext, '📄')


def render_code_preview(code: str, language: str, filename: str):
    """Render code with syntax highlighting and metadata."""
    lines = code.count('\n') + 1
    size = len(code.encode('utf-8'))
    
    st.markdown(f"""
        <div style="display: flex; justify-content: space-between; 
                    margin-bottom: 0.5rem; color: var(--text-muted);">
            <span>{get_file_icon(filename)} {filename}</span>
            <span>{lines} lines • {size:,} bytes</span>
        </div>
    """, unsafe_allow_html=True)
    
    st.code(code, language=language, line_numbers=True)


def render_chat_message(role: str, content: str, reasoning: Optional[str] = None,
                        citations: Optional[List[str]] = None):
    """Render a chat message with optional reasoning and citations."""
    with st.chat_message(role):
        st.markdown(content)
        
        if reasoning:
            with st.expander("💭 Reasoning Process", expanded=False):
                st.markdown(reasoning)
        
        if citations:
            with st.expander(f"📚 Citations ({len(citations)})", expanded=False):
                for cite in citations:
                    st.markdown(f"- `{cite}`")


def render_loading_animation(message: str = "Loading..."):
    """Render a styled loading animation."""
    st.markdown(f"""
        <div class="glass-card animate-pulse" style="text-align: center; padding: 2rem;">
            <div style="font-size: 2rem; margin-bottom: 1rem;">⏳</div>
            <p>{message}</p>
        </div>
    """, unsafe_allow_html=True)


def render_error_message(title: str, message: str, suggestion: Optional[str] = None):
    """Render a styled error message."""
    st.markdown(f"""
        <div class="glass-card" style="border-color: var(--accent-error);">
            <h4 style="color: var(--accent-error);">❌ {title}</h4>
            <p>{message}</p>
            {f'<p style="color: var(--accent-primary);">💡 {suggestion}</p>' if suggestion else ''}
        </div>
    """, unsafe_allow_html=True)


def render_success_message(title: str, message: str):
    """Render a styled success message."""
    st.markdown(f"""
        <div class="glass-card" style="border-color: var(--accent-success);">
            <h4 style="color: var(--accent-success);">✅ {title}</h4>
            <p>{message}</p>
        </div>
    """, unsafe_allow_html=True)


def render_search_bar(placeholder: str = "Search...", key: str = "search") -> str:
    """Render a styled search bar."""
    return st.text_input("", placeholder=placeholder, key=key, label_visibility="collapsed")


def render_command_palette():
    """Render a quick actions command palette."""
    with st.expander("⚡ Quick Actions", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
            if st.button("🗑️ Clear Chat", use_container_width=True):
                st.session_state.ai_chat_history = []
                st.rerun()
            if st.button("📊 Show Stats", use_container_width=True):
                st.session_state.show_stats = True
        
        with col2:
            if st.button("🔍 Search All", use_container_width=True):
                st.switch_page("pages/4_search.py")
            if st.button("⚙️ Settings", use_container_width=True):
                st.switch_page("pages/5_settings.py")
            if st.button("📤 Export Chat", use_container_width=True):
                st.session_state.export_chat = True
