import numpy as np

from feature_extraction import extract_features
from voice_detector import VoiceDetector


# Generate 3 seconds of test audio
sample_rate = 16000
duration = 3

time = np.linspace(
    0,
    duration,
    sample_rate * duration,
    endpoint=False
)

audio = (
    0.5 * np.sin(2 * np.pi * 220 * time)
).astype(np.float32)


# Step 1: Extract features
features = extract_features(
    audio=audio,
    sample_rate=sample_rate
)


# Step 2: Create detector
detector = VoiceDetector(mode="mock")


# Step 3: Get authenticity score
score = detector.predict(features)


print("\nVoice Detection Result")
print("----------------------")
print(f"Voice Authenticity Score: {score:.2f}/100")