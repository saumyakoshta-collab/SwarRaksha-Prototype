import numpy as np
import torch
import torch.nn as nn


# ============================================================
# PyTorch model
# ============================================================

class VoiceAuthenticityModel(nn.Module):
    """
    Small development PyTorch model.

    This is NOT the final anti-spoofing model.
    It provides the inference interface required for
    plugging in a trained AASIST/RawNet2-style model later.
    """

    def __init__(self, input_size=20):
        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(input_size, 64),
            nn.ReLU(),

            nn.Linear(64, 32),
            nn.ReLU(),

            nn.Linear(32, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        return self.network(x)


# ============================================================
# Development feature-based detector
# ============================================================

class MockVoiceDetector:
    """
    Development-only acoustic heuristic.

    This is NOT a trained deepfake classifier.

    The returned authenticity score is calculated from the
    extracted audio features. No fixed call result is used.

    Important:
        Higher authenticity score = more voice-like signal
        Lower authenticity score = less voice-like / weaker
        acoustic evidence of natural speech
    """

    def predict(self, features):

        # ----------------------------------------------------
        # Read extracted features
        # ----------------------------------------------------

        mfcc = np.asarray(
            features["mfcc_mean"],
            dtype=np.float32
        )

        centroid = float(
            features["spectral_centroid"]
        )

        bandwidth = float(
            features["spectral_bandwidth"]
        )

        rolloff = float(
            features["spectral_rolloff"]
        )

        zcr = float(
            features["zero_crossing_rate"]
        )

        rms = float(
            features["rms_energy"]
        )

        pitch_mean = float(
            features["pitch_mean"]
        )

        pitch_std = float(
            features["pitch_std"]
        )


        # ----------------------------------------------------
        # Basic validity checks
        # ----------------------------------------------------

        if not np.all(np.isfinite(mfcc)):
            mfcc = np.nan_to_num(
                mfcc,
                nan=0.0,
                posinf=0.0,
                neginf=0.0
            )

        numeric_values = np.array([
            centroid,
            bandwidth,
            rolloff,
            zcr,
            rms,
            pitch_mean,
            pitch_std,
        ], dtype=np.float32)

        numeric_values = np.nan_to_num(
            numeric_values,
            nan=0.0,
            posinf=0.0,
            neginf=0.0
        )

        (
            centroid,
            bandwidth,
            rolloff,
            zcr,
            rms,
            pitch_mean,
            pitch_std
        ) = numeric_values


        # ----------------------------------------------------
        # 1. Signal presence
        #
        # Very weak / silent input should not receive a high
        # authenticity score.
        # ----------------------------------------------------

        signal_presence = float(
            np.clip(
                rms / 0.10,
                0.0,
                1.0
            )
        )


        # ----------------------------------------------------
        # 2. MFCC variation
        #
        # Natural speech generally contains changing spectral
        # structure rather than a perfectly static spectrum.
        # ----------------------------------------------------

        mfcc_variation = float(
            np.clip(
                np.std(mfcc) / 20.0,
                0.0,
                1.0
            )
        )


        # ----------------------------------------------------
        # 3. Pitch variation
        #
        # Zero pitch variation can occur for synthetic tones
        # or very short/simple signals. It is only one signal,
        # not a standalone deepfake decision.
        # ----------------------------------------------------

        if pitch_mean > 0:

            pitch_variation = float(
                np.clip(
                    pitch_std / max(
                        pitch_mean,
                        1.0
                    ),
                    0.0,
                    1.0
                )
            )

        else:

            pitch_variation = 0.0


        # ----------------------------------------------------
        # 4. Spectral diversity
        # ----------------------------------------------------

        spectral_diversity = float(
            np.clip(
                (
                    centroid / 4000.0
                    +
                    bandwidth / 4000.0
                    +
                    rolloff / 8000.0
                ) / 3.0,
                0.0,
                1.0
            )
        )


        # ----------------------------------------------------
        # 5. Zero-crossing contribution
        # ----------------------------------------------------

        zcr_component = float(
            np.clip(
                zcr / 0.20,
                0.0,
                1.0
            )
        )


        # ----------------------------------------------------
        # Combine acoustic evidence
        # ----------------------------------------------------

        acoustic_evidence = (
            signal_presence * 0.35
            +
            mfcc_variation * 0.25
            +
            pitch_variation * 0.20
            +
            spectral_diversity * 0.15
            +
            zcr_component * 0.05
        )


        # ----------------------------------------------------
        # Convert to authenticity score
        # ----------------------------------------------------

        authenticity_score = (
            acoustic_evidence * 100.0
        )


        # ----------------------------------------------------
        # Additional protection for clearly unusable input
        #
        # This uses the actual extracted RMS energy rather than
        # a fabricated call-level score.
        # ----------------------------------------------------

        if rms < 0.005:

            authenticity_score = min(
                authenticity_score,
                10.0
            )


        return float(
            np.clip(
                authenticity_score,
                0.0,
                100.0
            )
        )


# ============================================================
# Unified detector interface
# ============================================================

class VoiceDetector:
    """
    Unified interface for voice authenticity detection.

    mode="mock"
        Uses the development acoustic heuristic.

    mode="pytorch"
        Uses a trained PyTorch checkpoint.
    """

    def __init__(
        self,
        mode="mock",
        checkpoint_path=None
    ):

        self.mode = mode

        if mode == "mock":

            self.detector = MockVoiceDetector()

        elif mode == "pytorch":

            if checkpoint_path is None:

                raise ValueError(
                    "checkpoint_path is required "
                    "for PyTorch mode."
                )

            self.model = VoiceAuthenticityModel()

            self.model.load_state_dict(
                torch.load(
                    checkpoint_path,
                    map_location="cpu"
                )
            )

            self.model.eval()

        else:

            raise ValueError(
                "mode must be either 'mock' or 'pytorch'."
            )


    # ========================================================
    # Prediction
    # ========================================================

    def predict(self, features):

        if self.mode == "mock":

            return self.detector.predict(
                features
            )


        # ----------------------------------------------------
        # Prepare feature vector for PyTorch
        # ----------------------------------------------------

        mfcc = np.asarray(
            features["mfcc_mean"],
            dtype=np.float32
        )

        feature_vector = np.concatenate([
            mfcc,
            [
                features["spectral_centroid"],
                features["spectral_bandwidth"],
                features["spectral_rolloff"],
                features["zero_crossing_rate"],
                features["rms_energy"],
                features["pitch_mean"],
                features["pitch_std"],
            ]
        ])


        tensor = torch.tensor(
            feature_vector,
            dtype=torch.float32
        ).unsqueeze(0)


        # ----------------------------------------------------
        # Model inference
        # ----------------------------------------------------

        with torch.no_grad():

            probability = self.model(
                tensor
            ).item()


        # Convert 0–1 probability → 0–100 authenticity
        authenticity_score = (
            probability * 100.0
        )


        return float(
            np.clip(
                authenticity_score,
                0.0,
                100.0
            )
        )