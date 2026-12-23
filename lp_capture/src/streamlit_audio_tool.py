import streamlit as st
import numpy as np
import librosa
import soundfile as sf
import plotly.graph_objects as go
from io import BytesIO
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.processing.pipeline import AudioPipeline, AudioSignal
from src.processing.nodes import Normalizer, STFTProcessor
from src.processing.filters import ButterworthLowPass, ButterworthHighPass


# Page Configuration
st.set_page_config(page_title="Audio Processing Tool - Phase 2", page_icon="🎵")

st.title("🎵 Audio Processing Tool")
st.markdown("### Phase 2: Filter Suite & Interactive Visualization")

# --- File Upload ---
uploaded_file = st.file_uploader("Upload an audio file", type=["wav", "mp3", "flac"])

if uploaded_file is not None:
    # Save the uploaded file to a temporary path
    with open("temp_upload.wav", "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    st.success(f"Uploaded: {uploaded_file.name}")

    # --- Pipeline Configuration ---
    st.sidebar.header("Pipeline Configuration")
    
    # Normalizer Settings
    st.sidebar.subheader("1. Normalizer")
    target_db = st.sidebar.slider("Target dB", -3.0, 0.0, -1.0)
    
    # Low Pass Filter Settings
    st.sidebar.markdown("---")
    st.sidebar.subheader("2. Low Pass Filter")
    include_lp = st.sidebar.checkbox("Include Low Pass", value=True)
    if include_lp:
        lp_cutoff = st.sidebar.slider("Cutoff (Hz)", 20, 20000, 5000)
        lp_order = st.sidebar.slider("LP Order", 1, 10, 5)
        lp_zero_phase = st.sidebar.checkbox("ZLP ero Phase", value=True)
        
    # High Pass Filter Settings
    st.sidebar.markdown("---")
    st.sidebar.subheader("3. High Pass Filter")
    include_hp = st.sidebar.checkbox("Include High Pass", value=True)
    if include_hp:
        hp_cutoff = st.sidebar.slider("Cutoff (Hz)", 20, 20000, 200)
        hp_order = st.sidebar.slider("HP Order", 1, 10, 5)
        hp_zero_phase = st.sidebar.checkbox("HP Zero Phase", value=True)

    # STFT Processor Settings
    st.sidebar.markdown("---")
    st.sidebar.subheader("4. Spectral Analysis")
    include_stft = st.sidebar.checkbox("Include STFT", value=False)
    if include_stft:
        stft_n_fft = st.sidebar.number_input("n_fft", value=2048)
        stft_hop = st.sidebar.number_input("hop_length", value=512)

    # Build the Pipeline
    pipeline = AudioPipeline()
    pipeline.add(Normalizer(target_db=target_db))
    
    if include_lp:
        pipeline.add(ButterworthLowPass(cutoff=lp_cutoff, order=lp_order, zero_phase=lp_zero_phase))
    
    if include_hp:
        pipeline.add(ButterworthHighPass(cutoff=hp_cutoff, order=hp_order, zero_phase=hp_zero_phase))
        
    if include_stft:
        pipeline.add(STFTProcessor(n_fft=stft_n_fft, hop_length=stft_hop))

    # --- Execution ---
    if st.button("Run Pipeline"):
        with st.spinner("Processing..."):
            # 1. Load the original audio
            data, sr = librosa.load("temp_upload.wav", sr=None)
            original_signal = AudioSignal(data, sr)
            
            # 2. Execute the pipeline on a copy
            result = pipeline.execute_on_signal(original_signal)
            
            st.success("Processing Complete!")

            # --- Visualization ---
            st.subheader("Waveform Comparison")
            
            view_mode = st.radio("View Mode", ["Side-by-Side", "Output Only"], horizontal=True)
            
            # Preparation: ensure we have a time-domain representation for the waveform plot
            if result.is_spectral:
                data_to_plot = librosa.istft(result.data, n_fft=result.n_fft, hop_length=result.hop_length)
            else:
                data_to_plot = result.data
            
            # Define the number of samples to preview
            preview_samples = 10000
            orig_preview = original_signal.data[:preview_samples]
            res_preview = data_to_plot[:preview_samples]

            if view_mode == "Side-by-Side":
                col1, col2 = st.columns(2)
                
                with col1:
                    fig1 = go.Figure()
                    fig1.add_trace(go.Scatter(y=orig_preview, mode='lines', name='Original', line=dict(color='blue')))
                    fig1.update_layout(title="Original Waveform", xaxis_title="Samples", yaxis_title="Amplitude", height=400)
                    st.plotly_chart(fig1, use_container_width=True)
                
                with col2:
                    fig2 = go.Figure()
                    fig2.add_trace(go.Scatter(y=res_preview, mode='lines', name='Processed', line=dict(color='orange')))
                    fig2.update_layout(title="Processed Waveform", xaxis_title="Samples", yaxis_title="Amplitude", height=400)
                    st.plotly_chart(fig2, use_container_width=True)
            else:
                fig = go.Figure()
                fig.add_trace(go.Scatter(y=res_preview, mode='lines', name='Processed', line=dict(color='orange')))
                fig.update_layout(title="Processed Waveform", xaxis_title="Samples", yaxis_title="Amplitude", height=400)
                st.plotly_chart(fig, use_container_width=True)

            # --- Spectrogram Visualization ---
            if include_stft and result.is_spectral:
                st.markdown("---")
                st.subheader("Spectrogram")
                
                # Convert STFT magnitude to dB
                # Using librosa.amplitude_to_db for standard log scale visualization
                S_db = librosa.amplitude_to_db(np.abs(result.data), ref=np.max)
                
                fig_spec = go.Figure(data=go.Heatmap(
                    z=S_db,
                    colorscale='Viridis',
                    colorbar=dict(title="dB")
                ))
                
                fig_spec.update_layout(
                    title="Spectrogram (Time-Frequency Magnitude)",
                    xaxis_title="Time Frames",
                    yaxis_title="Frequency Bins",
                    height=500
                )
                st.plotly_chart(fig_spec, use_container_width=True)

            # --- Export ---
            # Save to a buffer for download
            buffer = BytesIO()
            if result.is_spectral:
                data_to_save = librosa.istft(result.data, n_fft=result.n_fft, hop_length=result.hop_length)
            else:
                data_to_save = result.data
            
            sf.write(buffer, data_to_save, result.sr, format='WAV')
            buffer.seek(0)

            st.download_button(
                label="Download Processed Audio",
                data=buffer,
                file_name=f"processed_{uploaded_file.name}",
                mime="audio/wav"
            )
else:
    st.info("Please upload an audio file to begin.")
