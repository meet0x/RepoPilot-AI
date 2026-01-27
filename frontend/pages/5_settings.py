"""
RepoPilot AI - Settings Page
Application configuration and preferences.
"""

import streamlit as st
import sys
from pathlib import Path
import os

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.static.styles import inject_custom_css

st.set_page_config(
    page_title="Settings | RepoPilot AI",
    page_icon="⚙️",
    layout="wide",
)

# Initialize theme
if "app_theme" not in st.session_state:
    st.session_state.app_theme = "dark"

inject_custom_css(st.session_state.app_theme)


def render_api_settings():
    """Render API configuration section."""
    st.markdown("## 🔑 API Configuration")
    
    # Check current API key status
    from config.settings import OpenRouterConfig
    
    has_key = bool(OpenRouterConfig.API_KEY)
    key_preview = f"{OpenRouterConfig.API_KEY[:8]}...{OpenRouterConfig.API_KEY[-4:]}" if has_key else "Not set"
    
    st.markdown(f"""
        <div class="glass-card">
            <h4>OpenRouter API Key</h4>
            <p>Status: {'✅ Configured' if has_key else '❌ Not configured'}</p>
            <p style="font-family: monospace; color: var(--text-muted);">{key_preview}</p>
        </div>
    """, unsafe_allow_html=True)
    
    with st.expander("📝 Update API Key", expanded=not has_key):
        st.markdown("""
            To use RepoPilot AI, you need an OpenRouter API key.
            
            1. Go to [OpenRouter](https://openrouter.ai/)
            2. Create an account and get your API key
            3. Add it to your `.env` file
        """)
        
        new_key = st.text_input(
            "Enter new API key:",
            type="password",
            placeholder="sk-or-v1-..."
        )
        
        if st.button("Save to .env", type="primary"):
            if new_key.startswith("sk-"):
                env_path = Path(__file__).parent.parent.parent / ".env"
                
                # Read existing content
                content = ""
                if env_path.exists():
                    with open(env_path, 'r') as f:
                        content = f.read()
                
                # Update or add key
                if "OPENROUTER_API_KEY=" in content:
                    import re
                    content = re.sub(
                        r'OPENROUTER_API_KEY=.*',
                        f'OPENROUTER_API_KEY={new_key}',
                        content
                    )
                else:
                    content += f"\nOPENROUTER_API_KEY={new_key}"
                
                with open(env_path, 'w') as f:
                    f.write(content)
                
                st.success("API key saved! Please restart the app.")
            else:
                st.error("Invalid API key format")
    
    # Model selection
    st.markdown("### 🤖 Model Selection")
    
    models = {
        "nvidia/nemotron-3-nano-30b-a3b:free": "NVIDIA Nemotron-3 (Free)",
        "google/gemini-pro": "Google Gemini Pro",
        "anthropic/claude-3-haiku": "Claude 3 Haiku",
        "meta-llama/llama-3-70b-instruct": "Llama 3 70B",
        "openai/gpt-4o-mini": "GPT-4o Mini",
    }
    
    current_model = OpenRouterConfig.MODEL
    selected = st.selectbox(
        "Select AI Model",
        options=list(models.keys()),
        format_func=lambda x: models[x],
        index=list(models.keys()).index(current_model) if current_model in models else 0
    )
    
    if selected != current_model:
        st.info(f"To change models, update LLM_MODEL in .env to: {selected}")


