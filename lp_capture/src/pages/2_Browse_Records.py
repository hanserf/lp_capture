import streamlit as st
import pandas as pd
import os
import sys

# Add the project root to the python path
# Since this file is in src/pages/, we go up two levels to reach the root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from src.database import SessionLocal
from src.models import MusicEntry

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
