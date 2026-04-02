"""
Voice Processing Module
Extracts audio features from call recordings using librosa.
Features: MFCC, pitch, and speech rate approximation.
"""

import librosa
import numpy as np


def extract_voice_features(audio_path: str) -> list:
    """
    Load an audio file and extract key voice features.

    Args:
        audio_path: Path to the .wav or .mp3 audio file

    Returns:
        A flat list (feature vector) combining MFCC, pitch, and speech rate
    """
    try:
        # Load audio file (resample to 22050 Hz for consistency)
        y, sr = librosa.load(audio_path, sr=22050)

        # --- Feature 1: MFCC (Mel-Frequency Cepstral Coefficients) ---
        # MFCCs capture the timbral texture of the voice
        # n_mfcc=13 gives us 13 coefficients, widely used in speech analysis
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        mfcc_mean = np.mean(mfcc, axis=1)  # Average over time → shape (13,)

        # --- Feature 2: Pitch (Fundamental Frequency) ---
        # Pitch can reveal synthetic/AI-generated voices (too perfect or monotone)
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        # Extract the strongest pitch at each frame
        pitch_values = pitches[magnitudes > np.median(magnitudes)]
        pitch_mean = np.mean(pitch_values) if len(pitch_values) > 0 else 0.0
        pitch_std = np.std(pitch_values) if len(pitch_values) > 0 else 0.0

        # --- Feature 3: Speech Rate Approximation ---
        # We use zero-crossing rate as a proxy for speech rate
        # Higher ZCR often correlates with faster speech or more sibilant sounds
        zcr = librosa.feature.zero_crossing_rate(y)
        zcr_mean = float(np.mean(zcr))

        # --- Feature 4: RMS Energy (Volume) ---
        # Deepfakes sometimes have unnatural volume consistency
        rms = librosa.feature.rms(y=y)
        rms_mean = float(np.mean(rms))
        rms_std = float(np.std(rms))

        # --- Combine all features into one flat vector ---
        feature_vector = list(mfcc_mean) + [
            pitch_mean,
            pitch_std,
            zcr_mean,
            rms_mean,
            rms_std
        ]

        return feature_vector

    except Exception as e:
        # If audio processing fails, return a zero vector (18 features)
        print(f"[VoiceProcessor] Error processing audio: {e}")
        return [0.0] * 18
