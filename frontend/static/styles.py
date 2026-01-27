"""
RepoPilot AI - Premium Theme System
Multiple themes with glassmorphism, gradients, and animations
Includes: Dark, Light, ROYGBIV Rainbow themes
"""

import streamlit as st

# ============================================
# Theme Definitions
# ============================================

THEMES = {
    "dark": {
        "name": "Dark Mode",
        "icon": "🌙",
        "bg_primary": "#0a0a0f",
        "bg_secondary": "#12121a",
        "bg_card": "rgba(20, 20, 30, 0.8)",
        "bg_glass": "rgba(255, 255, 255, 0.03)",
        "border_color": "rgba(255, 255, 255, 0.08)",
        "border_glow": "rgba(99, 102, 241, 0.3)",
        "text_primary": "#f0f0f5",
        "text_secondary": "#a0a0b0",
        "text_muted": "#606070",
        "accent_primary": "#6366f1",
        "accent_secondary": "#8b5cf6",
        "accent_success": "#10b981",
        "accent_warning": "#f59e0b",
        "accent_error": "#ef4444",
        "gradient_primary": "linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%)",
        "gradient_glow": "linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%)",
    },
    "light": {
        "name": "Light Mode",
        "icon": "☀️",
        "bg_primary": "#f8f9fc",
        "bg_secondary": "#ffffff",
        "bg_card": "rgba(255, 255, 255, 0.9)",
        "bg_glass": "rgba(0, 0, 0, 0.02)",
        "border_color": "rgba(0, 0, 0, 0.08)",
        "border_glow": "rgba(99, 102, 241, 0.4)",
        "text_primary": "#1a1a2e",
        "text_secondary": "#4a4a5a",
        "text_muted": "#8a8a9a",
        "accent_primary": "#6366f1",
        "accent_secondary": "#8b5cf6",
        "accent_success": "#059669",
        "accent_warning": "#d97706",
        "accent_error": "#dc2626",
        "gradient_primary": "linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%)",
        "gradient_glow": "linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%)",
    },
    "roygbiv": {
        "name": "ROYGBIV Rainbow",
        "icon": "🌈",
        "bg_primary": "#0d0d1a",
        "bg_secondary": "#151528",
        "bg_card": "rgba(25, 25, 45, 0.85)",
        "bg_glass": "rgba(255, 255, 255, 0.04)",
        "border_color": "rgba(255, 255, 255, 0.1)",
        "border_glow": "rgba(255, 100, 100, 0.3)",
        "text_primary": "#ffffff",
        "text_secondary": "#c0c0d0",
        "text_muted": "#7070a0",
        "accent_primary": "#ff6b6b",
        "accent_secondary": "#4ecdc4",
        "accent_success": "#2ecc71",
        "accent_warning": "#f39c12",
        "accent_error": "#e74c3c",
        "gradient_primary": "linear-gradient(135deg, #ff0000 0%, #ff7f00 14%, #ffff00 28%, #00ff00 42%, #0000ff 57%, #4b0082 71%, #9400d3 100%)",
        "gradient_glow": "linear-gradient(135deg, rgba(255, 0, 0, 0.1) 0%, rgba(255, 127, 0, 0.1) 14%, rgba(255, 255, 0, 0.1) 28%, rgba(0, 255, 0, 0.1) 42%, rgba(0, 0, 255, 0.1) 57%, rgba(75, 0, 130, 0.1) 71%, rgba(148, 0, 211, 0.1) 100%)",
    },
}

