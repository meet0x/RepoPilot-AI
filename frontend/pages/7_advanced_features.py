"""
RepoPilot AI - Advanced Features Page
Premium UI for 6 advanced RAG capabilities.
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css, THEMES, get_theme_icon

st.set_page_config(
    page_title="Advanced Features | RepoPilot AI",
    page_icon="🚀",
    layout="wide",
)

# Initialize theme
if "app_theme" not in st.session_state:
    st.session_state.app_theme = "dark"

inject_custom_css(st.session_state.app_theme)


# Feature definitions with rich metadata
FEATURES = {
    "repo_qa": {
        "icon": "📚",
        "name": "Repository Q&A",
        "short": "Grounded Answers",
        "description": "Ask questions about your codebase with deep file grounding and citations",
        "color": "#6366f1",
        "gradient": "linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%)",
    },
    "query_decomposition": {
        "icon": "🔀", 
        "name": "Query Decomposition",
        "short": "Smart Splitting",
        "description": "Complex questions split into sub-queries, solved independently, then synthesized",
        "color": "#f59e0b",
        "gradient": "linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%)",
    },
    "code_generation": {
        "icon": "⚡",
        "name": "Code Generation",
        "short": "Pattern-Aligned",
        "description": "Generate code matching your repository's naming, layout, and style patterns",
        "color": "#10b981",
        "gradient": "linear-gradient(135deg, #10b981 0%, #34d399 100%)",
    },
    "pytest_generation": {
        "icon": "🧪",
        "name": "PyTest Generation",
        "short": "Test Creator",
        "description": "Generate tests matching existing test style with edge-case coverage",
        "color": "#ef4444",
        "gradient": "linear-gradient(135deg, #ef4444 0%, #f87171 100%)",
    },
    "pattern_consistency": {
        "icon": "🔍",
        "name": "Pattern Consistency",
        "short": "Style Analysis",
        "description": "Identify conflicting patterns, analyze conventions, get recommendations",
        "color": "#8b5cf6",
        "gradient": "linear-gradient(135deg, #8b5cf6 0%, #a855f7 100%)",
    },
    "safe_refusal": {
        "icon": "🛡️",
        "name": "Safe Refusal",
        "short": "Hallucination Control",
        "description": "Explicit missing evidence detection and safe refusal when uncertain",
        "color": "#06b6d4",
        "gradient": "linear-gradient(135deg, #06b6d4 0%, #22d3ee 100%)",
    },
}


def render_feature_card(key: str, feature: dict, is_selected: bool = False):
    """Render a premium feature card."""
    selected_class = "rainbow-border" if is_selected and st.session_state.app_theme == "roygbiv" else ""
    selected_style = f"border-color: {feature['color']}; box-shadow: 0 0 30px {feature['color']}40;" if is_selected else ""
    
    st.markdown(f"""
        <div class="feature-card {selected_class} animate-scale-in" 
             style="cursor: pointer; min-height: 180px; {selected_style}">
            <div class="feature-card-inner">
                <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
                    <div style="
                        width: 56px; height: 56px;
                        border-radius: 14px;
                        background: {feature['gradient']};
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 1.75rem;
                        box-shadow: 0 4px 15px {feature['color']}40;
                    ">
                        {feature['icon']}
                    </div>
                    <div>
                        <div style="font-size: 1.1rem; font-weight: 700; color: var(--text-primary);">
                            {feature['name']}
                        </div>
                        <div style="font-size: 0.8rem; color: {feature['color']}; font-weight: 600;">
                            {feature['short']}
                        </div>
                    </div>
                </div>
                <p style="font-size: 0.9rem; color: var(--text-secondary); margin: 0; line-height: 1.5;">
                    {feature['description']}
                </p>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    return st.button(
        f"Select {feature['name']}", 
        key=f"btn_{key}",
        use_container_width=True
    )


