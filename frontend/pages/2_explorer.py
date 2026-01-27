"""
RepoPilot AI - File Explorer Page
Browse and preview repository files.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css
from frontend.components.ui_components import get_file_icon

st.set_page_config(
    page_title="Explorer | RepoPilot AI",
    page_icon="📂",
    layout="wide",
)

inject_custom_css()


def get_language_for_extension(ext: str) -> str:
    """Get syntax highlighting language for file extension."""
    mapping = {
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.jsx': 'jsx',
        '.tsx': 'tsx',
        '.html': 'html',
        '.css': 'css',
        '.scss': 'scss',
        '.json': 'json',
        '.yml': 'yaml',
        '.yaml': 'yaml',
        '.md': 'markdown',
        '.sql': 'sql',
        '.go': 'go',
        '.rs': 'rust',
        '.java': 'java',
        '.cpp': 'cpp',
        '.c': 'c',
        '.h': 'c',
        '.sh': 'bash',
        '.rb': 'ruby',
        '.php': 'php',
        '.xml': 'xml',
    }
    return mapping.get(ext.lower(), 'text')


def build_file_tree(files: list) -> dict:
    """Build a nested tree structure from file paths."""
    tree = {}
    
    for file_path in sorted(files):
        parts = Path(file_path).parts
        current = tree
        
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                # File
                current[part] = None
            else:
                # Directory
                if part not in current:
                    current[part] = {}
                current = current[part]
    
    return tree


def render_tree_node(name: str, node, path: str = "", depth: int = 0):
    """Render a file tree node recursively."""
    full_path = f"{path}/{name}" if path else name
    indent = "─" * depth
    prefix = "├" if depth > 0 else ""
    
    if node is None:
        # File
        icon = get_file_icon(name)
        is_selected = st.session_state.get("selected_file") == full_path
        
        if st.button(
            f"{prefix}{indent} {icon} {name}",
            key=f"file_{full_path}",
            use_container_width=True,
            type="primary" if is_selected else "secondary"
        ):
            st.session_state.selected_file = full_path
            st.rerun()
    else:
        # Directory
        with st.expander(f"{prefix}{indent} 📁 {name}", expanded=depth < 1):
            for child_name in sorted(node.keys(), key=lambda x: (node[x] is None, x)):
                render_tree_node(child_name, node[child_name], full_path, depth + 1)


def render_file_preview(repo_name: str, file_path: str):
    """Render file content with syntax highlighting."""
    from backend.repo_manager import get_repo_manager
    
    manager = get_repo_manager()
    content, _ = manager.read_file(repo_name, file_path)
    
    ext = Path(file_path).suffix
    language = get_language_for_extension(ext)
    
    # File info header
    lines = content.count('\n') + 1
    size = len(content.encode('utf-8'))
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown(f"### {get_file_icon(file_path)} {Path(file_path).name}")
    with col2:
        st.markdown(f"**{lines}** lines")
    with col3:
        if size < 1024:
            size_str = f"{size} B"
        else:
            size_str = f"{size/1024:.1f} KB"
        st.markdown(f"**{size_str}**")
    
    st.markdown("---")
    
    # Action buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📋 Copy to Chat", use_container_width=True):
            st.session_state.chat_context = {
                'file': file_path,
                'content': content[:2000]  # Limit for context
            }
            st.success("Added to chat context!")
    with col2:
        if st.button("💾 Download", use_container_width=True):
            st.download_button(
                label="Download File",
                data=content,
                file_name=Path(file_path).name,
                mime="text/plain",
                key="download_file"
            )
    with col3:
        if st.button("🔍 Search in File", use_container_width=True):
            st.session_state.search_in_file = file_path
    
    # Search in file
    if st.session_state.get("search_in_file") == file_path:
        search_term = st.text_input("Search term:", key="file_search")
        if search_term:
            lines_list = content.split('\n')
            matches = []
            for i, line in enumerate(lines_list, 1):
                if search_term.lower() in line.lower():
                    matches.append((i, line.strip()))
            
            if matches:
                st.success(f"Found {len(matches)} matches")
                for line_num, line_content in matches[:10]:
                    st.code(f"L{line_num}: {line_content[:100]}", language=None)
            else:
                st.info("No matches found")
    
    # Code display
    st.code(content, language=language, line_numbers=True)


def render_no_repo_selected():
    """Render message when no repository is selected."""
    st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 3rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">📂</div>
            <h2>No Repository Selected</h2>
            <p style="color: var(--text-muted);">
                Go to the Home page and clone a repository, or select one from your existing repositories.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    if st.button("🏠 Go to Home", use_container_width=True):
        st.switch_page("pages/1_home.py")


def main():
    st.markdown("# 📂 File Explorer")
    
    repo_name = st.session_state.get("active_repo")
    
    if not repo_name:
        render_no_repo_selected()
        return
    
    st.markdown(f"Browsing: **{repo_name}**")
    st.markdown("---")
    
    from backend.repo_manager import get_repo_manager
    
    manager = get_repo_manager()
    
    # Check if repo exists
    repo = manager.get_repository(repo_name)
    if not repo:
        st.error(f"Repository '{repo_name}' not found")
        st.session_state.active_repo = None
        return
    
    # Filter options
    with st.expander("🔧 Filter Options", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            file_types = st.multiselect(
                "File Types",
                options=['.py', '.js', '.ts', '.jsx', '.tsx', '.html', '.css', '.json', '.md', '.yml'],
                default=[]
            )
        with col2:
            search_filter = st.text_input("Search files:", placeholder="Filter by name...")
    
    # Get files
    extensions = file_types if file_types else None
    files = manager.get_files(repo_name, extensions)
    
    # Apply name filter
    if search_filter:
        files = [f for f in files if search_filter.lower() in f.lower()]
    
    # Layout: Tree on left, preview on right
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### 📁 File Tree")
        st.caption(f"{len(files)} files")
        
        if not files:
            st.info("No files match your filters")
        else:
            tree = build_file_tree(files)
            
            with st.container():
                st.markdown("""
                    <style>
                    .file-tree-container {
                        max-height: 600px;
                        overflow-y: auto;
                    }
                    </style>
                """, unsafe_allow_html=True)
                
                for name in sorted(tree.keys(), key=lambda x: (tree[x] is None, x)):
                    render_tree_node(name, tree[name])
    
    with col2:
        st.markdown("### 📄 File Preview")
        
        selected_file = st.session_state.get("selected_file")
        
        if selected_file:
            render_file_preview(repo_name, selected_file)
        else:
            st.info("👈 Select a file from the tree to preview")


if __name__ == "__main__":
    main()