def get_theme_css(theme_name: str = "dark") -> str:
    """Generate CSS for a specific theme."""
    theme = THEMES.get(theme_name, THEMES["dark"])
    
    return f"""
<style>
/* ============================================
   CSS Variables - {theme['name']} Theme
   ============================================ */
:root {{
    --bg-primary: {theme['bg_primary']};
    --bg-secondary: {theme['bg_secondary']};
    --bg-card: {theme['bg_card']};
    --bg-glass: {theme['bg_glass']};
    --border-color: {theme['border_color']};
    --border-glow: {theme['border_glow']};
    --text-primary: {theme['text_primary']};
    --text-secondary: {theme['text_secondary']};
    --text-muted: {theme['text_muted']};
    --accent-primary: {theme['accent_primary']};
    --accent-secondary: {theme['accent_secondary']};
    --accent-success: {theme['accent_success']};
    --accent-warning: {theme['accent_warning']};
    --accent-error: {theme['accent_error']};
    --gradient-primary: {theme['gradient_primary']};
    --gradient-glow: {theme['gradient_glow']};
    --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.3);
    --shadow-md: 0 4px 16px rgba(0, 0, 0, 0.4);
    --shadow-lg: 0 8px 32px rgba(0, 0, 0, 0.5);
    --shadow-glow: 0 0 20px {theme['border_glow']};
}}

/* ============================================
   Base Styles
   ============================================ */
.stApp {{
    background: var(--bg-primary) !important;
}}

.main .block-container {{
    padding: 2rem 3rem !important;
    max-width: 1400px !important;
}}

#MainMenu, footer, header {{
    visibility: hidden !important;
}}

/* ============================================
   Typography
   ============================================ */
h1, h2, h3, h4, h5, h6 {{
    color: var(--text-primary) !important;
    font-weight: 600 !important;
}}

h1 {{
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 2.5rem !important;
    margin-bottom: 0.5rem !important;
}}

p, span, label {{
    color: var(--text-secondary) !important;
}}

/* ============================================
   Cards & Containers - HEAVY PREMIUM DESIGN
   ============================================ */
.glass-card {{
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-color);
    border-radius: 20px;
    padding: 1.75rem;
    box-shadow: var(--shadow-md), inset 0 1px 0 rgba(255,255,255,0.05);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}}

.glass-card::before {{
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
}}

.glass-card:hover {{
    border-color: var(--border-glow);
    box-shadow: var(--shadow-glow), var(--shadow-lg);
    transform: translateY(-4px) scale(1.01);
}}

/* Premium Feature Card */
.feature-card {{
    background: var(--bg-card);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    border: 2px solid var(--border-color);
    border-radius: 24px;
    padding: 2rem;
    box-shadow: var(--shadow-lg), inset 0 2px 0 rgba(255,255,255,0.08);
    transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}}

.feature-card::before {{
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: conic-gradient(from 0deg, transparent, var(--accent-primary), transparent 30%);
    animation: rotate-glow 8s linear infinite;
    opacity: 0;
    transition: opacity 0.5s;
}}

.feature-card:hover::before {{
    opacity: 0.15;
}}

.feature-card:hover {{
    border-color: var(--accent-primary);
    box-shadow: 0 0 40px var(--border-glow), var(--shadow-lg);
    transform: translateY(-8px) scale(1.02);
}}

.feature-card-inner {{
    position: relative;
    z-index: 1;
}}

/* Stat Cards */
.stat-card {{
    background: var(--gradient-glow);
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 1.5rem;
    text-align: center;
    transition: all 0.3s ease;
}}

.stat-card:hover {{
    transform: translateY(-2px);
    border-color: var(--border-glow);
}}

.stat-number {{
    font-size: 2.5rem;
    font-weight: 800;
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}

.stat-label {{
    color: var(--text-muted);
    font-size: 0.875rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 0.5rem;
}}

/* ============================================
   Sidebar
   ============================================ */
[data-testid="stSidebar"] {{
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border-color) !important;
}}

[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {{
    color: var(--text-primary) !important;
}}

/* ============================================
   Buttons - Heavy Premium Style
   ============================================ */
.stButton > button {{
    background: var(--gradient-primary) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.75rem 2rem !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: var(--shadow-sm), 0 4px 15px rgba(99, 102, 241, 0.3) !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}}

.stButton > button:hover {{
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: var(--shadow-glow), var(--shadow-md), 0 8px 25px rgba(99, 102, 241, 0.4) !important;
}}

.stButton > button:active {{
    transform: translateY(0) scale(0.98) !important;
}}

.secondary-btn > button {{
    background: transparent !important;
    border: 2px solid var(--border-color) !important;
    color: var(--text-primary) !important;
    box-shadow: none !important;
}}

.secondary-btn > button:hover {{
    border-color: var(--accent-primary) !important;
    background: var(--bg-glass) !important;
    box-shadow: var(--shadow-glow) !important;
}}

/* ============================================
   Inputs - Heavy Design
   ============================================ */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {{
    background: var(--bg-secondary) !important;
    border: 2px solid var(--border-color) !important;
    border-radius: 14px !important;
    color: var(--text-primary) !important;
    padding: 1rem 1.25rem !important;
    transition: all 0.3s ease !important;
    font-size: 1rem !important;
}}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {{
    border-color: var(--accent-primary) !important;
    box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.15) !important;
}}

/* ============================================
   Select & Multiselect
   ============================================ */
.stSelectbox > div > div,
.stMultiSelect > div > div {{
    background: var(--bg-secondary) !important;
    border: 2px solid var(--border-color) !important;
    border-radius: 14px !important;
}}

/* ============================================
   Chat Messages - Premium Style
   ============================================ */
[data-testid="stChatMessage"] {{
    background: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 16px !important;
    padding: 1.25rem !important;
    margin-bottom: 1rem !important;
    box-shadow: var(--shadow-sm) !important;
}}

[data-testid="stChatMessage"][data-testid*="user"] {{
    background: var(--gradient-glow) !important;
    border-color: var(--border-glow) !important;
}}

.stChatInputContainer {{
    background: var(--bg-secondary) !important;
    border: 2px solid var(--border-color) !important;
    border-radius: 16px !important;
}}

/* ============================================
   Code Blocks
   ============================================ */
.stCodeBlock {{
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 14px !important;
}}

code {{
    color: var(--accent-secondary) !important;
    background: rgba(139, 92, 246, 0.15) !important;
    padding: 0.2rem 0.5rem !important;
    border-radius: 6px !important;
    font-weight: 500 !important;
}}

/* ============================================
   Expanders - Heavy Style
   ============================================ */
.streamlit-expanderHeader {{
    background: var(--bg-glass) !important;
    border: 2px solid var(--border-color) !important;
    border-radius: 14px !important;
    color: var(--text-primary) !important;
    font-weight: 600 !important;
}}

.streamlit-expanderContent {{
    background: var(--bg-card) !important;
    border: 2px solid var(--border-color) !important;
    border-top: none !important;
    border-radius: 0 0 14px 14px !important;
}}

/* ============================================
   Tabs - Heavy Premium Design
   ============================================ */
.stTabs [data-baseweb="tab-list"] {{
    background: var(--bg-glass) !important;
    border-radius: 14px !important;
    padding: 0.4rem !important;
    gap: 0.4rem !important;
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.1) !important;
}}

.stTabs [data-baseweb="tab"] {{
    background: transparent !important;
    border-radius: 10px !important;
    color: var(--text-secondary) !important;
    padding: 0.75rem 1.5rem !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
}}

.stTabs [aria-selected="true"] {{
    background: var(--gradient-primary) !important;
    color: white !important;
    box-shadow: var(--shadow-sm) !important;
}}

/* ============================================
   Progress & Spinners
   ============================================ */
.stProgress > div > div {{
    background: var(--gradient-primary) !important;
    border-radius: 8px !important;
}}

.stSpinner > div {{
    border-top-color: var(--accent-primary) !important;
}}

/* ============================================
   Metrics - Heavy Design
   ============================================ */
[data-testid="stMetricValue"] {{
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800 !important;
    font-size: 2rem !important;
}}

[data-testid="stMetricLabel"] {{
    color: var(--text-muted) !important;
    font-weight: 500 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
}}

/* ============================================
   File Tree Styles
   ============================================ */
.file-tree-item {{
    display: flex;
    align-items: center;
    padding: 0.625rem 1rem;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.3s ease;
    color: var(--text-secondary);
    border: 1px solid transparent;
}}

.file-tree-item:hover {{
    background: var(--bg-glass);
    color: var(--text-primary);
    border-color: var(--border-color);
}}

.file-tree-item.active {{
    background: var(--gradient-glow);
    border: 1px solid var(--border-glow);
    color: var(--text-primary);
}}

/* ============================================
   ROYGBIV Rainbow Specific Animations
   ============================================ */
@keyframes rainbow-border {{
    0% {{ border-color: #ff0000; box-shadow: 0 0 20px rgba(255,0,0,0.3); }}
    14% {{ border-color: #ff7f00; box-shadow: 0 0 20px rgba(255,127,0,0.3); }}
    28% {{ border-color: #ffff00; box-shadow: 0 0 20px rgba(255,255,0,0.3); }}
    42% {{ border-color: #00ff00; box-shadow: 0 0 20px rgba(0,255,0,0.3); }}
    57% {{ border-color: #0000ff; box-shadow: 0 0 20px rgba(0,0,255,0.3); }}
    71% {{ border-color: #4b0082; box-shadow: 0 0 20px rgba(75,0,130,0.3); }}
    85% {{ border-color: #9400d3; box-shadow: 0 0 20px rgba(148,0,211,0.3); }}
    100% {{ border-color: #ff0000; box-shadow: 0 0 20px rgba(255,0,0,0.3); }}
}}

@keyframes rotate-glow {{
    from {{ transform: rotate(0deg); }}
    to {{ transform: rotate(360deg); }}
}}

.rainbow-border {{
    animation: rainbow-border 5s linear infinite;
}}

/* ============================================
   Heavy Animations
   ============================================ */
@keyframes pulse-glow {{
    0%, 100% {{
        box-shadow: 0 0 15px var(--border-glow);
    }}
    50% {{
        box-shadow: 0 0 30px var(--border-glow);
    }}
}}

@keyframes slide-up {{
    from {{
        opacity: 0;
        transform: translateY(20px);
    }}
    to {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

@keyframes fade-in {{
    from {{ opacity: 0; }}
    to {{ opacity: 1; }}
}}

@keyframes scale-in {{
    from {{
        opacity: 0;
        transform: scale(0.9);
    }}
    to {{
        opacity: 1;
        transform: scale(1);
    }}
}}

@keyframes shimmer {{
    0% {{ background-position: -200% 0; }}
    100% {{ background-position: 200% 0; }}
}}

.animate-pulse {{
    animation: pulse-glow 2s ease-in-out infinite;
}}

.animate-slide-up {{
    animation: slide-up 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}}

.animate-fade-in {{
    animation: fade-in 0.4s ease-out;
}}

.animate-scale-in {{
    animation: scale-in 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}}

.shimmer {{
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
    background-size: 200% 100%;
    animation: shimmer 2s infinite;
}}

/* ============================================
   Badge Styles
   ============================================ */
.badge {{
    display: inline-flex;
    align-items: center;
    padding: 0.35rem 0.85rem;
    border-radius: 50px;
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}}

.badge-success {{
    background: rgba(16, 185, 129, 0.15);
    color: var(--accent-success);
    border: 1px solid var(--accent-success);
}}

.badge-warning {{
    background: rgba(245, 158, 11, 0.15);
    color: var(--accent-warning);
    border: 1px solid var(--accent-warning);
}}

.badge-error {{
    background: rgba(239, 68, 68, 0.15);
    color: var(--accent-error);
    border: 1px solid var(--accent-error);
}}

.badge-info {{
    background: rgba(99, 102, 241, 0.15);
    color: var(--accent-primary);
    border: 1px solid var(--accent-primary);
}}

/* ============================================
   Icon Containers
   ============================================ */
.icon-container {{
    width: 64px;
    height: 64px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2rem;
    background: var(--gradient-glow);
    border: 1px solid var(--border-color);
    margin-bottom: 1rem;
}}

.icon-container-large {{
    width: 80px;
    height: 80px;
    border-radius: 20px;
    font-size: 2.5rem;
    background: var(--gradient-primary);
    box-shadow: var(--shadow-md);
}}

/* ============================================
   Scrollbar
   ============================================ */
::-webkit-scrollbar {{
    width: 10px;
    height: 10px;
}}

::-webkit-scrollbar-track {{
    background: var(--bg-secondary);
    border-radius: 5px;
}}

::-webkit-scrollbar-thumb {{
    background: var(--border-color);
    border-radius: 5px;
    border: 2px solid var(--bg-secondary);
}}

::-webkit-scrollbar-thumb:hover {{
    background: var(--text-muted);
}}

/* ============================================
   Responsive Design
   ============================================ */
@media (max-width: 768px) {{
    .main .block-container {{
        padding: 1rem !important;
    }}
    
    h1 {{
        font-size: 1.75rem !important;
    }}
    
    .feature-card {{
        padding: 1.25rem;
    }}
}}
</style>
"""


def inject_custom_css(theme: str = None):
    """Inject custom CSS into Streamlit app with the selected theme."""
    # Get theme from session state if not provided
    if theme is None:
        theme = st.session_state.get("app_theme", "dark")
    
    css = get_theme_css(theme)
    st.markdown(css, unsafe_allow_html=True)


def get_available_themes():
    """Get list of available themes."""
    return {k: v["name"] for k, v in THEMES.items()}


def get_theme_icon(theme_name: str) -> str:
    """Get icon for a theme."""
    return THEMES.get(theme_name, THEMES["dark"])["icon"]


# Legacy support
CUSTOM_CSS = get_theme_css("dark")
