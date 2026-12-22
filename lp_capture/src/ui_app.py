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
st.title("🎵 LP Capture Dashboard")
st.markdown("Manage, clean, and explore your LP collection.")

# Initialize Database Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Sidebar: Actions & Settings ---
st.sidebar.header("Settings")
advanced_mode = st.sidebar.checkbox("Enable Advanced Mode", value=False)

st.sidebar.markdown("---")
st.sidebar.header("Actions")
action_type = st.sidebar.selectbox("Choose an action", [
    "Initialize Database", 
    "Browse Records", 
    "Scan & Index New Files", 
    "Single File Upload"
])

# High-level routing to modules in src/pages
if action_type == "Initialize Database":
    from src.pages.db_init import render_db_init
    render_db_init()

elif action_type == "Scan & Index New Files":
    from src.pages.batch_index import render_batch_index
    render_batch_index()

elif action_type == "Single File Upload":
    from src.pages.upload_preview import render_upload_preview
    render_upload_preview(advanced_mode)

elif action_type == "Browse Records":
    from src.pages.browse_records import render_browse_records
    render_browse_records()

st.sidebar.markdown("---")
st.sidebar.info("Created for the lp_capture project.")
