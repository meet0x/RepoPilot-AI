"""
RepoPilot AI - Premium Dark Theme Styles
Modern glassmorphism design with gradient accents
"""

CUSTOM_CSS = """
<style>
/* ============================================
   CSS Variables - Premium Dark Theme
   ============================================ */
:root {
    --bg-primary: #0a0a0f;
    --bg-secondary: #12121a;
    --bg-card: rgba(20, 20, 30, 0.8);
    --bg-glass: rgba(255, 255, 255, 0.03);
    --border-color: rgba(255, 255, 255, 0.08);
    --border-glow: rgba(99, 102, 241, 0.3);
    --text-primary: #f0f0f5;
    --text-secondary: #a0a0b0;
    --text-muted: #606070;
    --accent-primary: #6366f1;
    --accent-secondary: #8b5cf6;
    --accent-success: #10b981;
    --accent-warning: #f59e0b;
    --accent-error: #ef4444;
    --gradient-primary: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
    --gradient-glow: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%);
    --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.3);
    --shadow-md: 0 4px 16px rgba(0, 0, 0, 0.4);
    --shadow-lg: 0 8px 32px rgba(0, 0, 0, 0.5);
    --shadow-glow: 0 0 20px rgba(99, 102, 241, 0.2);
}

/* ============================================
   Base Styles
   ============================================ */
.stApp {
    background: var(--bg-primary) !important;
}

.main .block-container {
    padding: 2rem 3rem !important;
    max-width: 1400px !important;
}

/* Hide Streamlit branding */
#MainMenu, footer, header {
    visibility: hidden !important;
}

/* ============================================
   Typography
   ============================================ */
h1, h2, h3, h4, h5, h6 {
    color: var(--text-primary) !important;
    font-weight: 600 !important;
}

h1 {
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 2.5rem !important;
    margin-bottom: 0.5rem !important;
}

p, span, label {
    color: var(--text-secondary) !important;
}

/* ============================================
   Cards & Containers
   ============================================ */
.glass-card {
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 1.5rem;
    box-shadow: var(--shadow-md);
    transition: all 0.3s ease;
}

.glass-card:hover {
    border-color: var(--border-glow);
    box-shadow: var(--shadow-glow);
    transform: translateY(-2px);
}

.stat-card {
    background: var(--gradient-glow);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 1.25rem;
    text-align: center;
}

.stat-number {
    font-size: 2rem;
    font-weight: 700;
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.stat-label {
    color: var(--text-muted);
    font-size: 0.875rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* ============================================
   Sidebar
   ============================================ */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border-color) !important;
}

[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: var(--text-primary) !important;
}

/* ============================================
   Buttons
   ============================================ */
.stButton > button {
    background: var(--gradient-primary) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.625rem 1.5rem !important;
    font-weight: 500 !important;
    transition: all 0.3s ease !important;
    box-shadow: var(--shadow-sm) !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: var(--shadow-glow), var(--shadow-md) !important;
}

.stButton > button:active {
    transform: translateY(0) !important;
}

/* Secondary button style */
.secondary-btn > button {
    background: transparent !important;
    border: 1px solid var(--border-color) !important;
    color: var(--text-primary) !important;
}

.secondary-btn > button:hover {
    border-color: var(--accent-primary) !important;
    background: var(--bg-glass) !important;
}

/* ============================================
   Inputs
   ============================================ */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 10px !important;
    color: var(--text-primary) !important;
    padding: 0.75rem 1rem !important;
    transition: all 0.3s ease !important;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--accent-primary) !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
}

.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {
    color: var(--text-muted) !important;
}

/* ============================================
   Select & Multiselect
   ============================================ */
.stSelectbox > div > div,
.stMultiSelect > div > div {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 10px !important;
}

/* ============================================
   Chat Messages
   ============================================ */
[data-testid="stChatMessage"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    margin-bottom: 0.75rem !important;
}

[data-testid="stChatMessage"][data-testid*="user"] {
    background: var(--gradient-glow) !important;
    border-color: var(--border-glow) !important;
}

.stChatInputContainer {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
}

/* ============================================
   Code Blocks
   ============================================ */
.stCodeBlock {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 10px !important;
}

code {
    color: var(--accent-secondary) !important;
    background: rgba(139, 92, 246, 0.1) !important;
    padding: 0.125rem 0.375rem !important;
    border-radius: 4px !important;
}

/* ============================================
   Expanders
   ============================================ */
.streamlit-expanderHeader {
    background: var(--bg-glass) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 10px !important;
    color: var(--text-primary) !important;
}

.streamlit-expanderContent {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-color) !important;
    border-top: none !important;
    border-radius: 0 0 10px 10px !important;
}

/* ============================================
   Tabs
   ============================================ */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-glass) !important;
    border-radius: 10px !important;
    padding: 0.25rem !important;
    gap: 0.25rem !important;
}

.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: 8px !important;
    color: var(--text-secondary) !important;
    padding: 0.5rem 1rem !important;
}

.stTabs [aria-selected="true"] {
    background: var(--gradient-primary) !important;
    color: white !important;
}

/* ============================================
   Progress & Spinners
   ============================================ */
.stProgress > div > div {
    background: var(--gradient-primary) !important;
}

.stSpinner > div {
    border-top-color: var(--accent-primary) !important;
}

/* ============================================
   Metrics
   ============================================ */
[data-testid="stMetricValue"] {
    background: var(--gradient-primary);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700 !important;
}

[data-testid="stMetricLabel"] {
    color: var(--text-muted) !important;
}

/* ============================================
   File Tree Styles
   ============================================ */
.file-tree-item {
    display: flex;
    align-items: center;
    padding: 0.5rem 0.75rem;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
    color: var(--text-secondary);
}

.file-tree-item:hover {
    background: var(--bg-glass);
    color: var(--text-primary);
}

.file-tree-item.active {
    background: var(--gradient-glow);
    border: 1px solid var(--border-glow);
    color: var(--text-primary);
}

.file-tree-folder {
    color: var(--accent-warning);
}

.file-tree-file {
    color: var(--accent-primary);
}

/* ============================================
   Animations
   ============================================ */
@keyframes pulse-glow {
    0%, 100% {
        box-shadow: 0 0 10px rgba(99, 102, 241, 0.3);
    }
    50% {
        box-shadow: 0 0 20px rgba(99, 102, 241, 0.5);
    }
}

@keyframes slide-up {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.animate-pulse {
    animation: pulse-glow 2s infinite;
}

.animate-slide-up {
    animation: slide-up 0.3s ease-out;
}

/* ============================================
   Scrollbar
   ============================================ */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--bg-secondary);
}

::-webkit-scrollbar-thumb {
    background: var(--border-color);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--text-muted);
}

/* ============================================
   Responsive Design
   ============================================ */
@media (max-width: 768px) {
    .main .block-container {
        padding: 1rem !important;
    }
    
    h1 {
        font-size: 1.75rem !important;
    }
}
</style>
"""

def inject_custom_css():
    """Inject custom CSS into Streamlit app."""
    import streamlit as st
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
