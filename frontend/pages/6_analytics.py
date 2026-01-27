"""
RepoPilot AI - Analytics Page
Repository analysis and code metrics.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css

st.set_page_config(
    page_title="Analytics | RepoPilot AI",
    page_icon="📊",
    layout="wide",
)

inject_custom_css()


def render_language_chart(languages: dict):
    """Render language distribution chart."""
    if not languages:
        st.info("No language data available")
        return
    
    import json
    
    # Sort by count
    sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)
    
    # Create horizontal bar chart data
    labels = [lang for lang, _ in sorted_langs[:10]]
    values = [count for _, count in sorted_langs[:10]]
    total = sum(values)
    
    for lang, count in sorted_langs[:10]:
        percentage = (count / total) * 100
        
        st.markdown(f"""
            <div style="margin-bottom: 0.5rem;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
                    <span>{lang}</span>
                    <span style="color: var(--text-muted);">{count} files ({percentage:.1f}%)</span>
                </div>
                <div style="background: var(--bg-secondary); border-radius: 4px; height: 8px;">
                    <div style="background: var(--gradient-primary); width: {percentage}%; 
                                height: 100%; border-radius: 4px;"></div>
                </div>
            </div>
        """, unsafe_allow_html=True)


def render_file_size_distribution(repo_name: str):
    """Render file size distribution."""
    from backend.repo_manager import get_repo_manager
    
    manager = get_repo_manager()
    files = manager.get_files(repo_name)
    
    size_buckets = {
        "< 1 KB": 0,
        "1-10 KB": 0,
        "10-50 KB": 0,
        "50-100 KB": 0,
        "> 100 KB": 0,
    }
    
    repo = manager.get_repository(repo_name)
    local_path = Path(repo.local_path)
    
    for file_path in files:
        try:
            full_path = local_path / file_path
            size = full_path.stat().st_size
            
            if size < 1024:
                size_buckets["< 1 KB"] += 1
            elif size < 10 * 1024:
                size_buckets["1-10 KB"] += 1
            elif size < 50 * 1024:
                size_buckets["10-50 KB"] += 1
            elif size < 100 * 1024:
                size_buckets["50-100 KB"] += 1
            else:
                size_buckets["> 100 KB"] += 1
        except:
            pass
    
    total = sum(size_buckets.values())
    if total == 0:
        st.info("No file data available")
        return
    
    for bucket, count in size_buckets.items():
        percentage = (count / total) * 100
        
        st.markdown(f"""
            <div style="margin-bottom: 0.5rem;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
                    <span>{bucket}</span>
                    <span style="color: var(--text-muted);">{count} files</span>
                </div>
                <div style="background: var(--bg-secondary); border-radius: 4px; height: 8px;">
                    <div style="background: linear-gradient(135deg, #10b981, #059669); 
                                width: {percentage}%; height: 100%; border-radius: 4px;"></div>
                </div>
            </div>
        """, unsafe_allow_html=True)


def render_dependency_analysis(repo_name: str):
    """Render dependency analysis."""
    from backend.repo_manager import get_repo_manager
    
    manager = get_repo_manager()
    deps = manager.get_dependencies(repo_name)
    
    if not deps:
        st.info("No dependency files found")
        return
    
    for file_name, packages in deps.items():
        with st.expander(f"📦 {file_name} ({len(packages)} packages)", expanded=True):
            if packages:
                cols = st.columns(3)
                for i, pkg in enumerate(packages[:15]):
                    with cols[i % 3]:
                        st.markdown(f"`{pkg}`")
                
                if len(packages) > 15:
                    st.caption(f"...and {len(packages) - 15} more")
            else:
                st.caption("No packages parsed")


def render_code_complexity(repo_name: str):
    """Render code complexity metrics."""
    from backend.indexer import get_indexer
    
    indexer = get_indexer()
    chunks = indexer.get_chunks(repo_name)
    
    if not chunks:
        st.info("Repository not indexed yet")
        return
    
    # Count by type
    type_counts = {}
    for chunk in chunks:
        type_counts[chunk.chunk_type] = type_counts.get(chunk.chunk_type, 0) + 1
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{type_counts.get('function', 0)}</div>
                <div class="stat-label">Functions</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{type_counts.get('class', 0)}</div>
                <div class="stat-label">Classes</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{type_counts.get('module', 0)}</div>
                <div class="stat-label">Modules</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{len(chunks)}</div>
                <div class="stat-label">Total Chunks</div>
            </div>
        """, unsafe_allow_html=True)
    
    # Largest files/functions
    st.markdown("### 📈 Largest Code Elements")
    
    sorted_chunks = sorted(chunks, key=lambda x: len(x.content), reverse=True)[:10]
    
    for chunk in sorted_chunks:
        lines = chunk.end_line - chunk.start_line + 1
        st.markdown(f"""
            <div class="glass-card" style="padding: 0.75rem; margin-bottom: 0.5rem;">
                <div style="display: flex; justify-content: space-between;">
                    <span><code>{chunk.name}</code> in {chunk.file_path}</span>
                    <span style="color: var(--text-muted);">{lines} lines</span>
                </div>
            </div>
        """, unsafe_allow_html=True)


def render_no_repo_message():
    """Show message when no repository is selected."""
    st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 3rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">📊</div>
            <h2>No Repository Selected</h2>
            <p style="color: var(--text-muted);">
                Select a repository to view analytics and metrics.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    if st.button("🏠 Go to Home", use_container_width=True):
        st.switch_page("pages/1_home.py")


def main():
    st.markdown("# 📊 Analytics")
    
    repo_name = st.session_state.get("active_repo")
    
    if not repo_name:
        render_no_repo_message()
        return
    
    from backend.repo_manager import get_repo_manager
    
    manager = get_repo_manager()
    repo = manager.get_repository(repo_name)
    
    if not repo:
        st.error(f"Repository '{repo_name}' not found")
        return
    
    st.markdown(f"Analyzing: **{repo_name}**")
    st.markdown("---")
    
    # Overview stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{repo.file_count}</div>
                <div class="stat-label">Files</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{len(repo.languages)}</div>
                <div class="stat-label">Languages</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        size_mb = repo.total_size / (1024 * 1024)
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{size_mb:.2f} MB</div>
                <div class="stat-label">Total Size</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{repo.branch}</div>
                <div class="stat-label">Branch</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Tabs for different analyses
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Languages", "📦 Dependencies", "📐 Complexity", "📁 Files"])
    
    with tab1:
        st.markdown("### Language Distribution")
        render_language_chart(repo.languages)
    
    with tab2:
        st.markdown("### Dependency Analysis")
        render_dependency_analysis(repo_name)
    
    with tab3:
        st.markdown("### Code Complexity")
        render_code_complexity(repo_name)
    
    with tab4:
        st.markdown("### File Size Distribution")
        render_file_size_distribution(repo_name)


if __name__ == "__main__":
    main()
