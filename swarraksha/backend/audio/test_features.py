import numpy as np

from feature_extraction import extract_features


# Generate 3 seconds of actual test audio:
# a 220 Hz sine wave.
sample_rate = 16000
duration = 3

time = np.linspace(
    0,
    duration,
    sample_rate * duration,
    endpoint=False
)

audio = 0.5 * np.sin(2 * np.pi * 220 * time).astype(np.float32)


features = extract_features(
    audio=audio,
    sample_rate=sample_rate
)


print("\nExtracted features:")
print("-------------------")

for name, value in features.items():
    print(f"{name}: {value}")