def render_confidence_badge(confidence):
    """Render confidence indicator with heavy styling."""
    from backend.rag_engine import Confidence
    
    badges = {
        Confidence.HIGH: ("🎯 HIGH", "#10b981", "rgba(16, 185, 129, 0.15)"),
        Confidence.MEDIUM: ("⚡ MEDIUM", "#f59e0b", "rgba(245, 158, 11, 0.15)"),
        Confidence.LOW: ("❓ LOW", "#ef4444", "rgba(239, 68, 68, 0.15)"),
        Confidence.NONE: ("🚫 NONE", "#6b7280", "rgba(107, 114, 128, 0.15)"),
    }
    
    if isinstance(confidence, str):
        try:
            confidence = Confidence(confidence)
        except:
            confidence = Confidence.LOW
    
    label, color, bg = badges.get(confidence, ("❓", "#6b7280", "rgba(107, 114, 128, 0.15)"))
    
    st.markdown(f"""
        <div style="
            display: inline-flex;
            align-items: center;
            padding: 0.5rem 1rem;
            border-radius: 50px;
            background: {bg};
            border: 2px solid {color};
            color: {color};
            font-weight: 700;
            font-size: 0.85rem;
            letter-spacing: 0.05em;
        ">
            {label} CONFIDENCE
        </div>
    """, unsafe_allow_html=True)


def render_sources_panel(sources):
    """Render sources with premium styling."""
    if not sources:
        return
    
    with st.expander(f"📎 **Sources** ({len(sources)} files)", expanded=True):
        for i, source in enumerate(sources[:7]):
            file_path = source.file_path if hasattr(source, 'file_path') else source.get('file_path', '')
            start = source.start_line if hasattr(source, 'start_line') else source.get('start_line', 0)
            end = source.end_line if hasattr(source, 'end_line') else source.get('end_line', 0)
            name = source.name if hasattr(source, 'name') else source.get('name', '')
            chunk_type = source.chunk_type if hasattr(source, 'chunk_type') else source.get('chunk_type', '')
            
            st.markdown(f"""
                <div class="glass-card" style="padding: 0.75rem 1rem; margin-bottom: 0.5rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <code style="font-size: 0.85rem;">{file_path}:L{start}-{end}</code>
                        <span class="badge badge-info">{chunk_type}</span>
                    </div>
                    <div style="color: var(--text-muted); font-size: 0.8rem; margin-top: 0.25rem;">
                        {name}
                    </div>
                </div>
            """, unsafe_allow_html=True)


def render_repo_qa_feature():
    """Render Repository Q&A feature interface."""
    st.markdown("## 📚 Repository-Aware Q&A")
    st.markdown("Ask questions with deep file grounding and explicit citations")
    
    query = st.text_area(
        "Your question:",
        placeholder="e.g., What functions exist in the backend? How does the indexer work?",
        height=100
    )
    
    deep_search = st.toggle("Deep search mode", value=True, help="Search more files for comprehensive answers")
    
    if st.button("🔍 Ask Question", type="primary", use_container_width=True):
        if query and st.session_state.get("active_repo"):
            with st.spinner("🔍 Searching repository..."):
                try:
                    from backend.advanced_features import get_advanced_features
                    features = get_advanced_features()
                    response = features.repository_qa(
                        st.session_state.active_repo,
                        query,
                        deep_search=deep_search
                    )
                    
                    st.markdown("---")
                    st.markdown("### Answer")
                    
                    if response.is_refusal:
                        st.error(response.answer)
                    else:
                        st.markdown(response.answer)
                    
                    render_confidence_badge(response.confidence)
                    render_sources_panel(response.sources)
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a question and select a repository")


def render_query_decomposition_feature():
    """Render Query Decomposition feature interface."""
    st.markdown("## 🔀 Automatic Query Decomposition")
    st.markdown("Complex queries split, solved independently, then synthesized")
    
    query = st.text_area(
        "Complex question:",
        placeholder="e.g., How does authentication work and what database does it connect to?",
        height=100
    )
    
    if st.button("🔀 Decompose & Answer", type="primary", use_container_width=True):
        if query and st.session_state.get("active_repo"):
            with st.spinner("🔀 Decomposing query..."):
                try:
                    from backend.advanced_features import get_advanced_features
                    features = get_advanced_features()
                    result = features.decompose_and_answer(
                        st.session_state.active_repo,
                        query
                    )
                    
                    st.markdown("---")
                    
                    # Show processing steps
                    with st.expander("📋 Processing Steps", expanded=False):
                        for step in result.processing_steps:
                            st.markdown(f"- {step}")
                    
                    # Show sub-queries
                    st.markdown("### Sub-Queries")
                    for sq in result.sub_queries:
                        status = "✅" if sq.get("answered") else "❌"
                        with st.expander(f"{status} {sq['query'][:60]}..."):
                            st.markdown(f"**Answer:** {sq['answer']}")
                            if sq.get('sources'):
                                st.markdown("**Sources:**")
                                for src in sq['sources']:
                                    st.code(src)
                    
                    # Synthesized answer
                    st.markdown("### 🎯 Synthesized Answer")
                    st.markdown(result.synthesis)
                    render_confidence_badge(result.confidence)
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a question and select a repository")


