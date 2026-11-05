"""
Bespoke UI/UX Design System for Cognita AI.
Obsidian & Electric Blue Dark Theme:
- Midnight obsidian canvas (#0A0E17) with subtle atmospheric glassmorphism
- High-contrast pure white (#FFFFFF) and silver (#F1F5F9) typography
- Interactive Top Task Bar with responsive glowing indicators
- High-contrast accessible option cards for test-taking and review
- Modern dark-theme card elevation and tactile buttons
"""

import streamlit as st


def apply_theme():
    """Injects Obsidian & Electric Blue dark theme styling for Cognita AI."""
    custom_css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* Global Typography & Reset */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }

    /* Background Canvas: Midnight Obsidian */
    .stApp {
        background: radial-gradient(circle at 50% 0%, #151C2C 0%, #0A0E17 65%, #070A10 100%) !important;
        background-attachment: fixed !important;
        color: #F8FAFC !important;
    }

    /* Hide Streamlit default clutter */
    #MainMenu {visibility: hidden !important;}
    footer {visibility: hidden !important;}
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 0 !important;
    }
    div[data-testid="stToolbar"] {
        display: none !important;
    }
    div[data-testid="stDecoration"] {
        display: none !important;
    }

    /* Container Spacing */
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 4rem !important;
        max-width: 1140px !important;
    }

    /* =========================================================
       TASK BAR & TOP NAVIGATION (DARK OBSIDIAN & ELECTRIC BLUE)
       ========================================================= */
    .taskbar-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: rgba(15, 23, 42, 0.85);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 12px 20px;
        margin-bottom: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    }

    .taskbar-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        text-decoration: none;
    }

    .taskbar-logo-badge {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #0284C7 0%, #38BDF8 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 17px;
        color: #FFFFFF;
        box-shadow: 0 4px 14px rgba(2, 132, 199, 0.45);
    }

    .taskbar-title {
        font-size: 18px;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FFFFFF;
        line-height: 1.1;
    }

    .taskbar-subtitle {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #38BDF8;
    }

    .taskbar-profile {
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .user-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 5px 14px;
        font-size: 13px;
        font-weight: 600;
        color: #E2E8F0;
    }

    .role-tag {
        font-size: 11px;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 12px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .role-tag-teacher {
        background: rgba(2, 132, 199, 0.2);
        color: #7DD3FC;
        border: 1px solid rgba(56, 189, 248, 0.4);
    }

    .role-tag-student {
        background: rgba(16, 185, 129, 0.2);
        color: #6EE7B7;
        border: 1px solid rgba(16, 185, 129, 0.4);
    }

    .role-tag-admin {
        background: rgba(245, 158, 11, 0.2);
        color: #FCD34D;
        border: 1px solid rgba(245, 158, 11, 0.4);
    }

    /* =========================================================
       GLASSMORPHIC CARDS & CONTAINERS
       ========================================================= */
    div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(17, 24, 39, 0.75) !important;
        backdrop-filter: blur(16px) !important;
        -webkit-backdrop-filter: blur(16px) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 14px !important;
        box-shadow: 0 12px 36px rgba(0, 0, 0, 0.35) !important;
        padding: 1.5rem !important;
        margin-bottom: 1.2rem !important;
        transition: border-color 0.2s ease, transform 0.2s ease !important;
    }

    div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: rgba(56, 189, 248, 0.35) !important;
    }

    /* Headings */
    h1 {
        font-size: 26px !important;
        font-weight: 800 !important;
        letter-spacing: -0.03em !important;
        color: #FFFFFF !important;
        margin-bottom: 6px !important;
    }

    h2 {
        font-size: 20px !important;
        font-weight: 700 !important;
        letter-spacing: -0.02em !important;
        color: #F1F5F9 !important;
    }

    h3 {
        font-size: 17px !important;
        font-weight: 600 !important;
        letter-spacing: -0.01em !important;
        color: #E2E8F0 !important;
    }

    p, span, label {
        color: #CBD5E1;
    }

    /* =========================================================
       BUTTONS & CALL-TO-ACTIONS
       ========================================================= */
    /* Primary Gradient Button */
    button[kind="primary"], .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0284C7 0%, #0369A1 100%) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        letter-spacing: -0.01em !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 10px !important;
        padding: 0.55rem 1.3rem !important;
        box-shadow: 0 4px 16px rgba(2, 132, 199, 0.35) !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }

    button[kind="primary"]:hover, .stButton > button[kind="primary"]:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 22px rgba(56, 189, 248, 0.5) !important;
        background: linear-gradient(135deg, #0EA5E9 0%, #0284C7 100%) !important;
    }

    /* Secondary Neutral Button */
    .stButton > button {
        background: rgba(30, 41, 59, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: #E2E8F0 !important;
        border-radius: 10px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        padding: 0.55rem 1.1rem !important;
        transition: all 0.2s ease !important;
    }

    .stButton > button:hover {
        background: rgba(51, 65, 85, 0.8) !important;
        border-color: rgba(56, 189, 248, 0.4) !important;
        color: #FFFFFF !important;
        transform: translateY(-1px) !important;
    }

    /* =========================================================
       INPUT FIELDS & DROPDOWNS
       ========================================================= */
    input[type="text"], input[type="password"], textarea, div[data-baseweb="select"] {
        background-color: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 10px !important;
        color: #F8FAFC !important;
        font-size: 14px !important;
        transition: all 0.2s ease !important;
    }

    input[type="text"]:focus, input[type="password"]:focus, textarea:focus {
        border-color: #38BDF8 !important;
        box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.25) !important;
    }

    /* File Uploader Dropzone */
    div[data-testid="stFileUploader"] section {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 1.5px dashed rgba(56, 189, 248, 0.4) !important;
        border-radius: 14px !important;
        padding: 24px !important;
        transition: all 0.25s ease !important;
    }

    div[data-testid="stFileUploader"] section:hover {
        border-color: #7DD3FC !important;
        background: rgba(2, 132, 199, 0.08) !important;
    }

    /* Progress bar */
    div[data-testid="stProgress"] > div > div > div {
        background: linear-gradient(90deg, #0284C7 0%, #10B981 100%) !important;
        border-radius: 10px !important;
    }

    /* =========================================================
       HIGH-CONTRAST QUESTION & RESULT CARDS
       ========================================================= */
    .option-card {
        padding: 13px 18px;
        margin: 8px 0;
        border-radius: 10px;
        font-size: 14.5px;
        line-height: 1.5;
        display: flex;
        align-items: center;
        gap: 12px;
        transition: all 0.15s ease;
    }

    .option-card-neutral {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.08);
        color: #E2E8F0;
    }

    .option-card-correct {
        background: rgba(6, 78, 59, 0.45) !important;
        border: 1.5px solid #10B981 !important;
        color: #D1FAE5 !important;
    }

    .option-card-incorrect {
        background: rgba(127, 29, 29, 0.45) !important;
        border: 1.5px solid #EF4444 !important;
        color: #FEE2E2 !important;
    }

    .badge-correct {
        background: rgba(16, 185, 129, 0.18);
        color: #34D399;
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 16px;
        border: 1px solid rgba(16, 185, 129, 0.35);
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }

    .badge-incorrect {
        background: rgba(239, 68, 68, 0.18);
        color: #F87171;
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 16px;
        border: 1px solid rgba(239, 68, 68, 0.35);
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }

    .badge-draft {
        background: rgba(245, 158, 11, 0.18);
        color: #FBBF24;
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 16px;
        border: 1px solid rgba(245, 158, 11, 0.35);
        display: inline-flex;
        align-items: center;
    }

    .explanation-box {
        background: rgba(30, 41, 59, 0.6);
        border-left: 3px solid #38BDF8;
        border-radius: 0 10px 10px 0;
        padding: 14px 18px;
        margin-top: 12px;
        color: #CBD5E1;
        font-size: 14px;
        line-height: 1.6;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 12px !important;
        padding: 14px 18px !important;
    }

    div[data-testid="stMetricLabel"] {
        font-size: 12px !important;
        font-weight: 600 !important;
        color: #94A3B8 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.04em !important;
    }

    div[data-testid="stMetricValue"] {
        font-size: 22px !important;
        font-weight: 800 !important;
        color: #F8FAFC !important;
    }

    /* Sidebar Refinements */
    section[data-testid="stSidebar"] {
        background-color: #0B0F19 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def render_taskbar(user=None, active_tab="", tabs=None, on_tab_change=None):
    """
    Renders the Cognita AI Top Task Bar:
    - Logo + Brand Name
    - Quick Action / View Switcher (Task Bar)
    - User Profile Pill & Quick Actions
    """
    if not user:
        # Pre-login minimalist taskbar
        st.markdown(
            """
            <div class="taskbar-container" style="justify-content: center; padding: 18px 24px;">
                <div class="taskbar-brand">
                    <div class="taskbar-logo-badge">✦</div>
                    <div>
                        <div class="taskbar-title">COGNITA AI</div>
                        <div class="taskbar-subtitle">Quiz Portal</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    # Post-login executive task bar
    role = user.get("role", "User")
    role_class = f"role-tag-{role.lower()}"

    st.markdown(
        f"""
        <div class="taskbar-container">
            <div class="taskbar-brand">
                <div class="taskbar-logo-badge">✦</div>
                <div>
                    <div class="taskbar-title">COGNITA AI</div>
                    <div class="taskbar-subtitle">Quiz Portal</div>
                </div>
            </div>
            <div class="taskbar-profile">
                <div class="user-pill">
                    <span>{user.get('name')}</span>
                    <span class="role-tag {role_class}">{role}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
