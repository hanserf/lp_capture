import numpy as np
import librosa
import soundfile as sf
from abc import ABC, abstractmethod
from typing import List, Optional

class AudioSignal:
    """
    A container for audio data and its metadata.
    This ensures that sample rate and other properties stay consistent 
    throughout the pipeline.
    """
    def __init__(self, data: np.ndarray, sr: int, is_spectral: bool = False, 
                  n_fft: Optional[int] = None, hop_length: Optional[int] = None):
        self.data = data
        self.sr = sr
        self.is_spectral = is_spectral  # True if data is STFT result
        self.n_fft = n_fft
        self.hop_length = hop_length

    def __repr__(self):
        return f"AudioSignal(shape={self.data.shape}, sr={self.sr}, spectral={self.is_spectral}, n_fft={self.n_fft}, hop_length={self.hop_length})"

# --- Base Class for all Processors --

class BaseProcessor(ABC):
    """
    Abstract Base Class for every processing step.
    Every node must implement the 'process' method.
    """
    @abstractmethod
    def process(self, signal: AudioSignal) -> AudioSignal:
        """
        Takes an AudioSignal, performs an operation, and returns a new AudioSignal.
        """
        pass

# --- The Pipeline Engine ---

class AudioPipeline:
    """
    The engine that chains processors together.
    """
    def __init__(self):
        self.processors: List[BaseProcessor] = []

    def add(self, processor: BaseProcessor) -> 'AudioPipeline':
        """Adds a processor to the end of the chain."""
        self.processors.append(processor)
        return self # Allows for method chaining

    def execute(self, audio_path: str) -> AudioSignal:
        """Loads the audio and runs it through the pipeline."""
        # Load audio
        data, sr = librosa.load(audio_path, sr=None)
        signal = AudioSignal(data, sr)

        print(f"Starting Pipeline Execution for: {audio_path}")
        for processor in self.processors:
            signal = processor.process(signal)
        
        print("Pipeline Complete.")
        return signal

    def execute_on_signal(self, signal: AudioSignal) -> AudioSignal:
        """
        Runs an existing AudioSignal through the pipeline.
        This allows the UI to keep the original signal and only process a copy.
        """
        current_signal = signal
        for processor in self.processors:
            current_signal = processor.process(current_signal)
        return current_signal

    def save_to_file(self, signal: AudioSignal, output_path: str):
        """
        Saves the final signal to a .wav file.
        If the signal is in the spectral domain (STFT), it automatically 
        performs ISTFT before saving using the stored STFT parameters.
        """
        data_to_save = signal.data

        if signal.is_spectral:
            print(f"Signal is spectral. Performing ISTFT with n_fft={signal.n_fft}, hop_length={signal.hop_length}...")
            # Use the stored parameters to ensure perfect reconstruction
            data_to_save = librosa.istft(signal.data, n_fft=signal.n_fft, hop_length=signal.hop_length)

        sf.write(output_path, data_to_save, signal.sr)
        print(f"Saved processed audio to: {output_path}")
