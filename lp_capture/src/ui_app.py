import streamlit as st
import pandas as pd
import os
import sys
import numpy as np
import librosa
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO

# Add the package directory to the python path so that 'src' can be imported.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.indexer import Indexer
from src.database import SessionLocal
from src.models import MusicEntry

# Page Config
st.set_page_config(page_title="LP Capture Dashboard", page_icon="🎵", layout="wide")

# --- Home Page Content ---
st.title("🎵 LP Capture Dashboard")
st.markdown("### Welcome to the LP Capture Management System")
st.write("""
This dashboard allows you to:
- **Initialize** the database.
- **Scan & Index** new LP recordings.
- **Browse** and filter your collection.
- **Process** files using advanced DSP parameters.

Use the sidebar to navigate through the different modules.
""")

# Initialize Database Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Sidebar: Settings ---
st.sidebar.header("Settings")
advanced_mode = st.sidebar.checkbox("Enable Advanced Mode", value=False)

st.sidebar.markdown("---\")
st.sidebar.header("Navigation")
st.sidebar.info("Navigate using the sidebar menu provided by Streamlit's multi-page structure.")

st.sidebar.markdown("---\")
st.sidebar.info("Created for the lp_capture project.")
