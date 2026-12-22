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
action_type = st.sidebar.selectbox("Choose an action", ["Initialize Database", "Browse Records", "Scan & Index New Files", "Single File Upload"])

# --- Action: Initialize Database ---
if action_type == "Initialize Database":
    st.header("⚙️ Initialize Database")
    
    db = SessionLocal()
    is_empty = True
    try:
        records = db.query(MusicEntry).all()
        is_empty = len(records) == 0
    except Exception:
        # If table doesn't exist, it's considered empty/uninitialized
        is_empty = True
    finally:
        db.close()

    if is_empty:
        st.write("The database is currently empty or the tables do not exist.")
        if st.button("Initialize Tables"):
            with st.spinner("Initializing..."):
                from src.database import Base, engine
                Base.metadata.create_all(bind=engine)
                st.success("Database tables initialized successfully!")
                st.rerun()
    else:
        st.success("Database already contains records.")
        st.info("You can use 'Browse Records' to view the data.")

# --- Action: Scan & Index ---
elif action_type == "Scan & Index New Files":
    st.header("📂 Scan & Index New Files")
    st.write("Provide a directory path containing raw LP recordings. The tool will clean them, extract features, and add them to the database.")
    
    source_dir = st.text_input("Source Directory Path", placeholder="/path/to/your/lps")
    dry_run = st.checkbox("Dry Run (No Database Writes)", value=False)
    
    if st.button("Start Indexing"):
        if source_dir:
            if os.path.exists(source_dir):
                with st.spinner(f"Scanning {source_dir}..."):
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

# --- Action: Single File Upload ---
elif action_type == "Single File Upload":
    st.header("🎵 Single File Upload")
    uploaded_file = st.file_uploader("Upload an audio file", type=['wav', 'mp3', 'flac', 'ogg'])

    if uploaded_file:
        # Convert uploaded file to a path-like object for librosa
        # We use a temporary file or a memory buffer. librosa.load works with file-like objects.
        # However, some librosa functions prefer a path. We'll use a temporary file for compatibility.
        with open("temp_upload.wav", "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        file_path = "temp_upload.wav"
        
        # Load audio for visualization
        with st.spinner("Loading audio for preview..."):
            y, sr = librosa.load(file_path)
            
        # --- Layout for Single File ---
        col_plot1, col_plot2 = st.columns(2)
        
        with col_plot1:
            st.subheader("Waveform (Time Series)")
            # Plotly Waveform
            duration = len(y) / sr
            times = np.linspace(0, duration, len(y))
            
            fig_wave = go.Figure()
            fig_wave.add_trace(go.Scatter(x=times, y=y, mode='lines', name='Waveform'))
            fig_wave.update_layout(
                title="Waveform (Click & Drag to Select Region)",
                xaxis_title="Time (s)",
                yaxis_title="Amplitude",
                height=400,
                template="plotly_white",
                dragmode='select'  # Enable selection box/lasso
            )
            
            # Capture selection from the Plotly chart
            selection = st.plotly_chart(fig_wave, on_select="rerun", use_container_width=True)
            
            # Range Selection Logic
            start_time, end_time = 0.0, duration
            selection_active = False

            # Check if there is a selection in the plot
            if selection and "selection" in selection and selection["selection"]:
                selection_data = selection["selection"]
                if isinstance(selection_data, list):
                    # Extract x-coordinates from selected points
                    x_coords = [p["x"] for p in selection_data if isinstance(p, dict) and "x" in p]
                    if x_coords:
                        start_time = min(x_coords)
                        end_time = max(x_coords)
                        selection_active = True
                        st.info(f"Selected range: {start_time:.2f}s - {end_time:.2f}s")
                elif isinstance(selection_data, dict):
                    # Handle case where selection might be a single dict
                    if "x" in selection_data:
                        start_time = selection_data["x"]
                        end_time = selection_data.get("x2", start_time) # adjust based on actual keys
                        selection_active = True
                        st.info(f"Selected range: {start_time:.2f}s - {end_time:.2f}s")
            
            # Fallback to sliders if no selection is active
            if not selection_active:
                st.write("Manual Range Selection:")
                start_time = st.slider("Start Time (s)", 0.0, duration, 0.0, step=0.1)
                end_time = st.slider("End Time (s)", 0.0, duration, duration, step=0.1)
            
            # Ensure the range is valid
            start_time = max(0.0, min(start_time, duration))
            end_time = max(start_time, min(end_time, duration))
            
            start_idx = int(start_time * sr)
            end_idx = int(end_time * sr)
            
            selected_y = y[start_idx:end_idx]
            
        with col_plot2:
            st.subheader("FFT Viewer (Frequency Spectrum)")
            if len(selected_y) > 0:
                # Compute FFT for selected range
                D_selected = np.abs(librosa.stft(selected_y)[0])
                freqs_selected = librosa.fft_frequencies(sr=sr)
                
                fig_fft = go.Figure()
                fig_fft.add_trace(go.Scatter(x=freqs_selected, y=D_selected, mode='lines', name='FFT'))
                fig_fft.update_layout(
                    title=f"Frequency Spectrum ({start_time:.1f}s - {end_time:.1f}s)",
                    xaxis_title="Frequency (Hz)",
                    yaxis_title="Magnitude",
                    height=400,
                    template="plotly_white"
                )
                st.plotly_chart(fig_fft, use_container_width=True)
            else:
                st.warning("No range selected.")

        # --- Advanced Mode Section ---
        if advanced_mode:
            st.divider()
            st.header("🛠️ Advanced DSP Workspace")
            st.info("In Advanced Mode, you can manually tune DSP parameters before full processing.")
            
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("Manual Controls")
                hp_freq = st.slider("High-Pass Frequency (Hz)", 20, 200, 60)
                click_thresh = st.slider("De-Click Threshold", 0.01, 1.0, 0.1)
                
            with c2:
                st.subheader("Processing Options")
                process_type = st.selectbox("Operation", ["Clean Only", "Metadata Only", "Full Pipeline"])
                
            if st.button("Execute Process"):
                with st.spinner("Processing..."):
                    # Logic to call Indexer.process_single_file with custom parameters
                    # Note: We would need to update Indexer to accept these params.
                    # For now, we'll call the standard process_single_file.
                    db = SessionLocal()
                    indexer = Indexer(output_dir=os.path.abspath("./cleaned_lps"))
                    result = indexer.process_single_file(file_path, db)
                    db.close()
                    
                    if result:
                        st.success(f"Successfully processed: {result.file_name}")
                        st.json({
                            "Artist": result.artist,
                            "Album": result.album,
                            "Tempo": result.tempo,
                            "Spectral Centroid": result.spectral_centroid
                        })
                    else:
                        st.error("Processing failed.")
        else:
            st.info("Toggle 'Enable Advanced Mode' in the sidebar to unlock manual DSP controls.")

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
        min_tempo = st.slider("Min Tempo", 0, 200, 0)
        max_tempo = st.slider("Max Tempo", 0, 200, 200)

    if st.button("Refresh / Filter"):
        db = SessionLocal()
        query = db.query(MusicEntry)
        
        if search_query:
            query = query.filter(MusicEntry.artist.contains(search_query) | \
                                  MusicEntry.album.contains(search_query))
            
        # Mood Logic based on context
        if mood_filter == "Melancholic":
            query = query.filter(MusicEntry.tempo < 90, MusicEntry.spectral_centroid < 50000)
        elif mood_filter == "Uplifting":
            query = query.filter(MusicEntry.tempo > 110, MusicEntry.spectral_centroid > 50000)
        elif mood_filter == "High Energy":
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
