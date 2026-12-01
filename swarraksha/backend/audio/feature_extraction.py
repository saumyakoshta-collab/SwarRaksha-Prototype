import librosa
import numpy as np


def extract_features(
    audio: np.ndarray,
    sample_rate: int
) -> dict:
    """
    Extract acoustic/spectral features from one live audio chunk.

    Parameters:
        audio: 1-D floating-point audio samples
        sample_rate: sampling rate of the audio

    Returns:
        Dictionary containing computed acoustic features.
    """

    if audio is None or len(audio) == 0:
        raise ValueError("Audio chunk is empty.")

    # Make sure audio is a NumPy array
    audio = np.asarray(audio, dtype=np.float32)

    # Remove DC offset
    audio = audio - np.mean(audio)

    # ---------------------------------------------------------
    # 1. MFCCs
    # ---------------------------------------------------------
    # Captures the spectral characteristics of the voice.
    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sample_rate,
        n_mfcc=13
    )

    mfcc_mean = np.mean(mfcc, axis=1)

    # ---------------------------------------------------------
    # 2. Spectral Centroid
    # ---------------------------------------------------------
    spectral_centroid = librosa.feature.spectral_centroid(
        y=audio,
        sr=sample_rate
    )

    # ---------------------------------------------------------
    # 3. Spectral Bandwidth
    # ---------------------------------------------------------
    spectral_bandwidth = librosa.feature.spectral_bandwidth(
        y=audio,
        sr=sample_rate
    )

    # ---------------------------------------------------------
    # 4. Spectral Rolloff
    # ---------------------------------------------------------
    spectral_rolloff = librosa.feature.spectral_rolloff(
        y=audio,
        sr=sample_rate
    )

    # ---------------------------------------------------------
    # 5. Zero Crossing Rate
    # ---------------------------------------------------------
    zero_crossing_rate = librosa.feature.zero_crossing_rate(audio)

    # ---------------------------------------------------------
    # 6. RMS Energy
    # ---------------------------------------------------------
    rms = librosa.feature.rms(y=audio)

    # ---------------------------------------------------------
    # 7. Pitch estimate
    # ---------------------------------------------------------
    f0, voiced_flag, voiced_probs = librosa.pyin(
        audio,
        fmin=librosa.note_to_hz("C2"),
        fmax=librosa.note_to_hz("C7"),
        sr=sample_rate
    )

    valid_pitch = f0[~np.isnan(f0)]

    if len(valid_pitch) > 0:
        pitch_mean = float(np.mean(valid_pitch))
        pitch_std = float(np.std(valid_pitch))
    else:
        pitch_mean = 0.0
        pitch_std = 0.0

    # ---------------------------------------------------------
    # Return computed features
    # ---------------------------------------------------------

    return {
        "mfcc_mean": mfcc_mean.tolist(),
        "spectral_centroid": float(np.mean(spectral_centroid)),
        "spectral_bandwidth": float(np.mean(spectral_bandwidth)),
        "spectral_rolloff": float(np.mean(spectral_rolloff)),
        "zero_crossing_rate": float(np.mean(zero_crossing_rate)),
        "rms_energy": float(np.mean(rms)),
        "pitch_mean": pitch_mean,
        "pitch_std": pitch_std,
    }