def render_appearance_settings():
    """Render appearance settings."""
    st.markdown("## 🎨 Appearance")
    
    # Import theme definitions
    from frontend.static.styles import THEMES, get_theme_icon
    
    # Initialize theme in session state
    if "app_theme" not in st.session_state:
        st.session_state.app_theme = "dark"
    
    st.markdown("""
        <div class="glass-card" style="margin-bottom: 1.5rem;">
            <h4 style="margin-top: 0;">🎨 Theme Selection</h4>
            <p style="color: var(--text-muted);">
                Choose your preferred visual theme. Changes apply instantly.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Theme cards
    cols = st.columns(3)
    
    for i, (theme_key, theme_data) in enumerate(THEMES.items()):
        with cols[i]:
            is_selected = st.session_state.app_theme == theme_key
            border_style = "border: 2px solid var(--accent-primary);" if is_selected else ""
            
            st.markdown(f"""
                <div class="glass-card" style="text-align: center; min-height: 140px; {border_style}">
                    <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">
                        {theme_data['icon']}
                    </div>
                    <div style="font-weight: 600; color: var(--text-primary);">
                        {theme_data['name']}
                    </div>
                    {'<div style="color: var(--accent-primary); font-size: 0.8rem; margin-top: 0.25rem;">✓ Active</div>' if is_selected else ''}
                </div>
            """, unsafe_allow_html=True)
            
            if st.button(
                "Selected" if is_selected else "Select", 
                key=f"theme_{theme_key}",
                use_container_width=True,
                type="primary" if is_selected else "secondary"
            ):
                st.session_state.app_theme = theme_key
                st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ROYGBIV info
    if st.session_state.app_theme == "roygbiv":
        st.markdown("""
            <div class="glass-card rainbow-border">
                <h4 style="margin-top: 0;">🌈 ROYGBIV Rainbow Theme</h4>
                <p style="color: var(--text-secondary); margin: 0;">
                    <strong>R</strong>ed • <strong>O</strong>range • <strong>Y</strong>ellow • 
                    <strong>G</strong>reen • <strong>B</strong>lue • <strong>I</strong>ndigo • <strong>V</strong>iolet
                </p>
                <p style="color: var(--text-muted); margin-top: 0.5rem; margin-bottom: 0;">
                    Features animated rainbow borders and gradient accents throughout the interface.
                </p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Additional appearance settings
    col1, col2 = st.columns(2)
    
    with col1:
        accent = st.color_picker("Custom Accent Color (coming soon)", "#6366f1", disabled=True)
    
    with col2:
        font_size = st.selectbox(
            "Font Size (coming soon)",
            ["Default", "Large", "Extra Large"],
            disabled=True
        )


def render_data_settings():
    """Render data management settings."""
    st.markdown("## 🗃️ Data Management")
    
    from backend.repo_manager import get_repo_manager
    
    manager = get_repo_manager()
    repos = manager.list_repositories()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{len(repos)}</div>
                <div class="stat-label">Repositories</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        total_files = sum(r.file_count for r in repos)
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{total_files}</div>
                <div class="stat-label">Total Files</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        total_size = sum(r.total_size for r in repos)
        size_mb = total_size / (1024 * 1024)
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{size_mb:.1f} MB</div>
                <div class="stat-label">Disk Usage</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.ai_chat_history = []
            st.success("Chat history cleared!")
    
    with col2:
        if st.button("⚠️ Delete All Repos", use_container_width=True, type="secondary"):
            st.session_state.confirm_delete_all = True
    
    if st.session_state.get("confirm_delete_all"):
        st.warning("⚠️ This will delete ALL cloned repositories!")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Yes, Delete All", type="primary"):
                for repo in repos:
                    manager.delete_repository(repo.name)
                st.session_state.active_repo = None
                st.session_state.confirm_delete_all = False
                st.success("All repositories deleted")
                st.rerun()
        with col2:
            if st.button("Cancel"):
                st.session_state.confirm_delete_all = False
                st.rerun()


def render_about():
    """Render about section."""
    st.markdown("## ℹ️ About")
    
    st.markdown("""
        <div class="glass-card">
            <h3>RepoPilot AI v2.0</h3>
            <p>Your intelligent code companion powered by AI.</p>
            
            <h4>Features</h4>
            <ul>
                <li>📥 Clone repositories from GitHub, GitLab, Bitbucket</li>
                <li>💬 AI-powered code chat with multiple agents</li>
                <li>📂 Interactive file explorer with syntax highlighting</li>
                <li>🔍 Full-text code search</li>
                <li>📊 Repository statistics and analytics</li>
            </ul>
            
            <h4>Powered By</h4>
            <ul>
                <li>NVIDIA Nemotron-3 via OpenRouter</li>
                <li>Streamlit for the UI</li>
                <li>Python 3.9+</li>
            </ul>
            
            <p style="color: var(--text-muted); margin-top: 1rem;">
                MIT License • 2024
            </p>
        </div>
    """, unsafe_allow_html=True)


def render_keyboard_shortcuts():
    """Render keyboard shortcuts reference."""
    st.markdown("## ⌨️ Keyboard Shortcuts")
    
    shortcuts = [
        ("R", "Refresh page"),
        ("1-5", "Navigate to page"),
        ("Ctrl+K", "Open search (coming soon)"),
        ("Escape", "Close dialogs"),
    ]
    
    for key, action in shortcuts:
        st.markdown(f"- **{key}**: {action}")


def main():
    st.markdown("# ⚙️ Settings")
    st.markdown("Configure your RepoPilot AI experience")
    st.markdown("---")
    
    # Settings tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔑 API", "🎨 Appearance", "🗃️ Data", "ℹ️ About"])
    
    with tab1:
        render_api_settings()
    
    with tab2:
        render_appearance_settings()
    
    with tab3:
        render_data_settings()
    
    with tab4:
        render_about()
        render_keyboard_shortcuts()


if __name__ == "__main__":
    main()
