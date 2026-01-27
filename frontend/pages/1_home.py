"""
RepoPilot AI - Home Page
Repository cloning and dashboard.
"""

import streamlit as st
import sys
from pathlib import Path
import time

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css

st.set_page_config(
    page_title="Home | RepoPilot AI",
    page_icon="🏠",
    layout="wide",
)

inject_custom_css()


def render_clone_section():
    """Render the repository clone section."""
    st.markdown("## 📥 Clone a Repository")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        repo_url = st.text_input(
            "Repository URL",
            placeholder="https://github.com/username/repository",
            label_visibility="collapsed",
        )
    
    with col2:
        clone_clicked = st.button("Clone", type="primary", use_container_width=True)
    
    # Example URLs
    with st.expander("📌 Example Repositories", expanded=False):
        examples = [
            ("Streamlit", "https://github.com/streamlit/streamlit"),
            ("FastAPI", "https://github.com/tiangolo/fastapi"),
            ("Flask", "https://github.com/pallets/flask"),
            ("React", "https://github.com/facebook/react"),
        ]
        
        for name, url in examples:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.code(url, language=None)
            with col2:
                if st.button(f"Use", key=f"example_{name}"):
                    st.session_state.example_url = url
                    st.rerun()
    
    # Handle example URL
    if "example_url" in st.session_state and st.session_state.example_url:
        repo_url = st.session_state.example_url
        st.session_state.example_url = None
    
    # Clone logic
    if clone_clicked and repo_url:
        from backend.repo_manager import get_repo_manager
        from backend.indexer import get_indexer
        
        manager = get_repo_manager()
        indexer = get_indexer()
        
        # Progress container
        progress_container = st.empty()
        status_container = st.empty()
        
        with progress_container:
            progress_bar = st.progress(0, "Initializing...")
        
        def update_progress(message: str):
            status_container.markdown(f"⏳ {message}")
        
        # Clone
        progress_bar.progress(20, "Cloning repository...")
        success, message, metadata = manager.clone_repository(
            repo_url, 
            progress_callback=update_progress
        )
        
        if success and metadata:
            progress_bar.progress(60, "Indexing code...")
            
            # Index the repository
            try:
                stats = indexer.index_repository(
                    metadata.name,
                    metadata.local_path,
                    progress_callback=update_progress
                )
                progress_bar.progress(100, "Complete!")
                
                time.sleep(0.5)
                progress_container.empty()
                status_container.empty()
                
                st.success(f"✅ Successfully cloned and indexed '{metadata.name}'")
                st.session_state.active_repo = metadata.name
                
                # Show stats
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Files", metadata.file_count)
                with col2:
                    st.metric("Languages", len(metadata.languages))
                with col3:
                    size_kb = metadata.total_size / 1024
                    st.metric("Size", f"{size_kb:.1f} KB")
                with col4:
                    st.metric("Chunks", stats.get('chunks_created', 0))
                
            except Exception as e:
                progress_container.empty()
                st.warning(f"Repository cloned but indexing failed: {str(e)}")
        else:
            progress_container.empty()
            status_container.empty()
            st.error(f"❌ {message}")


def render_repositories_section():
    """Render the repositories dashboard section."""
    from backend.repo_manager import get_repo_manager
    
    st.markdown("## 📚 Your Repositories")
    
    manager = get_repo_manager()
    repos = manager.list_repositories()
    
    if not repos:
        st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 2rem;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">📂</div>
                <h3>No repositories yet</h3>
                <p style="color: var(--text-muted);">Clone a repository above to get started</p>
            </div>
        """, unsafe_allow_html=True)
        return
    
    # Handle delete confirmation
    if "delete_confirm" in st.session_state and st.session_state.delete_confirm:
        repo_name = st.session_state.delete_confirm
        
        st.warning(f"⚠️ Are you sure you want to delete '{repo_name}'?")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Yes, Delete", type="primary", use_container_width=True):
                success, msg = manager.delete_repository(repo_name)
                if success:
                    st.success(f"✅ {msg}")
                    if st.session_state.active_repo == repo_name:
                        st.session_state.active_repo = None
                else:
                    st.error(f"❌ {msg}")
                st.session_state.delete_confirm = None
                st.rerun()
        with col2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.delete_confirm = None
                st.rerun()
        return
    
    # Repository cards
    for repo in repos:
        with st.container():
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                # Language badges
                langs = list(repo.languages.keys())[:3]
                lang_badges = " ".join([f"`{lang}`" for lang in langs])
                
                is_active = repo.name == st.session_state.active_repo
                active_badge = " 🟢" if is_active else ""
                
                st.markdown(f"""
                    <div class="glass-card" style="padding: 1rem;">
                        <h4 style="margin: 0;">📁 {repo.name}{active_badge}</h4>
                        <p style="font-size: 0.8rem; color: var(--text-muted); margin: 0.25rem 0;">
                            {repo.file_count} files • {len(repo.languages)} languages
                        </p>
                        <div style="margin-top: 0.5rem;">{lang_badges}</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                if st.button("📂 Explore", key=f"explore_{repo.name}", use_container_width=True):
                    st.session_state.active_repo = repo.name
                    st.switch_page("pages/2_explorer.py")
            
            with col3:
                if st.button("💬 Chat", key=f"chat_{repo.name}", use_container_width=True):
                    st.session_state.active_repo = repo.name
                    st.switch_page("pages/3_chat.py")
            
            with col4:
                if st.button("🗑️", key=f"delete_{repo.name}", use_container_width=True):
                    st.session_state.delete_confirm = repo.name
                    st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)


def render_stats_section():
    """Render overall statistics."""
    from backend.repo_manager import get_repo_manager
    
    manager = get_repo_manager()
    repos = manager.list_repositories()
    
    if not repos:
        return
    
    st.markdown("## 📊 Statistics")
    
    total_files = sum(r.file_count for r in repos)
    total_size = sum(r.total_size for r in repos)
    all_languages = set()
    for r in repos:
        all_languages.update(r.languages.keys())
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{len(repos)}</div>
                <div class="stat-label">Repositories</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{total_files:,}</div>
                <div class="stat-label">Total Files</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        size_mb = total_size / (1024 * 1024)
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{size_mb:.1f} MB</div>
                <div class="stat-label">Total Size</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{len(all_languages)}</div>
                <div class="stat-label">Languages</div>
            </div>
        """, unsafe_allow_html=True)


def main():
    st.markdown("# 🏠 Home")
    st.markdown("Clone repositories and manage your codebase")
    st.markdown("---")
    
    render_clone_section()
    st.markdown("<br>", unsafe_allow_html=True)
    render_repositories_section()
    st.markdown("<br>", unsafe_allow_html=True)
    render_stats_section()


if __name__ == "__main__":
    main()
