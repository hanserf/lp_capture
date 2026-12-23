import numpy as np
import librosa
from .pipeline import AudioSignal, BaseProcessor

class Normalizer(BaseProcessor):
    """
    Normalizes the peak amplitude of the signal.
    """
    def __init__(self, target_db: float = -1.0):
        self.target_db = target_db

    def process(self, signal: AudioSignal) -> AudioSignal:
        print(f"Applying Normalization ({self.target_db}dB)...")
        max_val = np.max(np.abs(signal.data))
        if max_val > 0:
            # Convert dB to linear
            target_linear = 10 ** (self.target_db / 20)
            # Note: Simplified to peak normalization to target_linear level
            # In a real app, we'd handle the conversion more precisely
            signal.data = signal.data * (target_linear / max_val)
        return signal

class STFTProcessor(BaseProcessor):
    """Converts Time-Domain signal to Frequency-Domain (STFT)."""
    def __init__(self, n_fft: int = 2048, hop_length: int = 512):
        self.n_fft = n_fft
        self.hop_length = hop_length

    def process(self, signal: AudioSignal) -> AudioSignal:
        if signal.is_spectral:
            raise ValueError("Signal is already in spectral domain.")
        
        print(f"Performing STFT (n_fft={self.n_fft}, hop_length={self.hop_length})...")
        stft_data = librosa.stft(signal.data, n_fft=self.n_fft, hop_length=self.hop_length)
        
        # Return a new AudioSignal object with the parameters stored for later use (e.g. ISTFT)
        return AudioSignal(
            data=stft_data, 
            sr=signal.sr, 
            is_spectral=True, 
            n_fft=self.n_fft, 
            hop_length=self.hop_length
        )
