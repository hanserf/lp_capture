import streamlit as st
import librosa
import numpy as np
import plotly.graph_objects as go
import os
from src.indexer import Indexer
from src.database import SessionLocal

def render_upload_preview(advanced_mode=False):
    st.header("🎵 Single File Upload")
    uploaded_file = st.file_uploader("Upload an audio file", type=['wav', 'mp3', 'flac', 'ogg'])

    if uploaded_file:
        with open("temp_upload.wav", "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        file_path = "temp_upload.wav"
        
        with st.spinner("Loading audio for preview..."):
            y, sr = librosa.load(file_path)
            
        col_plot1, col_plot2 = st.columns(2)
        
        with col_plot1:
            st.subheader("Waveform (Time Series)")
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
                dragmode='select'
            )
            
            selection = st.plotly_chart(fig_wave, on_select="rerun", use_container_width=True)
            
            start_time, end_time = 0.0, duration
            selection_active = False

            if selection and "selection" in selection and selection["selection"]:
                selection_data = selection["selection"]
                if isinstance(selection_data, list):
                    x_coords = [p["x"] for p in selection_data if isinstance(p, dict) and "x" in p]
                    if x_coords:
                        start_time = min(x_coords)
                        end_time = max(x_coords)
                        selection_active = True
                        st.info(f"Selected range: {start_time:.2f}s - {end_time:.2f}s")
                elif isinstance(selection_data, dict):
                    if "x" in selection_data:
                        start_time = selection_data["x"]
                        end_time = selection_data.get("x2", start_time)
                        selection_active = True
                        st.info(f"Selected range: {start_time:.2f}s - {end_time:.2f}s")
            
            if not selection_active:
                st.write("Manual Range Selection:")
                start_time = st.slider("Start Time (s)", 0.0, duration, 0.0, step=0.1)
                end_time = st.slider("End Time (s)", 0.0, duration, duration, step=0.1)
            
            start_time = max(0.0, min(start_time, duration))
            end_time = max(start_time, min(end_time, duration))
            
            start_idx = int(start_time * sr)
            end_idx = int(end_time * sr)
            
            selected_y = y[start_idx:end_idx]
            
        with col_plot2:
            st.subheader("FFT Viewer (Frequency Spectrum)")
            if len(selected_y) > 0:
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
