import base64
import hashlib
import hmac
import html
import json
import secrets
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from modules.data import (
    get_data,
    get_clean_data,
    set_source_data,
    read_uploaded_file,
)
from modules.metrics import calculate_kpis, grouped_sum

# -------------------------------------------------------------------
# PAGE CONFIG (must be the very first Streamlit command)
# -------------------------------------------------------------------
st.set_page_config(
    page_title="Bangalore Traffic Intelligence",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------------------------
# AUTHENTICATION (users saved in data/users.json)
# -------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
TRAFFIC_IMAGE_PATH = BASE_DIR / "assets" / "bangalore_traffic.jpg"
USERS_FILE = BASE_DIR / "data" / "users.json"  # <- registered users are saved here


# -------------------------------------------------------------------
# AUTHENTICATION & REGISTRATION HELPERS (persistent, per-user salt)
# -------------------------------------------------------------------
def _hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()


def _load_users() -> dict:
    if USERS_FILE.exists():
        try:
            return json.loads(USERS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save_users(users: dict) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")


def _get_users() -> dict:
    users = _load_users()
    if "admin@traffic.in" not in users:
        salt = secrets.token_hex(16)
        users["admin@traffic.in"] = {
            "name": "Traffic Admin",
            "salt": salt,
            "password_hash": _hash_password("admin123", salt),
        }
        _save_users(users)
    return users


def register_user(
    full_name: str, email: str, password: str, confirm_password: str
) -> tuple[bool, str]:
    clean_name = full_name.strip()
    clean_email = email.strip().lower()

    if not clean_name or not clean_email or not password:
        return False, "Please fill in Full Name, Email Address, and Password."
    if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        return False, "Please enter a valid email address."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if password != confirm_password:
        return False, "Passwords do not match."

    users = _get_users()
    if clean_email in users:
        return False, "An account with this email already exists."

    salt = secrets.token_hex(16)
    users[clean_email] = {
        "name": clean_name,
        "salt": salt,
        "password_hash": _hash_password(password, salt),
    }
    _save_users(users)
    return True, "Account created! You can now log in."


def verify_user(email: str, password: str) -> tuple[bool, str]:
    clean_email = email.strip().lower()
    user = _get_users().get(clean_email)
    if not user:
        return False, ""
    expected = user["password_hash"]
    actual = _hash_password(password, user["salt"])
    if hmac.compare_digest(expected, actual):
        return True, user["name"]
    return False, ""


def logout() -> None:
    for key in (
        "authenticated_user",
        "authenticated_name",
        "login_email_input",
        "login_password_input",
        "reg_name_input",
        "reg_email_input",
        "reg_password_input",
        "reg_confirm_input",
    ):
        st.session_state.pop(key, None)
    st.session_state["auth_active_tab"] = "login"


def _get_auth_css() -> str:
    if TRAFFIC_IMAGE_PATH.exists():
        encoded = base64.b64encode(TRAFFIC_IMAGE_PATH.read_bytes()).decode("utf-8")
        bg_rule = f"""
        background-image:
            linear-gradient(180deg, rgba(235, 242, 252, 0.72) 0%, rgba(220, 232, 248, 0.55) 55%, rgba(16, 32, 56, 0.78) 100%),
            url("data:image/jpeg;base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        """
    else:
        bg_rule = """
        background: linear-gradient(180deg, #EBF2FC 0%, #DCE8F8 60%, #162B4D 100%);
        """

    return f"""
    <style>
        [data-testid="stAppViewContainer"] {{
            {bg_rule}
        }}
        [data-testid="stHeader"] {{
            background: transparent;
        }}
        [data-testid="stSidebar"] {{
            display: none;
        }}
        .block-container {{
            max-width: 1280px;
            padding-top: 1.2rem;
            padding-bottom: 4.5rem;
        }}
        .auth-topbar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 6px 12px 18px 12px;
        }}
        .brand-wrap {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .brand-title {{
            font-size: 1.65rem;
            font-weight: 800;
            line-height: 1.1;
            color: #132238;
        }}
        .brand-tagline {{
            font-size: 0.92rem;
            font-weight: 600;
            color: #1E3A5F;
            margin-top: 2px;
        }}
        .top-pillars {{
            font-size: 0.92rem;
            font-weight: 600;
            color: #182A45;
            background: rgba(255, 255, 255, 0.78);
            padding: 6px 14px;
            border-radius: 999px;
            backdrop-filter: blur(6px);
        }}
        div[data-testid="stVerticalBlock"]:has(> div.auth-card-marker) {{
            background: rgba(255, 255, 255, 0.96);
            border-radius: 20px;
            padding: 24px 28px 28px 28px;
            box-shadow: 0 20px 50px rgba(15, 23, 42, 0.25);
            border: 1px solid rgba(255, 255, 255, 0.85);
        }}
        .col-heading {{
            font-size: 1.35rem;
            font-weight: 750;
            color: #16243B;
            margin-bottom: 2px;
        }}
        .col-sub {{
            font-size: 0.88rem;
            color: #64748B;
            margin-bottom: 16px;
        }}
        .login-submit button {{
            width: 100%;
            background-color: #1D63DC !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 0.55rem 1rem !important;
            font-weight: 650 !important;
        }}
        .login-submit button:hover {{
            background-color: #154FB8 !important;
        }}
        .register-submit button {{
            width: 100%;
            background-color: #26A65B !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 0.55rem 1rem !important;
            font-weight: 650 !important;
        }}
        .register-submit button:hover {{
            background-color: #1E8A4B !important;
        }}
        .auth-footer-bar {{
            position: fixed;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(13, 27, 48, 0.92);
            color: #FFFFFF;
            padding: 10px 28px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.86rem;
            z-index: 999;
            backdrop-filter: blur(8px);
        }}
        .footer-features {{
            display: flex;
            gap: 28px;
            flex-wrap: wrap;
        }}
        .footer-script {{
            font-family: Georgia, serif;
            font-style: italic;
            font-size: 1.35rem;
            color: #F8FAFC;
        }}
    </style>
    """


def require_login() -> None:
    if st.session_state.get("authenticated_user"):
        return

    st.markdown(_get_auth_css(), unsafe_allow_html=True)

    # Top Header
    st.markdown(
        """
        <div class="auth-topbar">
            <div class="brand-wrap">
                <div style="font-size:2.1rem;">🏛️</div>
                <div>
                    <div class="brand-title">Bangalore<br>Traffic Intelligence</div>
                    <div class="brand-tagline">Smarter Traffic. Safer Bengaluru.</div>
                </div>
            </div>
            <div class="top-pillars">📊 Analyze • Predict • Plan</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Single-View Centered Card (toggles between Login and Register)
    _, center_col, _ = st.columns([0.22, 0.56, 0.22])
    with center_col:
        with st.container():
            st.markdown('<div class="auth-card-marker"></div>', unsafe_allow_html=True)

            active_tab = st.session_state.get("auth_active_tab", "login")
            btn_left, btn_right = st.columns(2)

            with btn_left:
                if st.button(
                    "👤 Login",
                    width="stretch",
                    type="primary" if active_tab == "login" else "secondary",
                    key="btn_tab_login",
                ):
                    st.session_state["auth_active_tab"] = "login"
                    st.rerun()

            with btn_right:
                if st.button(
                    "👤+ Register",
                    width="stretch",
                    type="primary" if active_tab == "register" else "secondary",
                    key="btn_tab_register",
                ):
                    st.session_state["auth_active_tab"] = "register"
                    st.rerun()

            st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

            flash_msg = st.session_state.pop("auth_flash", None)
            if flash_msg:
                st.success(flash_msg)

            if active_tab == "login":
                st.markdown('<div class="col-heading">Welcome Back!</div>', unsafe_allow_html=True)
                st.markdown('<div class="col-sub">Login to access your dashboard</div>', unsafe_allow_html=True)

                with st.form("login_form", clear_on_submit=False):
                    login_email = st.text_input(
                        "Email Address",
                        placeholder="✉  Email Address",
                        key="login_email_input",
                    )
                    login_password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="🔒  Password",
                        key="login_password_input",
                    )

                    st.markdown('<div class="login-submit">', unsafe_allow_html=True)
                    login_clicked = st.form_submit_button("➔ Login")
                    st.markdown("</div>", unsafe_allow_html=True)

                    if login_clicked:
                        ok, user_name = verify_user(login_email, login_password)
                        if ok:
                            st.session_state["authenticated_user"] = login_email.strip().lower()
                            st.session_state["authenticated_name"] = user_name
                            st.rerun()
                        else:
                            st.error("Invalid email or password.")

                if st.button("Forgot Password?", type="secondary", key="btn_forgot_password"):
                    st.info("Default demo login: admin@traffic.in / admin123")

            else:
                st.markdown('<div class="col-heading">Create Account</div>', unsafe_allow_html=True)
                st.markdown('<div class="col-sub">Register to explore our traffic insights</div>', unsafe_allow_html=True)

                with st.form("register_form", clear_on_submit=True):
                    reg_name = st.text_input(
                        "Full Name",
                        placeholder="👤  Full Name",
                        key="reg_name_input",
                    )
                    reg_email = st.text_input(
                        "Email Address",
                        placeholder="✉  Email Address",
                        key="reg_email_input",
                    )
                    reg_password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="🔒  Password",
                        key="reg_password_input",
                    )
                    reg_confirm = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="🔒  Confirm Password",
                        key="reg_confirm_input",
                    )

                    st.markdown('<div class="register-submit">', unsafe_allow_html=True)
                    reg_clicked = st.form_submit_button("👤+ Register")
                    st.markdown("</div>", unsafe_allow_html=True)

                    if reg_clicked:
                        ok, msg = register_user(reg_name, reg_email, reg_password, reg_confirm)
                        if ok:
                            st.session_state["auth_flash"] = msg
                            st.session_state["auth_active_tab"] = "login"
                            st.rerun()
                        else:
                            st.error(msg)

    # Bottom Feature Strip
    st.markdown(
        """
        <div class="auth-footer-bar">
            <div class="footer-features">
                <div>🚗 <b>Real-Time Traffic Analysis</b></div>
                <div>🛡️ <b>Accident Insights & Safety Alerts</b></div>
                <div>📈 <b>Data-Driven Urban Planning</b></div>
            </div>
            <div class="footer-script">Bengaluru</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.stop()



# -------------------------------------------------------------------
# THEME: background, sidebar, page banner
# -------------------------------------------------------------------
CSS_MAIN = """
<style>
    /* ---------- PAGE BACKGROUND ---------- */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 8% 12%, rgba(59, 130, 246, 0.20) 0, transparent 38%),
            radial-gradient(circle at 92% 8%, rgba(236, 72, 153, 0.12) 0, transparent 34%),
            radial-gradient(circle at 85% 90%, rgba(16, 185, 129, 0.15) 0, transparent 38%),
            radial-gradient(circle at 12% 88%, rgba(245, 158, 11, 0.13) 0, transparent 34%),
            linear-gradient(rgba(37, 99, 235, 0.045) 1px, transparent 1px),
            linear-gradient(90deg, rgba(37, 99, 235, 0.045) 1px, transparent 1px),
            linear-gradient(160deg, #EAF1FF 0%, #F6F9FF 50%, #EEF6FF 100%);
        background-size: auto, auto, auto, auto, 36px 36px, 36px 36px, auto;
        background-attachment: fixed;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        max-width: 1500px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    /* ---------- SIDEBAR ---------- */
    [data-testid="stSidebar"] {
        background:
            radial-gradient(circle at 20% 0%, rgba(59, 130, 246, 0.35) 0, transparent 45%),
            radial-gradient(circle at 100% 100%, rgba(16, 185, 129, 0.22) 0, transparent 45%),
            linear-gradient(180deg, #0B1B3A 0%, #12295A 55%, #0E2147 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    [data-testid="stSidebar"] * {
        color: #E6EEFF;
    }
    [data-testid="stSidebarNav"] a {
        border-radius: 10px;
        margin: 2px 6px;
        padding: 6px 10px;
        transition: background 0.2s ease;
    }
    [data-testid="stSidebarNav"] a:hover {
        background: rgba(255, 255, 255, 0.10);
    }
    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background: linear-gradient(90deg, rgba(59, 130, 246, 0.55), rgba(59, 130, 246, 0.18));
        border-left: 3px solid #60A5FA;
    }
    [data-testid="stSidebarNav"] span {
        color: #E6EEFF !important;
        font-weight: 600;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.12);
    }
    .sb-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 6px 4px 14px 4px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
        margin-bottom: 14px;
    }
    .sb-logo {
        width: 44px;
        height: 44px;
        border-radius: 12px;
        background: linear-gradient(135deg, #3B82F6, #22C55E);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        box-shadow: 0 6px 18px rgba(59, 130, 246, 0.45);
    }
    .sb-title {
        font-size: 1.02rem;
        font-weight: 800;
        line-height: 1.15;
        color: #FFFFFF;
    }
    .sb-sub {
        font-size: 0.74rem;
        color: #9FB6E6;
        margin-top: 2px;
    }
    .sb-lights {
        display: flex;
        gap: 6px;
        margin: 0 0 14px 4px;
    }
    .sb-lights span {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        display: inline-block;
    }
    .sb-user {
        display: flex;
        align-items: center;
        gap: 12px;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 14px;
        padding: 12px 14px;
        margin: 6px 0 12px 0;
    }
    .sb-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: linear-gradient(135deg, #F59E0B, #EF4444);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.05rem;
        color: #FFFFFF;
    }
    .sb-user-name {
        font-weight: 700;
        font-size: 0.92rem;
        color: #FFFFFF;
    }
    .sb-user-role {
        font-size: 0.74rem;
        color: #8FE3B0;
    }
    [data-testid="stSidebar"] .stButton button {
        background: linear-gradient(90deg, #EF4444, #DC2626);
        color: #FFFFFF;
        border: none;
        border-radius: 10px;
        font-weight: 700;
        box-shadow: 0 6px 16px rgba(239, 68, 68, 0.35);
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background: linear-gradient(90deg, #F87171, #EF4444);
        color: #FFFFFF;
    }

    /* ---------- HERO ---------- */
    .hero {
        background:
            radial-gradient(circle at 90% 20%, rgba(96, 165, 250, 0.45) 0, transparent 40%),
            linear-gradient(115deg, #0F2A5C 0%, #1D4ED8 100%);
        border-radius: 18px;
        padding: 28px 32px;
        margin-bottom: 18px;
        box-shadow: 0 14px 34px rgba(29, 78, 216, 0.28);
    }
    .hero-kicker {
        color: #93C5FD;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .hero-title {
        color: #FFFFFF;
        font-size: 2rem;
        line-height: 1.15;
        font-weight: 750;
        margin: 0;
    }
    .hero-copy {
        color: #D6E4FF;
        font-size: 1rem;
        margin-top: 10px;
        margin-bottom: 0;
    }

    /* ---------- SECTIONS & CARDS ---------- */
    .section-heading {
        color: #18263D;
        font-size: 1.12rem;
        font-weight: 700;
        margin: 8px 0 2px 0;
        padding-left: 10px;
        border-left: 4px solid #2563EB;
    }
    .section-subtitle {
        color: #5F6F89;
        font-size: 0.86rem;
        margin-bottom: 12px;
        padding-left: 14px;
    }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E6EBF2;
        border-top: 4px solid #3B82F6;
        border-radius: 14px;
        padding: 17px 18px;
        box-shadow: 0 6px 18px rgba(23, 42, 69, 0.08);
    }
    [data-testid="stMetricLabel"] {
        color: #65748B;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: #172B4D;
        font-weight: 750;
    }
    div[data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border: 1px solid #E7ECF3;
        border-radius: 14px;
        padding: 8px;
        box-shadow: 0 6px 18px rgba(23, 42, 69, 0.06);
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid #E7ECF3;
        border-radius: 12px;
    }
    .insight-card {
        background: #FFFFFF;
        border: 1px solid #E6EBF2;
        border-left: 4px solid #3478F6;
        border-radius: 12px;
        padding: 15px 17px;
        min-height: 94px;
        box-shadow: 0 6px 18px rgba(23, 42, 69, 0.06);
    }
    .insight-label {
        color: #748198;
        font-size: 0.78rem;
        font-weight: 650;
        text-transform: uppercase;
        letter-spacing: .04em;
    }
    .insight-value {
        color: #172B4D;
        font-size: 1.12rem;
        font-weight: 750;
        margin-top: 5px;
    }
    </style>
"""

CSS_KPI = """
<style>
    div[data-testid="stColumn"]:nth-of-type(1) [data-testid="stMetric"] { border-top-color: #3B82F6; }
    div[data-testid="stColumn"]:nth-of-type(2) [data-testid="stMetric"] { border-top-color: #EF4444; }
    div[data-testid="stColumn"]:nth-of-type(3) [data-testid="stMetric"] { border-top-color: #8B5CF6; }
    div[data-testid="stColumn"]:nth-of-type(4) [data-testid="stMetric"] { border-top-color: #10B981; }
    </style>
"""


def apply_theme() -> None:
    st.markdown(CSS_MAIN, unsafe_allow_html=True)
    st.markdown(CSS_KPI, unsafe_allow_html=True)

    user_display = (
        st.session_state.get("authenticated_name")
        or st.session_state.get("authenticated_user")
        or "User"
    )
    initial = html.escape(user_display.strip()[:1].upper() or "U")
    safe_user = html.escape(user_display)

    with st.sidebar:
        st.markdown(
            """
            <div class="sb-brand">
                <div class="sb-logo">🚦</div>
                <div>
                    <div class="sb-title">Bangalore Traffic<br>Intelligence</div>
                    <div class="sb-sub">Smarter Traffic. Safer Bengaluru.</div>
                </div>
            </div>
            <div class="sb-lights">
                <span style="background:#EF4444;"></span>
                <span style="background:#F59E0B;"></span>
                <span style="background:#22C55E;"></span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class="sb-user">
                <div class="sb-avatar">{initial}</div>
                <div>
                    <div class="sb-user-name">{safe_user}</div>
                    <div class="sb-user-role">● Signed in</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Log out", width="stretch", key="sidebar_logout"):
            logout()
            st.rerun()


def page_header(title: str, caption: str = "", icon: str = "") -> None:
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-kicker">Bangalore Traffic Intelligence</div>
            <div class="hero-title">{html.escape(icon)} {html.escape(title)}</div>
            <p class="hero-copy">{html.escape(caption)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# -------------------------------------------------------------------
# MAP HELPERS: approximate centre points of Bangalore localities
# (add your own areas here if some are shown as "not mapped")
# -------------------------------------------------------------------
BANGALORE_CENTER = {"lat": 12.9716, "lon": 77.5946}

AREA_COORDS = {
    "indiranagar": (12.9784, 77.6408), "koramangala": (12.9352, 77.6245),
    "whitefield": (12.9698, 77.7500), "electroniccity": (12.8452, 77.6602),
    "jayanagar": (12.9308, 77.5838), "jpnagar": (12.9063, 77.5857),
    "malleshwaram": (13.0035, 77.5647), "rajajinagar": (12.9910, 77.5521),
    "hebbal": (13.0358, 77.5970), "yeshwanthpur": (13.0285, 77.5409),
    "yeshwantpur": (13.0285, 77.5409), "marathahalli": (12.9591, 77.6974),
    "hsrlayout": (12.9116, 77.6474), "hsr": (12.9116, 77.6474),
    "btmlayout": (12.9166, 77.6101), "btm": (12.9166, 77.6101),
    "banashankari": (12.9255, 77.5468), "bellandur": (12.9304, 77.6784),
    "sarjapurroad": (12.9100, 77.6870), "sarjapur": (12.9100, 77.6870),
    "mgroad": (12.9757, 77.6070), "majestic": (12.9767, 77.5713),
    "krmarket": (12.9648, 77.5772), "silkboard": (12.9177, 77.6228),
    "domlur": (12.9610, 77.6387), "ulsoor": (12.9810, 77.6200),
    "halasuru": (12.9830, 77.6260), "shivajinagar": (12.9857, 77.6057),
    "basavanagudi": (12.9422, 77.5736), "vijayanagar": (12.9719, 77.5300),
    "kengeri": (12.9078, 77.4830), "yelahanka": (13.1007, 77.5963),
    "hennur": (13.0358, 77.6400), "krpuram": (13.0075, 77.6960),
    "mahadevapura": (12.9910, 77.6960), "peenya": (13.0290, 77.5200),
    "banaswadi": (13.0130, 77.6500), "rtnagar": (13.0210, 77.5950),
    "sadashivanagar": (13.0070, 77.5800), "richmondtown": (12.9650, 77.6000),
    "frazertown": (13.0000, 77.6140), "coxtown": (12.9930, 77.6170),
    "ejipura": (12.9420, 77.6270), "madiwala": (12.9226, 77.6174),
    "bommanahalli": (12.9082, 77.6240), "kalyannagar": (13.0250, 77.6400),
    "jalahalli": (13.0430, 77.5400), "nagarbhavi": (12.9600, 77.5130),
    "rajarajeshwarinagar": (12.9270, 77.5190), "rrnagar": (12.9270, 77.5190),
    "brookefield": (12.9660, 77.7140), "kadugodi": (12.9990, 77.7600),
    "hoodi": (12.9900, 77.7160), "bannerghattaroad": (12.8900, 77.5970),
    "kanakapuraroad": (12.8800, 77.5600), "sanjaynagar": (13.0350, 77.5700),
    "vasanthnagar": (12.9890, 77.5900), "lalbagh": (12.9507, 77.5848),
    "cubbonpark": (12.9763, 77.5929), "wilsongarden": (12.9500, 77.5960),
    "shanthinagar": (12.9570, 77.5970), "varthur": (12.9380, 77.7410),
    "hosurroad": (12.9000, 77.6300), "bangalorecentral": (12.9716, 77.5946),
}


def _norm_area(name) -> str:
    return "".join(ch for ch in str(name).lower() if ch.isalnum())


def _find_col(df: pd.DataFrame, options: tuple):
    lowered = {c.lower(): c for c in df.columns}
    for opt in options:
        if opt in lowered:
            return lowered[opt]
    return None


MAP_STYLES = {
    "Street map": "open-street-map",
    "Light": "carto-positron",
    "Dark": "carto-darkmatter",
    "Satellite": "satellite",
}
DARK_BASES = ("Dark", "Satellite")
SATELLITE_TILES = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
)


def _map_figure(data: pd.DataFrame, value_col: str, label: str, mode: str,
                base: str = "Street map", show_labels: bool = True):
    """Bubble map or heat map on a free base map (no API token needed)."""
    hover = {"lat": False, "lon": False, value_col: ":,.0f"}
    if "road" in data.columns and "area" in data.columns:
        hover["area"] = True
    common = dict(lat="lat", lon="lon", hover_name="place", hover_data=hover,
                  zoom=10.4, center=BANGALORE_CENTER, height=700)
    use_new = hasattr(px, "scatter_map")
    with_text = show_labels and mode != "Heatmap" and "label" in data.columns

    if mode == "Heatmap":
        fn = px.density_map if use_new else px.density_mapbox
        fig = fn(data, z=value_col, radius=50, color_continuous_scale="YlOrRd", **common)
    else:
        fn = px.scatter_map if use_new else px.scatter_mapbox
        extra = {"text": "label"} if with_text else {}
        fig = fn(data, size=value_col, color=value_col, size_max=44,
                 color_continuous_scale="YlOrRd", **extra, **common)
        fig.update_traces(marker=dict(opacity=0.85))
        if with_text:
            fig.update_traces(
                textposition="top center",
                textfont=dict(size=12, color="#FFFFFF" if base in DARK_BASES else "#0F172A"),
            )

    key = "map" if use_new else "mapbox"
    layout = {f"{key}_style": "white-bg" if base == "Satellite" else MAP_STYLES.get(base, "open-street-map")}
    if base == "Satellite":
        layout[f"{key}_layers"] = [dict(
            below="traces", sourcetype="raster", source=[SATELLITE_TILES],
            sourceattribution="Esri, Maxar, Earthstar Geographics",
        )]
    fig.update_layout(**layout)
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0),
                      coloraxis_colorbar=dict(title=label))
    return fig


def _deck_3d(data: pd.DataFrame, value_col: str, label: str):
    """3D columns: taller and redder = more accidents."""
    import pydeck as pdk

    d = data[["place", "lat", "lon", value_col]].copy()
    d["value"] = d[value_col].astype(int)
    top = float(d["value"].max()) or 1.0
    t = d["value"] / top
    d["elev"] = t * 4500
    d["color"] = [[255, int(215 - 185 * x), 40, 220] for x in t]
    layer = pdk.Layer(
        "ColumnLayer", data=d, get_position="[lon, lat]", get_elevation="elev",
        get_fill_color="color", radius=380, extruded=True, pickable=True, auto_highlight=True,
    )
    view = pdk.ViewState(latitude=BANGALORE_CENTER["lat"], longitude=BANGALORE_CENTER["lon"],
                         zoom=10.4, pitch=55, bearing=15)
    tooltip = {
        "html": "<b>{place}</b><br/>" + label + ": {value}",
        "style": {"backgroundColor": "#0F172A", "color": "white"},
    }
    return pdk.Deck(layers=[layer], initial_view_state=view,
                    map_provider="carto", map_style="dark", tooltip=tooltip)


# -------------------------------------------------------------------
# PAGES
# -------------------------------------------------------------------
def page_home() -> None:
    """Home: filters, KPIs, charts and quick insights"""
    # -------------------------------------------------------------------
    # HEADER (no image, full width)
    # -------------------------------------------------------------------
    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">Urban mobility • Safety intelligence</div>
            <div class="hero-title">Bangalore Traffic Intelligence</div>
            <p class="hero-copy">
                Explore traffic conditions, understand accident patterns and uncover
                data-led insights across Bangalore.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # -------------------------------------------------------------------
    # MAIN DASHBOARD
    # -------------------------------------------------------------------
    try:
        df = get_clean_data().copy()
        if df.empty:
            st.warning("The selected dataset is empty. Upload a dataset from Data Management.")
            st.stop()

        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)

        # ----------------------------------------------------------------
        # FILTERS
        # ----------------------------------------------------------------
        st.markdown('<div class="section-heading">Explore the dataset</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-subtitle">Filters update the summary cards and charts below.</div>',
            unsafe_allow_html=True,
        )

        def reset_home_filters():
            for filter_key in ("home_date_range", "home_areas", "home_causes"):
                st.session_state.pop(filter_key, None)

        filter_cols = st.columns([1.15, 1.15, 1.15, 0.65])
        filtered = df.copy()

        if "date" in df.columns and df["date"].notna().any():
            min_date = df["date"].min().date()
            max_date = df["date"].max().date()
            with filter_cols[0]:
                selected_dates = st.date_input(
                    "Date range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    key="home_date_range",
                )
            if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
                start_date, end_date = selected_dates
                filtered = filtered[
                    filtered["date"].dt.date.between(start_date, end_date)
                ]
            elif isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 1:
                filtered = filtered[filtered["date"].dt.date == selected_dates[0]]

        if "area" in df.columns:
            area_options = sorted(df["area"].dropna().astype(str).unique().tolist())
            with filter_cols[1]:
                selected_areas = st.multiselect(
                    "Area",
                    options=area_options,
                    default=area_options,
                    key="home_areas",
                    placeholder="Choose areas",
                )
            # FIX: an empty selection now means "no data", not "all data"
            filtered = filtered[filtered["area"].astype(str).isin(selected_areas)]

        if "primary_cause" in df.columns:
            cause_options = sorted(
                df.loc[df["primary_cause"].notna(), "primary_cause"].astype(str).unique().tolist()
            )
            with filter_cols[2]:
                selected_causes = st.multiselect(
                    "Primary cause",
                    options=cause_options,
                    default=cause_options,
                    key="home_causes",
                    placeholder="Choose causes",
                )
            # FIX: an empty selection now means "no data", not "all data"
            filtered = filtered[filtered["primary_cause"].astype(str).isin(selected_causes)]

        with filter_cols[3]:
            st.write("")
            st.write("")
            st.button(
                "Reset filters",
                width="stretch",
                on_click=reset_home_filters,
            )

        if filtered.empty:
            st.info("No records match these filters. Adjust the selections to view results.")
            st.stop()

        # ----------------------------------------------------------------
        # KPI SUMMARY
        # ----------------------------------------------------------------
        total_records = len(filtered)
        total_accidents = int(filtered["accident_count"].sum()) if "accident_count" in filtered else 0
        fatalities = int(filtered["fatalities"].sum()) if "fatalities" in filtered else 0
        areas_count = int(filtered["area"].nunique()) if "area" in filtered else 0
        accident_rows = int((filtered["accident_count"] > 0).sum()) if "accident_count" in filtered else 0

        st.markdown('<div class="section-heading">At a glance</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-subtitle">Key indicators for the currently selected data.</div>',
            unsafe_allow_html=True,
        )
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Dataset records", f"{total_records:,}")
        k2.metric("Accidents recorded", f"{total_accidents:,}")
        k3.metric("Fatalities", f"{fatalities:,}")
        k4.metric("Areas covered", f"{areas_count:,}")

        coverage = ""
        if "date" in filtered.columns and filtered["date"].notna().any():
            coverage = (
                f"**Date coverage:** {filtered['date'].min():%d %b %Y} – "
                f"{filtered['date'].max():%d %b %Y}"
            )
        st.caption(
            f"{coverage}  •  {accident_rows:,} records contain one or more accidents "
            f"({(accident_rows / total_records * 100):.1f}% of filtered records)."
            if total_records else coverage
        )

        st.divider()

        # ----------------------------------------------------------------
        # CHARTS
        # ----------------------------------------------------------------
        st.markdown('<div class="section-heading">Accident patterns</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-subtitle">Compare locations, causes and changes over time.</div>',
            unsafe_allow_html=True,
        )

        chart_left, chart_right = st.columns(2)

        with chart_left:
            if {"area", "accident_count"}.issubset(filtered.columns):
                area_data = (
                    filtered.groupby("area", dropna=False)["accident_count"]
                    .sum()
                    .sort_values(ascending=False)
                    .head(10)
                    .reset_index()
                )
                area_data["area"] = area_data["area"].fillna("Unknown").astype(str)
                fig_area = px.bar(
                    area_data.sort_values("accident_count"),
                    x="accident_count",
                    y="area",
                    orientation="h",
                    title="Top 10 areas by accident count",
                    labels={"accident_count": "Accidents", "area": "Area"},
                    color="accident_count",
                    color_continuous_scale=["#C7D9F7", "#2563EB"],
                )
                fig_area.update_layout(
                    template="plotly_white",
                    height=370,
                    margin=dict(l=10, r=10, t=55, b=15),
                    coloraxis_showscale=False,
                    xaxis=dict(showgrid=True, gridcolor="#EDF1F6", zeroline=False),
                    yaxis=dict(title=None),
                    title_font=dict(size=16, color="#1B2B45"),
                )
                st.plotly_chart(fig_area, width="stretch")
            else:
                st.info("Area-wise chart requires `area` and `accident_count` columns.")

        with chart_right:
            if {"date", "accident_count"}.issubset(filtered.columns):
                trend_data = (
                    filtered.dropna(subset=["date"])
                    .groupby("date", as_index=False)["accident_count"]
                    .sum()
                    .sort_values("date")
                )
                if not trend_data.empty:
                    fig_trend = px.line(
                        trend_data,
                        x="date",
                        y="accident_count",
                        title="Accident trend over time",
                        labels={"date": "Date", "accident_count": "Accidents"},
                        markers=False,
                    )
                    fig_trend.update_traces(line=dict(color="#2563EB", width=3))
                    fig_trend.update_layout(
                        template="plotly_white",
                        height=370,
                        margin=dict(l=10, r=10, t=55, b=15),
                        xaxis=dict(showgrid=False, title=None),
                        yaxis=dict(showgrid=True, gridcolor="#EDF1F6", zeroline=False),
                        title_font=dict(size=16, color="#1B2B45"),
                    )
                    st.plotly_chart(fig_trend, width="stretch")
                else:
                    st.info("No valid dates are available for the trend chart.")
            else:
                st.info("Trend chart requires `date` and `accident_count` columns.")

        second_left, second_right = st.columns(2)

        with second_left:
            if {"primary_cause", "accident_count"}.issubset(filtered.columns):
                cause_data = (
                    filtered[filtered["accident_count"] > 0]
                    .groupby("primary_cause")["accident_count"]
                    .sum()
                    .sort_values(ascending=False)
                    .head(8)
                    .reset_index()
                )
                if not cause_data.empty:
                    fig_cause = px.bar(
                        cause_data.sort_values("accident_count"),
                        x="accident_count",
                        y="primary_cause",
                        orientation="h",
                        title="Leading accident causes",
                        labels={"accident_count": "Accidents", "primary_cause": "Cause"},
                        color_discrete_sequence=["#0F9D8A"],
                    )
                    fig_cause.update_layout(
                        template="plotly_white",
                        height=340,
                        margin=dict(l=10, r=10, t=55, b=15),
                        xaxis=dict(showgrid=True, gridcolor="#EDF1F6", title=None),
                        yaxis=dict(title=None),
                        title_font=dict(size=16, color="#1B2B45"),
                    )
                    st.plotly_chart(fig_cause, width="stretch")
                else:
                    st.info("No accident causes found for the selected filters.")
            else:
                st.info("Cause chart requires `primary_cause` and `accident_count` columns.")

        with second_right:
            if {"accident_hour", "accident_count"}.issubset(filtered.columns):
                hour_data = filtered.dropna(subset=["accident_hour"]).copy()
                if not hour_data.empty:
                    hour_data["accident_hour"] = pd.to_numeric(
                        hour_data["accident_hour"], errors="coerce"
                    )
                    hour_data = (
                        hour_data.dropna(subset=["accident_hour"])
                        .groupby("accident_hour", as_index=False)["accident_count"]
                        .sum()
                        .sort_values("accident_hour")
                    )
                    if not hour_data.empty:
                        hour_data["hour_label"] = (
                            hour_data["accident_hour"].astype(int).astype(str).str.zfill(2) + ":00"
                        )
                        fig_hour = px.bar(
                            hour_data,
                            x="hour_label",
                            y="accident_count",
                            title="Accidents by reported hour",
                            labels={"hour_label": "Hour", "accident_count": "Accidents"},
                            color_discrete_sequence=["#E59B35"],
                        )
                        fig_hour.update_layout(
                            template="plotly_white",
                            height=340,
                            margin=dict(l=10, r=10, t=55, b=15),
                            xaxis=dict(showgrid=False, title=None),
                            yaxis=dict(showgrid=True, gridcolor="#EDF1F6", title=None),
                            title_font=dict(size=16, color="#1B2B45"),
                        )
                        st.plotly_chart(fig_hour, width="stretch")
                    else:
                        st.info("No valid accident-hour values are available.")
                else:
                    st.info("No reported accident-hour values for the selected filters.")
            else:
                st.info("Hourly chart requires `accident_hour` and `accident_count` columns.")

        # ----------------------------------------------------------------
        # DATA-LED HIGHLIGHTS
        # ----------------------------------------------------------------
        st.divider()
        st.markdown('<div class="section-heading">Quick insights</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-subtitle">A few useful observations from the filtered records.</div>',
            unsafe_allow_html=True,
        )

        insight_cols = st.columns(3)
        if {"area", "accident_count"}.issubset(filtered.columns):
            area_totals = filtered.groupby("area")["accident_count"].sum()
            highest_area = str(area_totals.idxmax()) if not area_totals.empty else "N/A"
            highest_area_total = int(area_totals.max()) if not area_totals.empty else 0
        else:
            highest_area, highest_area_total = "N/A", 0

        if {"primary_cause", "accident_count"}.issubset(filtered.columns):
            cause_totals = (
                filtered[filtered["accident_count"] > 0]
                .groupby("primary_cause")["accident_count"].sum()
            )
            leading_cause = str(cause_totals.idxmax()) if not cause_totals.empty else "N/A"
        else:
            leading_cause = "N/A"

        if {"accident_hour", "accident_count"}.issubset(filtered.columns):
            hour_insight = filtered[["accident_hour", "accident_count"]].copy()
            hour_insight["accident_hour"] = pd.to_numeric(
                hour_insight["accident_hour"], errors="coerce"
            )
            hour_insight = hour_insight.dropna(subset=["accident_hour"])
            hour_totals = hour_insight.groupby("accident_hour")["accident_count"].sum()
            peak_hour = f"{int(hour_totals.idxmax()):02d}:00" if not hour_totals.empty else "N/A"
        else:
            peak_hour = "N/A"

        # FIX: escape values before putting them into HTML
        safe_area = html.escape(highest_area)
        safe_cause = html.escape(leading_cause)
        safe_hour = html.escape(peak_hour)

        with insight_cols[0]:
            st.markdown(
                f'<div class="insight-card"><div class="insight-label">Highest accident area</div>'
                f'<div class="insight-value">{safe_area}</div>'
                f'<div style="color:#7B8798;font-size:.82rem">{highest_area_total:,} recorded accidents</div></div>',
                unsafe_allow_html=True,
            )
        with insight_cols[1]:
            st.markdown(
                f'<div class="insight-card"><div class="insight-label">Leading recorded cause</div>'
                f'<div class="insight-value">{safe_cause}</div></div>',
                unsafe_allow_html=True,
            )
        with insight_cols[2]:
            st.markdown(
                f'<div class="insight-card"><div class="insight-label">Peak reported hour</div>'
                f'<div class="insight-value">{safe_hour}</div></div>',
                unsafe_allow_html=True,
            )

        # ----------------------------------------------------------------
        # OPTIONAL RECORD PREVIEW + DOWNLOAD
        # ----------------------------------------------------------------
        with st.expander("View filtered records", expanded=False):
            st.caption(f"Showing {len(filtered):,} rows from the current filter selection.")
            st.dataframe(filtered, width="stretch", hide_index=True, height=340)
            csv_bytes = filtered.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download filtered data (CSV)",
                data=csv_bytes,
                file_name="bangalore_traffic_filtered.csv",
                mime="text/csv",
                width="content",
            )

        st.caption(
            "Note: This homepage summarizes the selected dataset. Accident counts are dataset totals, "
            "not exposure-adjusted risk rates or causal estimates."
        )

    except Exception as e:
        st.error(f"Unable to load the dataset: {e}")
        st.caption(
            "Confirm that data/bangalore_traffic_master.csv exists, or upload a dataset "
            "from the Data Management page. Existing project pages and analytics are unchanged."
        )


def page_dashboard() -> None:
    """Executive dashboard"""
    page_header("Executive Dashboard", "A high-level view of traffic accidents and their impact.", "📊")

    df = get_clean_data()
    if df.empty:
        st.warning("The dataset is empty.")
        st.stop()

    with st.sidebar:
        st.subheader("Dashboard filters")
        areas = st.multiselect("Area", sorted(df["area"].dropna().unique()), default=[])
        months = st.multiselect("Month", sorted(df["month"].dropna().unique()), default=[])

    view = df.copy()
    if areas: view = view[view["area"].isin(areas)]
    if months: view = view[view["month"].isin(months)]
    k = calculate_kpis(view)

    a,b,c,d = st.columns(4)
    a.metric("Total accidents", f"{k.get('total_accidents',0):,}")
    b.metric("Fatalities", f"{k.get('total_fatalities',0):,}")
    c.metric("Serious injuries", f"{k.get('total_serious_injuries',0):,}")
    d.metric("Accident-record rate", f"{k.get('accident_record_rate',0):.1f}%")
    e,f,g = st.columns(3)
    e.metric("Minor injuries", f"{k.get('total_minor_injuries',0):,}")
    f.metric("Average accidents per record", f"{k.get('average_accidents',0):.2f}")
    g.metric("Highest accident-count area", str(k.get("worst_area","N/A")))

    left,right = st.columns(2)
    with left:
        area = grouped_sum(view, "area").head(10).rename("Accidents").reset_index()
        st.plotly_chart(px.bar(area, x="Accidents", y="area", orientation="h", title="Top 10 areas by accidents", color="Accidents", color_continuous_scale="Reds", template="plotly_white"), width="stretch")
    with right:
        monthly = view.groupby("month", as_index=False)["accident_count"].sum()
        st.plotly_chart(px.line(monthly, x="month", y="accident_count", markers=True, title="Accidents by month number", color_discrete_sequence=["#2563EB"], template="plotly_white"), width="stretch")

    st.subheader("Accident severity")
    sev = view.groupby("accident_severity", as_index=False)["accident_count"].sum().sort_values("accident_count", ascending=False)
    st.plotly_chart(px.bar(sev, x="accident_severity", y="accident_count", color="accident_severity",
                           title="Accident count by recorded severity", template="plotly_white"), width="stretch")
    st.caption("All metrics reflect the currently selected rows. Accident-record rate means the share of records with accident_count > 0.")


def page_data() -> None:
    """Data management"""
    page_header("Data Management", "Inspect the current source or upload a replacement dataset for this session.", "📁")

    source = get_data()
    st.success(f"Current source: {st.session_state.get('traffic_source_name','Dataset')}")
    c1,c2,c3 = st.columns(3)
    c1.metric("Rows", f"{len(source):,}")
    c2.metric("Columns", f"{len(source.columns):,}")
    c3.metric("Exact duplicate rows", f"{source.duplicated().sum():,}")

    upload = st.file_uploader("Upload CSV or Excel dataset", type=["csv","xlsx","xls"])
    if upload is not None:
        try:
            candidate = read_uploaded_file(upload)
            st.write("Preview of uploaded data")
            st.dataframe(candidate.head(10), width="stretch")
            if st.button("Use this dataset for this session", type="primary"):
                set_source_data(candidate, upload.name)
                st.success("Dataset loaded and cleaned copy refreshed.")
                st.rerun()
        except Exception as exc:
            st.error(f"Could not read uploaded file: {exc}")

    st.subheader("Current dataset preview")
    st.dataframe(source.head(20), width="stretch")
    st.subheader("Column types")
    types = pd.DataFrame({"Column": source.columns, "Data type": source.dtypes.astype(str).values,
                          "Missing values": source.isna().sum().values})
    st.dataframe(types, width="stretch", hide_index=True)


def page_preprocessing() -> None:
    """Preprocessing"""
    page_header("Data Preprocessing", "Review the transformation rules and compare source data with the standardized copy.", "🧹")

    raw = get_data()
    clean = get_clean_data()
    st.subheader("Preprocessing rules")
    st.markdown("""
    - Parse `date` as a date field.
    - Standardize known `zone_type` labels using the supplied mapping.
    - Standardize known `primary_cause` labels using the supplied mapping.
    - Convert `roadwork_active` values Yes/No to 1/0.
    - Preserve missing `accident_hour` values rather than treating them as midnight.
    - Preserve categories not included in the mappings; do not guess their meaning.
    """)

    a,b,c = st.columns(3)
    a.metric("Source rows", f"{len(raw):,}")
    b.metric("Source duplicates", f"{raw.duplicated().sum():,}")
    c.metric("Clean-copy duplicates", f"{clean.duplicated().sum():,}")

    st.subheader("Missing-value comparison")
    missing = pd.DataFrame({"Column": raw.columns,
                            "Before": raw.isna().sum().values,
                            "After": clean.isna().sum().values})
    missing = missing[(missing["Before"] > 0) | (missing["After"] > 0)]
    st.dataframe(missing, width="stretch", hide_index=True)
    st.subheader("Before and after preview")
    tab1,tab2 = st.tabs(["Original data","Cleaned data"])
    with tab1: st.dataframe(raw.head(15), width="stretch")
    with tab2: st.dataframe(clean.head(15), width="stretch")

    csv = clean.to_csv(index=False).encode("utf-8")
    st.download_button("Download cleaned CSV", csv, "Bangalore_traffic_cleaned.csv", "text/csv")


def page_analysis() -> None:
    """Traffic analysis"""
    page_header("Traffic Analysis", "Explore grouped results using the same dimensions as the original Python analysis.", "🔎")

    df = get_clean_data()
    required = ["area","typical_peak_hour","weather_condition","accident_severity","avg_speed_kmph","road_type"]
    missing = [c for c in required if c not in df]
    if missing:
        st.error("Missing columns: " + ", ".join(missing))
        st.stop()

    sections = [
        ("Area-wise accident count","area","accident_count"),
        ("Peak-hour accident count","typical_peak_hour","accident_count"),
        ("Weather-wise accident count","weather_condition","accident_count"),
        ("Road-type accident count","road_type","accident_count"),
    ]
    for title, group, value in sections:
        st.subheader(title)
        result = grouped_sum(df, group, value).rename("Total accidents").reset_index()
        st.dataframe(result, width="stretch", hide_index=True)

    st.subheader("Average speed by accident severity")
    speed = df.groupby("accident_severity", as_index=False)["avg_speed_kmph"].mean().round(2)
    st.dataframe(speed, width="stretch", hide_index=True)

    st.subheader("Top roads and areas")
    top = (df.groupby(["area","road"], as_index=False)
           .agg(Total_Accidents=("accident_count","sum"),
                Average_Traffic_Volume=("traffic_volume","mean"),
                Average_Speed=("avg_speed_kmph","mean"))
           .sort_values("Total_Accidents", ascending=False).head(20))
    top[["Average_Traffic_Volume","Average_Speed"]] = top[["Average_Traffic_Volume","Average_Speed"]].round(1)
    st.dataframe(top, width="stretch", hide_index=True)


def page_visuals() -> None:
    """Visual analytics"""
    from modules.charts import (chart_area, chart_monthly_volume, chart_vehicle, chart_causes,
        chart_congestion_zone, chart_weather, chart_correlation, chart_day_hour, chart_hour)
    page_header("Visual Analytics", "Nine interactive visualizations adapted from your original analysis.", "📈")

    df = get_clean_data()
    with st.sidebar:
        st.subheader("Chart filters")
        area_options = sorted(df["area"].dropna().unique()) if "area" in df else []
        selected_areas = st.multiselect("Areas", area_options)
        weather_options = sorted(df["weather_condition"].dropna().unique()) if "weather_condition" in df else []
        selected_weather = st.multiselect("Weather conditions", weather_options)

    view = df.copy()
    if selected_areas: view = view[view["area"].isin(selected_areas)]
    if selected_weather: view = view[view["weather_condition"].isin(selected_weather)]
    charts = [
        ("1. Accident by area", chart_area),
        ("2. Monthly traffic volume", chart_monthly_volume),
        ("3. Accident count by vehicle category", chart_vehicle),
        ("4. Accident count by primary cause", chart_causes),
        ("5. Congestion level by zone type", chart_congestion_zone),
        ("6. Accident count by weather condition", chart_weather),
        ("7. Correlation heatmap", chart_correlation),
        ("8. Accident by day and hour", chart_day_hour),
        ("9. Accident count by hour", chart_hour),
    ]
    for title, func in charts:
        st.subheader(title)
        try:
            st.plotly_chart(func(view), width="stretch")
        except Exception as exc:
            st.warning(f"Could not render this chart for the current dataset: {exc}")


def page_model() -> None:
    """Prediction model"""
    from modules.model import train_linear_regression
    from modules.charts import chart_actual_predicted
    page_header("Linear Regression Model", "Reproduces the original seven-feature Linear Regression baseline and evaluates a holdout set.", "🧠")

    df = get_clean_data()
    st.markdown("**Features:** traffic_volume, avg_speed_kmph, congestion_level_pct, rainfall_mm, visibility_km, roadwork_active, has_signal.")
    test_size = st.slider("Test dataset proportion", min_value=0.10, max_value=0.40, value=0.20, step=0.05)
    seed = st.number_input("Random state", min_value=0, max_value=99999, value=42, step=1)

    if st.button("Train and evaluate model", type="primary"):
        try:
            result = train_linear_regression(df, test_size=float(test_size), random_state=int(seed))
            st.session_state["traffic_model_result"] = result
        except Exception as exc:
            st.error(f"Model could not be trained: {exc}")

    result = st.session_state.get("traffic_model_result")
    if result:
        a,b,c = st.columns(3)
        a.metric("R² score", f"{result['r2']:.3f}")
        b.metric("RMSE", f"{result['rmse']:.3f}")
        c.metric("Rows used", f"{result['rows_used']:,}")
        st.caption(f"Rows excluded due to missing/non-numeric model values: {result['rows_dropped']:,}")
        st.subheader("Model coefficients")
        coef = result["coefficients"].reset_index()
        coef.columns = ["Feature","Coefficient"]
        st.dataframe(coef, width="stretch", hide_index=True)
        st.write(f"Intercept: **{result['intercept']:.4f}**")
        st.plotly_chart(chart_actual_predicted(result["actual"], result["predicted"]), width="stretch")
        pred_df = pd.DataFrame({"Actual": result["actual"].values, "Predicted": result["predicted"]})
        st.download_button("Download test predictions", pred_df.to_csv(index=False).encode("utf-8"),
                           "traffic_model_predictions.csv", "text/csv")
        st.warning("This is a baseline statistical model. R² and RMSE describe performance on this random holdout split; they do not establish causation or guarantee future accuracy.")
    else:
        st.info("Select the test proportion and click **Train and evaluate model**.")


def page_sql() -> None:
    """SQL analytics"""
    from database import fetch_query, get_table_name
    page_header("SQL Analytics", "Runs read-only SELECT queries against your existing MySQL table.", "🗄️")

    try:
        table = get_table_name()
    except Exception as exc:
        st.error(str(exc))
        st.stop()

    queries = {
    "Q1 · Record count and date range": f"""
    SELECT COUNT(*) AS Total_Records, MIN(date) AS First_date, MAX(date) AS Last_date
    FROM {table};""",
    "Q2 · Top 3 areas by accidents and fatalities": f"""
    SELECT area, SUM(accident_count) AS Total_Accident, SUM(fatalities) AS Total_Fatalities
    FROM {table} GROUP BY area ORDER BY Total_Accident DESC LIMIT 3;""",
    "Q3 · Top 5 accident-prone area/road combinations": f"""
    SELECT area, road, SUM(accident_count) AS Total_Accident,
    ROUND(AVG(traffic_volume),0) AS Avg_Traffic_Volume,
    ROUND(AVG(avg_speed_kmph),1) AS Avg_Speed_kmph
    FROM {table} GROUP BY area, road ORDER BY Total_Accident DESC LIMIT 5;""",
    "Q4 · Accident counts by hour": f"""
    SELECT accident_hour, SUM(accident_count) AS Total_Accident
    FROM {table} WHERE accident_count > 0
    GROUP BY accident_hour ORDER BY Total_Accident DESC;""",
    "Q5a · Accidents by weekday": f"""
    SELECT day_of_week, SUM(accident_count) AS Total_Accident
    FROM {table} GROUP BY day_of_week ORDER BY Total_Accident DESC;""",
    "Q5b · Accidents by month": f"""
    SELECT month, SUM(accident_count) AS Total_Accident
    FROM {table} GROUP BY month ORDER BY Total_Accident DESC;""",
    "Q6 · Average accidents per recorded row by weather": f"""
    SELECT weather_condition, COUNT(*) AS Records_Recorded,
    AVG(accident_count) AS Average_Accident_Per_Record
    FROM {table} GROUP BY weather_condition
    ORDER BY Average_Accident_Per_Record DESC;""",
    "Q7 · Roadwork status by road": f"""
    SELECT CASE WHEN roadwork_active = 1 OR roadwork_active = 'Yes'
    THEN 'Roadwork Active' ELSE 'No Roadwork' END AS Roadwork_Status,
    road, ROUND(AVG(congestion_level_pct),2) AS avg_congestion,
    ROUND(AVG(accident_count),2) AS avg_accident_count
    FROM {table} GROUP BY road, Roadwork_Status
    ORDER BY road, Roadwork_Status DESC;""",
    "Q8a · Main accident causes": f"""
    SELECT primary_cause, SUM(accident_count) AS Total_Accident
    FROM {table} WHERE accident_count > 0
    GROUP BY primary_cause ORDER BY Total_Accident DESC;""",
    "Q8b · Vehicle categories involved": f"""
    SELECT vehicle_category, SUM(accident_count) AS Total_Accident
    FROM {table} WHERE accident_count > 0
    GROUP BY vehicle_category ORDER BY Total_Accident DESC;""",
    "Q9a · Accident severity split": f"""
    SELECT accident_severity, SUM(accident_count) AS Total_Accident
    FROM {table} WHERE accident_count > 0
    GROUP BY accident_severity ORDER BY Total_Accident DESC;""",
    "Q9b · Serious injuries and fatalities by area/weather": f"""
    SELECT area, weather_condition, SUM(serious_injuries + fatalities) AS Serious_and_Fatal
    FROM {table} GROUP BY area, weather_condition
    ORDER BY Serious_and_Fatal DESC;""",
    "Q10 · High-traffic roads with most accidents": f"""
    SELECT road, ROUND(AVG(traffic_volume),0) AS avg_traffic_volume,
    SUM(accident_count) AS total_accidents
    FROM {table}
    GROUP BY road
    HAVING AVG(traffic_volume) > (SELECT AVG(traffic_volume) FROM {table})
    ORDER BY total_accidents DESC LIMIT 5;"""
    }

    selected = st.selectbox("Select an analytical question", list(queries.keys()))
    with st.expander("View SQL query"):
        st.code(queries[selected], language="sql")

    if st.button("Run selected query", type="primary"):
        try:
            rows = fetch_query(queries[selected])
            result = pd.DataFrame(rows)
            st.session_state["last_sql_result"] = result
            st.session_state["last_sql_name"] = selected
            st.success(f"Query completed. Rows returned: {len(result):,}")
        except Exception as exc:
            st.error(f"MySQL query failed: {exc}")
            st.info("Check .streamlit/secrets.toml, MySQL server status, table name, and whether the existing table has the expected columns.")

    if "last_sql_result" in st.session_state and st.session_state.get("last_sql_name") == selected:
        result = st.session_state["last_sql_result"]
        st.subheader("Query result")
        st.dataframe(result, width="stretch", hide_index=True)
        st.download_button("Download query result as CSV", result.to_csv(index=False).encode("utf-8"),
                           "sql_analytics_result.csv", "text/csv")


def page_reports() -> None:
    """Reports and downloads"""
    page_header("Reports & Downloads", "Export the cleaned dataset and a KPI summary for further reporting.", "📄")

    df = get_clean_data()
    k = calculate_kpis(df)

    st.subheader("Cleaned dataset")
    st.write(f"{len(df):,} rows × {len(df.columns):,} columns")
    st.download_button("Download cleaned dataset (CSV)", df.to_csv(index=False).encode("utf-8"),
                       "Bangalore_traffic_cleaned.csv", "text/csv", type="primary")

    st.subheader("KPI summary")
    summary = pd.DataFrame([
        ("Total records", k.get("total_records")),
        ("Total accidents", k.get("total_accidents")),
        ("Average accidents per record", k.get("average_accidents")),
        ("Accident-record rate (%)", k.get("accident_record_rate")),
        ("Total fatalities", k.get("total_fatalities")),
        ("Fatalities / accidents (%)", k.get("fatalities_rate")),
        ("Total serious injuries", k.get("total_serious_injuries")),
        ("Serious injuries / accidents (%)", k.get("serious_injuries_rate")),
        ("Total minor injuries", k.get("total_minor_injuries")),
        ("Minor injuries / accidents (%)", k.get("minor_injuries_rate")),
        ("Highest accident-count area", k.get("worst_area")),
    ], columns=["Metric","Value"])
    st.dataframe(summary, width="stretch", hide_index=True)
    st.download_button("Download KPI summary (CSV)", summary.to_csv(index=False).encode("utf-8"),
                       "Bangalore_traffic_KPI_summary.csv", "text/csv")


def page_map() -> None:
    """Bangalore map of accident hotspots"""
    page_header("Bangalore Accident Map", "See where accidents are concentrated across the city.", "🗺️")

    df = get_clean_data()
    if df.empty or "area" not in df.columns:
        st.warning("The dataset is empty or has no `area` column.")
        st.stop()

    metric_options = {
        "Accidents": "accident_count",
        "Fatalities": "fatalities",
        "Serious injuries": "serious_injuries",
        "Minor injuries": "minor_injuries",
    }
    metric_options = {k: v for k, v in metric_options.items() if v in df.columns}
    if not metric_options:
        st.error("No accident, fatality or injury columns found to map.")
        st.stop()

    lat_col = _find_col(df, ("latitude", "lat"))
    lon_col = _find_col(df, ("longitude", "lon", "lng", "long"))
    has_coords = bool(lat_col and lon_col)
    can_split_roads = has_coords and "road" in df.columns

    c1, c2, c3, c4 = st.columns([1.1, 1.2, 1.1, 1.5])
    with c1:
        metric_label = st.selectbox("Show on map", list(metric_options.keys()), key="map_metric")
    with c2:
        if can_split_roads:
            level = st.radio("Detail level", ["Road / junction", "Area"], horizontal=True, key="map_level")
        else:
            level = "Area"
    with c3:
        mode = st.radio("Map style", ["Bubbles", "Heatmap"], horizontal=True, key="map_mode")
    view = df.copy()
    with c4:
        if "weather_condition" in view.columns:
            weather = st.multiselect(
                "Weather (optional)",
                sorted(view["weather_condition"].dropna().astype(str).unique()),
                key="map_weather",
            )
            if weather:
                view = view[view["weather_condition"].astype(str).isin(weather)]

    b1, b2 = st.columns([1.6, 1])
    with b1:
        base = st.radio("Base map", list(MAP_STYLES.keys()), horizontal=True, key="map_base")
    with b2:
        show_labels = st.checkbox("Show place names", value=True, key="map_labels")

    value_col = metric_options[metric_label]
    view = view.assign(area=view["area"].astype(str))

    if has_coords:
        keys = ["area", "road"] if level == "Road / junction" else ["area"]
        if "road" in keys:
            view["road"] = view["road"].astype(str)
        agg = view.groupby(keys, as_index=False).agg(
            **{value_col: (value_col, "sum"), "lat": (lat_col, "mean"), "lon": (lon_col, "mean")}
        )
        agg["place"] = agg["road"] + " (" + agg["area"] + ")" if "road" in keys else agg["area"]
        agg["label"] = agg["road"] if "road" in keys else agg["area"]
        source_note = f"Positions come from the `{lat_col}` / `{lon_col}` columns in your dataset."
    else:
        agg = view.groupby("area", as_index=False)[value_col].sum()
        agg["lat"] = agg["area"].map(lambda a: AREA_COORDS.get(_norm_area(a), (None, None))[0])
        agg["lon"] = agg["area"].map(lambda a: AREA_COORDS.get(_norm_area(a), (None, None))[1])
        agg["place"] = agg["area"]
        agg["label"] = agg["area"]
        source_note = "Area positions are approximate centre points of each locality."

    mapped = agg.dropna(subset=["lat", "lon"])
    unmapped = agg[agg[["lat", "lon"]].isna().any(axis=1)]
    if mapped.empty:
        st.error("None of the places could be put on the map.")
        st.info("Add latitude and longitude columns to your dataset, or add the area names to `AREA_COORDS` in app.py.")
        st.stop()

    total = mapped[value_col].sum()
    top = mapped.sort_values(value_col, ascending=False).iloc[0]
    k1, k2, k3 = st.columns(3)
    k1.metric("Places on map", f"{len(mapped):,}")
    k2.metric(f"Total {metric_label.lower()} (mapped)", f"{int(total):,}")
    k3.metric("Hotspot", str(top["place"]), f"{int(top[value_col]):,} {metric_label.lower()}")

    tab_map, tab_3d = st.tabs(["🗺️ Map", "🏙️ 3D view"])
    with tab_map:
        st.plotly_chart(
            _map_figure(mapped, value_col, metric_label, mode, base, show_labels),
            width="stretch",
        )
        st.caption(source_note + " Bigger and redder = higher count. Scroll to zoom, drag to move.")
    with tab_3d:
        try:
            st.pydeck_chart(_deck_3d(mapped, value_col, metric_label), width="stretch", height=680)
            st.caption("Taller and redder columns = higher count. Hold Ctrl (or right-click) and drag to rotate and tilt.")
        except ImportError:
            st.info("The 3D view needs the `pydeck` package: run `pip install pydeck`.")

    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Top 10 hotspots")
        table = mapped.sort_values(value_col, ascending=False).head(10)[["place", value_col]]
        table.columns = ["Place", metric_label]
        st.dataframe(table, width="stretch", hide_index=True)
    with right:
        if len(unmapped):
            st.subheader("Not on the map")
            st.warning(f"{len(unmapped)} place(s) have no coordinates yet.")
            st.write(", ".join(sorted(unmapped["place"])))
        else:
            st.success("All places in your data are on the map.")


# -------------------------------------------------------------------
# MAIN: login, theme, navigation
# -------------------------------------------------------------------
require_login()
apply_theme()

navigation = st.navigation(
    [
        st.Page(page_home, title="Home", icon="🏠", default=True),
        st.Page(page_dashboard, title="Dashboard", icon="📊"),
        st.Page(page_data, title="Data Management", icon="📁"),
        st.Page(page_preprocessing, title="Preprocessing", icon="🧹"),
        st.Page(page_analysis, title="Traffic Analysis", icon="🔎"),
        st.Page(page_map, title="Bangalore Map", icon="🗺️"),
        st.Page(page_visuals, title="Visual Analytics", icon="📈"),
        st.Page(page_model, title="Prediction Model", icon="🧠"),
        st.Page(page_sql, title="SQL Analytics", icon="🗄️"),
        st.Page(page_reports, title="Reports", icon="📄"),
    ]
)
navigation.run()
