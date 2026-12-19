import numpy as np
import librosa
from scipy import signal
import soundfile as sf

class AudioCleaner:
    @staticmethod
    def remove_hum(y, sr):
        """Removes low-frequency hum (common in LP recordings) using a high-pass filter."""
        # Apply a high-pass filter at 60Hz (standard for US power hum)
        # Adjust to 50Hz if you are in Europe/Asia.
        sos = signal.butter(10, 60, 'hp', fs=sr, output='sos')
        y_filtered = signal.sosfiltfilt(sos, y)
        return y_filtered

    @staticmethod
    def de_click(y, sr, threshold=0.1):
        """
        Identifies 'clicks' as sudden spikes in amplitude.
        Replaces those spikes with a linear interpolation of neighboring samples.
        """
        click_indices = np.where(np.abs(np.diff(y)) > threshold)[0]
        
        y_cleaned = y.copy()
        for idx in click_indices:
            if 0 < idx < len(y_cleaned) - 1:
                y_cleaned[idx] = (y_cleaned[idx-1] + y_cleaned[idx+1]) / 2
        
        return y_cleaned

    @classmethod
    def process(cls, input_path, output_path):
        """Full pipeline: Load -> De-click -> De-hum -> Save."""
        # Load audio (sr=None preserves the original sampling rate)
        y, sr = librosa.load(input_path, sr=None)
        
        # Apply cleaning steps
        y_cleaned = cls.de_click(y, sr)
        y_cleaned = cls.remove_hum(y_cleaned, sr)
        
        # Save the cleaned file
        sf.write(output_path, y_cleaned, sr)
        
        return output_path
