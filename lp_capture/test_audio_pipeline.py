import numpy as np
import librosa
import os
from src.processing import AudioPipeline, ButterworthLowPass, Normalizer, STFTProcessor

def run_test():
    # Parameters
    fs = 44100
    duration = 2.0  # seconds
    t = np.linspace(0, duration, int(fs * duration), endpoint=False)

    # 1. Generate a clean 440Hz tone (A4)
    clean_tone = np.sin(2 * np.pi * 440 * t)

    # 2. Generate high-frequency noise (8000Hz)
    noise = 0.5 * np.sin(2 * np.pi * 8000 * t)

    # Combined signal (Noisy)
    noisy_signal = clean_tone + noise
    
    # Save as temporary file to simulate real-world use
    input_file = "test_noisy_input.wav"
    output_file = "test_filtered_output.wav"
    
    import soundfile as sf
    sf.write(input_file, noisy_signal, fs)
    print(f"Generated noisy input: {input_file}")

    # 3. Define and run the pipeline
    # We apply a Low-Pass filter at 1000Hz to strip out the 8000Hz noise
    pipeline = AudioPipeline()
    pipeline.add(Normalizer(target_db=-1.0)) \
             .add(ButterworthLowPass(cutoff=1000, order=6)) \
             .add(STFTProcessor(n_fft=2048, hop_length=512))

    # Execute
    final_signal = pipeline.execute(input_file)

    # 4. Save the result
    pipeline.save_to_file(final_signal, output_file)

    # Summary statistics
    # We load the output to check if the noise was reduced
    _, out_data = librosa.load(output_file, sr=fs)
    
    print("\n--- Test Results ---")
    print(f"Input Max Amplitude: {np.max(np.abs(noisy_signal)):.4f}")
    print(f"Output Max Amplitude: {np.max(np.abs(out_data)):.4f}")
    
    # Basic check: The noise (8kHz) should be significantly attenuated
    # by a 1kHz low pass filter.
    if np.max(np.abs(out_data)) < np.max(np.abs(noisy_signal)):
        print("SUCCESS: The output amplitude is lower than the noisy input.")
    else:
        print("FAILURE: The output signal was not attenuated correctly.")

    # Cleanup
    if os.path.exists(input_file): os.remove(input_file)
    if os.path.exists(output_file): os.remove(output_file)

if __name__ == "__main__":
    run_test()
