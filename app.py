import streamlit as st
import pandas as pd
import csv
import io
from datetime import datetime

from knowledge_base import get_all_rules, get_all_symptoms
from inference_engine import diagnose
from database import init_db, save_diagnosis, get_history
from auth import init_users_db, register_user, login_user


st.set_page_config(
    page_title="AutoDoctor | Smart Car Diagnosis",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()
init_users_db()

APP_URL = "https://autodoctor-aok4rjjg3eefdnqvftnhag.streamlit.app/"
rules = get_all_rules()
symptoms = get_all_symptoms()

# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0b1220;
    --panel: #121f33;
    --panel2: #192b43;
    --border: #263b55;
    --teal: #20c7b5;
    --white: #f4f7fb;
    --muted: #a8b7ca;
}

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif !important;
}

.stApp {
    background: var(--bg);
    color: var(--white);
}

[data-testid="stHeader"] {
    background: rgba(11,18,32,0.95);
}

[data-testid="stSidebar"] {
    background: #101c2e;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: #eaf2fa !important;
    font-family: 'Cairo', sans-serif !important;
}

h1, h2, h3, h4 {
    color: #f7fbff !important;
    font-weight: 800 !important;
}

p, span, label, li, small {
    color: #dce6f2;
}

.stMarkdown, .stCaption {
    color: #dce6f2 !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #192b43, #132238);
    border: 1px solid #2b4561;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(0,0,0,.18);
}

[data-testid="stMetricLabel"] {
    color: #a8bfd3 !important;
}

[data-testid="stMetricValue"] {
    color: #20c7b5 !important;
    font-weight: 800;
}