def render_code_generation_feature():
    """Render Code Generation feature interface."""
    st.markdown("## ⚡ Repository-Aligned Code Generation")
    st.markdown("Generate code that follows your repository's patterns and conventions")
    
    request = st.text_area(
        "What would you like to generate?",
        placeholder="e.g., Create a helper function to parse JSON config files",
        height=100
    )
    
    col1, col2 = st.columns(2)
    with col1:
        target_type = st.selectbox(
            "Target type:",
            ["function", "class", "module"]
        )
    
    if st.button("⚡ Generate Code", type="primary", use_container_width=True):
        if request and st.session_state.get("active_repo"):
            with st.spinner("⚡ Analyzing patterns and generating..."):
                try:
                    from backend.advanced_features import get_advanced_features
                    features = get_advanced_features()
                    result = features.generate_aligned_code(
                        st.session_state.active_repo,
                        request,
                        target_type
                    )
                    
                    st.markdown("---")
                    
                    if result.success:
                        st.success(f"✅ Code generated with {result.alignment_score:.0%} alignment score")
                        
                        st.markdown("### Patterns Followed")
                        for pattern in result.patterns_followed:
                            st.markdown(f"- {pattern}")
                        
                        st.markdown("### Generated Code")
                        st.code(result.generated_code, language="python")
                        
                        if result.warnings:
                            st.warning("⚠️ Warnings: " + ", ".join(result.warnings))
                    else:
                        st.error(f"🚫 Generation Refused: {result.refusal_reason}")
                        if result.warnings:
                            st.markdown("**Issues:**")
                            for w in result.warnings:
                                st.markdown(f"- {w}")
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please describe what to generate and select a repository")


def render_pytest_generation_feature():
    """Render PyTest Generation feature interface."""
    st.markdown("## 🧪 PyTest Generation")
    st.markdown("Generate tests matching your existing test style and conventions")
    
    target = st.text_input(
        "Function or file to test:",
        placeholder="e.g., search_chunks, backend/indexer.py"
    )
    
    coverage = st.selectbox(
        "Coverage type:",
        ["comprehensive", "basic", "edge_cases"],
        format_func=lambda x: {
            "comprehensive": "🎯 Comprehensive (all cases)",
            "basic": "📋 Basic (happy path)",
            "edge_cases": "⚡ Edge Cases (boundaries & errors)"
        }[x]
    )
    
    if st.button("🧪 Generate Tests", type="primary", use_container_width=True):
        if target and st.session_state.get("active_repo"):
            with st.spinner("🧪 Analyzing existing tests and generating..."):
                try:
                    from backend.advanced_features import get_advanced_features
                    features = get_advanced_features()
                    result = features.generate_pytest(
                        st.session_state.active_repo,
                        target,
                        coverage
                    )
                    
                    st.markdown("---")
                    
                    if result.success:
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Framework", result.framework_detected)
                        with col2:
                            st.metric("Fixtures", len(result.fixtures_used))
                        with col3:
                            st.metric("Edge Cases", len(result.edge_cases_covered))
                        
                        if result.edge_cases_covered:
                            st.markdown("**Edge Cases Covered:**")
                            st.markdown(", ".join(result.edge_cases_covered))
                        
                        st.markdown("### Generated Tests")
                        st.code(result.test_code, language="python")
                        
                        if result.warnings:
                            st.warning("⚠️ " + ", ".join(result.warnings))
                    else:
                        st.error("🚫 Could not generate tests")
                        for w in result.warnings:
                            st.markdown(f"- {w}")
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please specify a target and select a repository")


