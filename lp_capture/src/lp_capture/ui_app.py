import streamlit as st
import pandas as pd
import os
import sys

# Add the 'src' directory to the python path so that 'lp_capture' can be imported.
# Since ui_app.py is in src/lp_capture/, we add the directory one level up (src/).
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from lp_capture.indexer import Indexer
from lp_capture.database import SessionLocal
from lp_capture.models import MusicEntry

# Page Config
st.set_page_config(page_title="LP Capture Dashboard", page_icon="🎵")

st.title("🎵 LP Capture Dashboard")
st.markdown("Manage, clean, and explore your LP collection.")

# Initialize Database Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Sidebar: Actions ---
st.sidebar.header("Actions")
action_type = st.sidebar.selectbox("Choose an action", ["Browse Records", "Scan & Index New Files"])

# --- Action: Scan & Index ---
if action_type == "Scan & Index New Files":
    st.header("📂 Scan & Index New Files")
    st.write("Provide a directory path containing raw LP recordings. The tool will clean them, extract features, and add them to the database.")
    
    source_dir = st.text_input("Source Directory Path", placeholder="/path/to/your/lps")
    dry_run = st.checkbox("Dry Run (No Database Writes)", value=False)
    
    if st.button("Start Indexing"):
        if source_dir:
            if os.path.exists(source_dir):
                with st.spinner(f"Scanning {source_dir}..."):
                    # Note: We need to decide where cleaned files go. 
                    # The Indexer class expects an output_dir.
                    # We'll use a default 'cleaned' folder in the project root.
                    # Since we are running from the package, we'll use a relative path.
                    # For now, we'll use a folder in the current working directory.
                    output_dir = os.path.abspath("./cleaned_lps")
                    
                    indexer = Indexer(output_dir=output_dir, dry_run=dry_run)
                    indexer.scan_and_index(source_dir, dry_run=dry_run)
                    
                    st.success("Indexing complete!")
                else:
                    st.error("Directory path does not exist.")
            else:
                st.warning("Please enter a valid path.")
        else:
            st.warning("Please enter a source directory.")

# --- Action: Browse Records ---
elif action_type == "Browse Records":
    st.header("📋 Collection Records")
    
    # Search Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        search_query = st.text_input("Search Query (Artist/Album)")
    with col2:
        mood_filter = st.selectbox("Mood Filter", ["All", "Melancholic", "Uplifting", "High Energy", "Bright"])
    with col3:
        # Add a slider for tempo if needed
        min_tempo = st.slider("Min Tempo", 0, 200, 0)
        max_tempo = st.slider("Max Tempo", 0, 200, 200)

    if st.button("Refresh / Filter"):
        db = SessionLocal()
        query = db.query(MusicEntry)
        
        if search_query:
            query = query.filter(MusicEntry.artist.contains(search_query) | 
                                  MusicEntry.album.contains(search_query))
            
        # Mood Logic based on context
        if mood_filter == "Melancholic":
            # Low Tempo (< 90 BPM) and Low Brightness (Low Spectral Centroid)
            query = query.filter(MusicEntry.tempo < 90, MusicEntry.spectral_centroid < 50000)
        elif mood_filter == "Uplifting":
            # High Tempo (> 110 BPM) and High Brightness (High Spectral Centroid)
            query = query.filter(MusicEntry.tempo > 110, MusicEntry.spectral_centroid > 50000)
        elif mood_filter == "High Energy":
            # Combined metric of tempo and spectral_centroid
            query = query.filter(MusicEntry.tempo > 120)
        elif mood_filter == "Bright":
            query = query.filter(MusicEntry.spectral_centroid > 60000)
            
        query = query.filter(MusicEntry.tempo.between(min_tempo, max_tempo))
        
        records = query.all()
        db.close()
        
        if records:
            data = []
            for r in records:
                data.append({
                    "Artist": r.artist,
                    "Album": r.album,
                    "Tempo": round(r.tempo, 2),
                    "Centroid": round(r.spectral_centroid, 2),
                    "Genre": r.genre,
                    "File": r.file_name
                })
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No records found matching your criteria.")
            
    else:
        # Show all by default
        db = SessionLocal()
        records = db.query(MusicEntry).all()
        db.close()
        
        if records:
            data = []
            for r in records:
                data.append({
                    "Artist": r.artist,
                    "Album": r.album,
                    "Tempo": round(r.tempo, 2),
                    "Centroid": round(r.spectral_centroid, 2),
                    "Genre": r.genre,
                    "File": r.file_name
                })
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No records in the database yet.")

st.sidebar.markdown("---")
st.sidebar.info("Created for the lp_capture project.")
