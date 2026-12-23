import numpy as np
from scipy import signal
from .pipeline import AudioSignal, BaseProcessor

class ButterworthLowPass(BaseProcessor):
    """
    A Butterworth Low-Pass Filter processor.
    
    Attributes:
        cutoff (float): The frequency above which signals are attenuated (Hz).
        order (int): The order of the filter (higher = steeper roll-off).
        zero_phase (bool): If True, uses filtfilt to eliminate phase shift.
    """
    def __init__(self, cutoff: float, order: int = 5, zero_phase: bool = True):
        self.cutoff = cutoff
        self.order = order
        self.zero_phase = zero_phase

    def process(self, sig: AudioSignal) -> AudioSignal:
        if sig.is_spectral:
            raise ValueError("Butterworth filter requires a time-domain signal. "
                            "If you want to filter in the frequency domain, use a SpectralMask.")

        nyquist = 0.5 * sig.sr
        
        if self.cutoff >= nyquist:
            print(f"Warning: Cutoff ({self.cutoff}Hz) is above Nyquist ({nyquist}Hz). Capping.")
            normalized_cutoff = 0.95
        else:
            normalized_cutoff = self.cutoff / nyquist

        b, a = signal.butter(self.order, normalized_cutoff, btype='low', analog=False)

        if self.zero_phase:
            processed_data = signal.filtfilt(b, a, sig.data)
        else:
            processed_data = signal.lfilter(b, a, sig.data)

        print(f"Applied Butterworth Low-Pass: Cutoff={self.cutoff}Hz, Order={self.order}")

        return AudioSignal(data=processed_data, sr=sig.sr, is_spectral=sig.is_spectral)

class ButterworthHighPass(BaseProcessor):
    """
    A Butterworth High-Pass Filter processor.
    """
    def __init__(self, cutoff: float, order: int = 5, zero_phase: bool = True):
        self.cutoff = cutoff
        self.order = order
        self.zero_phase = zero_phase

    def process(self, sig: AudioSignal) -> AudioSignal:
        if sig.is_spectral:
            raise ValueError("Butterworth filter requires a time-domain signal.")

        nyquist = 0.5 * sig.sr
        normalized_cutoff = self.cutoff / nyquist
        
        b, a = signal.butter(self.order, normalized_cutoff, btype='high', analog=False)

        if self.zero_phase:
            processed_data = signal.filtfilt(b, a, sig.data)
        else:
            processed_data = signal.lfilter(b, a, sig.data)

        print(f"Applied Butterworth High-Pass: Cutoff={self.cutoff}Hz, Order={self.order}")

        return AudioSignal(data=processed_data, sr=sig.sr, is_spectral=sig.is_spectral)
