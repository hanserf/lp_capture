import os
import numpy as np
import librosa
from scipy import signal
import soundfile as sf

class AudioCleaner:
    @staticmethod
    def remove_hum(y, sr, hp_freq=60):
        """Removes low-frequency hum (common in LP recordings) using a high-pass filter."""
        # Apply a high-pass filter at the specified frequency (default 60Hz for US power hum)
        # Adjust to 50Hz if you are in Europe/Asia.
        sos = signal.butter(10, hp_freq, 'hp', fs=sr, output='sos')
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
    def process(cls, input_path, output_path, hp_freq=60, click_thresh=0.1):
        """Full pipeline: Load -> De-click -> De-hum -> Save."""
        y, sr = None, None
        temp_wav = None
        try:
            try:
                y, sr = librosa.load(input_path, sr=None)
            except Exception as e:
                if "Root chunk must be a RIFF chunk" in str(e) and input_path.endswith(".wav"):
                    # The file is a FLAC file but has a .wav extension.
                    # We use soundfile to read it as a FLAC file.
                    data, sr = sf.read(input_path)
                    # Re-encode it to a proper RIFF WAV file.
                    temp_wav = input_path + ".tmp_wav"
                    sf.write(temp_wav, data, sr)
                    y, sr = librosa.load(temp_wav, sr=None)
                else:
                    raise e

            # Apply cleaning steps
            y_cleaned = cls.de_click(y, sr, threshold=click_thresh)
            y_cleaned = cls.remove_hum(y_cleaned, sr, hp_freq=hp_freq)
            
            # Save the cleaned file
            sf.write(output_path, y_cleaned, sr)
            return output_path
        finally:
            if temp_wav and os.path.exists(temp_wav):
                os.remove(temp_wav)