def render_pattern_consistency_feature():
    """Render Pattern Consistency feature interface."""
    st.markdown("## 🔍 Pattern Consistency Analysis")
    st.markdown("Analyze naming conventions, file structure, and identify conflicts")
    
    focus = st.selectbox(
        "Focus area:",
        [None, "naming", "structure", "imports"],
        format_func=lambda x: {
            None: "🎯 All patterns",
            "naming": "📝 Naming conventions",
            "structure": "📁 File structure",
            "imports": "📦 Import patterns"
        }.get(x, x)
    )
    
    if st.button("🔍 Analyze Patterns", type="primary", use_container_width=True):
        if st.session_state.get("active_repo"):
            with st.spinner("🔍 Analyzing repository patterns..."):
                try:
                    from backend.advanced_features import get_advanced_features
                    features = get_advanced_features()
                    analysis = features.analyze_pattern_consistency(
                        st.session_state.active_repo,
                        focus
                    )
                    
                    st.markdown("---")
                    
                    # Consistency score
                    score_color = "#10b981" if analysis.consistency_score > 0.7 else "#f59e0b" if analysis.consistency_score > 0.4 else "#ef4444"
                    st.markdown(f"""
                        <div class="glass-card" style="text-align: center; padding: 2rem;">
                            <div style="font-size: 3rem; font-weight: 800; color: {score_color};">
                                {analysis.consistency_score:.0%}
                            </div>
                            <div style="color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.1em;">
                                Consistency Score
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("### 📝 Naming Conventions")
                        for conv, count in analysis.naming_conventions.items():
                            st.markdown(f"- **{conv}**: {count} occurrences")
                        
                        if analysis.dominant_convention:
                            st.success(f"Dominant: {analysis.dominant_convention.value}")
                    
                    with col2:
                        st.markdown("### 📁 Structure Patterns")
                        for pattern in analysis.file_structure_patterns:
                            st.markdown(f"- {pattern}")
                        
                        st.markdown("### 📦 Import Patterns")
                        for pattern in analysis.import_patterns:
                            st.markdown(f"- {pattern}")
                    
                    # Conflicts
                    if analysis.conflicts:
                        st.markdown("### ⚠️ Conflicts Detected")
                        for conflict in analysis.conflicts:
                            severity_color = {"high": "#ef4444", "medium": "#f59e0b", "low": "#6b7280"}[conflict.severity]
                            st.markdown(f"""
                                <div class="glass-card" style="border-left: 4px solid {severity_color}; margin-bottom: 1rem;">
                                    <strong>{conflict.pattern_type}</strong>
                                    <p>{conflict.recommendation}</p>
                                    <small style="color: var(--text-muted);">
                                        Items: {', '.join(conflict.conflicting_items[:3])}
                                    </small>
                                </div>
                            """, unsafe_allow_html=True)
                    
                    # Recommendations
                    if analysis.recommendations:
                        st.markdown("### 💡 Recommendations")
                        for rec in analysis.recommendations:
                            st.info(rec)
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please select a repository")


def render_safe_refusal_feature():
    """Render Safe Refusal feature interface."""
    st.markdown("## 🛡️ Safe Refusal / Hallucination Control")
    st.markdown("Check if a query can be safely answered with explicit missing evidence")
    
    query = st.text_area(
        "Query to check:",
        placeholder="Enter any question to check if it can be safely answered",
        height=100
    )
    
    is_generation = st.toggle("Generation request", value=False, help="Is this asking for code generation?")
    
    if st.button("🛡️ Check Safety", type="primary", use_container_width=True):
        if query and st.session_state.get("active_repo"):
            with st.spinner("🛡️ Analyzing safety..."):
                try:
                    from backend.advanced_features import get_advanced_features
                    features = get_advanced_features()
                    check = features.check_safety(
                        st.session_state.active_repo,
                        query,
                        is_generation
                    )
                    
                    st.markdown("---")
                    
                    # Safety status
                    if check.is_safe:
                        st.success("✅ Query can be safely answered")
                    else:
                        st.error("🚫 Recommending refusal")
                        if check.refusal_message:
                            st.markdown(f"**Reason:** {check.refusal_message}")
                    
                    render_confidence_badge(check.confidence)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if check.missing_evidence:
                            st.markdown("### ❌ Missing Evidence")
                            for missing in check.missing_evidence:
                                st.markdown(f"- {missing}")
                    
                    with col2:
                        if check.grounding_issues:
                            st.markdown("### ⚠️ Grounding Issues")
                            for issue in check.grounding_issues:
                                st.markdown(f"- {issue}")
                    
                    if check.recommendations:
                        st.markdown("### 💡 Recommendations")
                        for rec in check.recommendations:
                            st.info(rec)
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a query and select a repository")


def render_repo_selector():
    """Render repository selection in sidebar."""
    repo_name = st.session_state.get("active_repo")
    
    if not repo_name:
        st.warning("⚠️ No repository selected")
        if st.button("🏠 Select Repository"):
            st.switch_page("pages/1_home.py")
        return False
    
    # Check if indexed
    from backend.indexer import get_indexer
    from backend.repo_manager import get_repo_manager
    
    indexer = get_indexer()
    manager = get_repo_manager()
    
    chunks = indexer.get_chunks(repo_name)
    repo = manager.get_repository(repo_name)
    
    if not chunks:
        st.warning("⚠️ Repository not indexed")
        if st.button("📚 Index Now"):
            with st.spinner("Indexing..."):
                stats = indexer.index_repository(repo_name, repo.local_path)
                st.success(f"Indexed {stats['chunks_created']} chunks!")
                st.rerun()
        return False
    
    st.success(f"✅ **{repo_name}**")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Chunks", len(chunks))
    with col2:
        funcs = sum(1 for c in chunks if c.chunk_type == 'function')
        st.metric("Functions", funcs)
    
    return True


def main():
    # Header with gradient
    st.markdown("""
        <div style="text-align: center; padding: 2rem 0;">
            <h1 style="font-size: 2.75rem; margin: 0;">🚀 Advanced Features</h1>
            <p style="color: var(--text-secondary); font-size: 1.1rem; margin-top: 0.5rem;">
                Next-level RAG capabilities for deep repository understanding
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 📊 Repository")
        is_ready = render_repo_selector()
        
        st.markdown("---")
        
        # Theme selector in sidebar
        st.markdown("### 🎨 Theme")
        theme_options = list(THEMES.keys())
        current_idx = theme_options.index(st.session_state.app_theme) if st.session_state.app_theme in theme_options else 0
        
        new_theme = st.selectbox(
            "Select theme",
            theme_options,
            index=current_idx,
            format_func=lambda x: f"{get_theme_icon(x)} {THEMES[x]['name']}"
        )
        
        if new_theme != st.session_state.app_theme:
            st.session_state.app_theme = new_theme
            st.rerun()
    
    if not is_ready:
        st.info("👆 Select and index a repository to use advanced features")
        return
    
    # Initialize selected feature
    if "selected_feature" not in st.session_state:
        st.session_state.selected_feature = None
    
    # Feature selection grid
    st.markdown("### Select a Feature")
    
    cols = st.columns(3)
    feature_keys = list(FEATURES.keys())
    
    for i, key in enumerate(feature_keys):
        with cols[i % 3]:
            if render_feature_card(
                key, 
                FEATURES[key], 
                is_selected=(st.session_state.selected_feature == key)
            ):
                st.session_state.selected_feature = key
                st.rerun()
    
    st.markdown("---")
    
    # Render selected feature
    if st.session_state.selected_feature:
        feature = FEATURES[st.session_state.selected_feature]
        
        # Feature header
        st.markdown(f"""
            <div class="glass-card animate-fade-in" style="margin-bottom: 2rem;">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <div style="
                        font-size: 2.5rem;
                        width: 72px; height: 72px;
                        border-radius: 18px;
                        background: {feature['gradient']};
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        box-shadow: 0 8px 24px {feature['color']}40;
                    ">
                        {feature['icon']}
                    </div>
                    <div>
                        <h2 style="margin: 0; color: var(--text-primary);">{feature['name']}</h2>
                        <p style="margin: 0; color: var(--text-secondary);">{feature['description']}</p>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Render feature interface
        if st.session_state.selected_feature == "repo_qa":
            render_repo_qa_feature()
        elif st.session_state.selected_feature == "query_decomposition":
            render_query_decomposition_feature()
        elif st.session_state.selected_feature == "code_generation":
            render_code_generation_feature()
        elif st.session_state.selected_feature == "pytest_generation":
            render_pytest_generation_feature()
        elif st.session_state.selected_feature == "pattern_consistency":
            render_pattern_consistency_feature()
        elif st.session_state.selected_feature == "safe_refusal":
            render_safe_refusal_feature()
    else:
        st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 3rem;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">👆</div>
                <h3 style="color: var(--text-primary);">Select a Feature Above</h3>
                <p style="color: var(--text-muted);">
                    Choose one of the 6 advanced capabilities to get started
                </p>
            </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
