class RiskFusion:
    """
    Combines Voice Risk and Conversation Risk into
    a single Final Trust Score.

    Important:
    Voice Authenticity Score:
        HIGH = more trustworthy

    Conversation Risk Score:
        HIGH = more dangerous
    """

    def __init__(
        self,
        voice_weight=0.6,
        conversation_weight=0.4
    ):
        self.voice_weight = voice_weight
        self.conversation_weight = conversation_weight

    def calculate(
        self,
        voice_authenticity_score,
        conversation_risk_score
    ):
        # ----------------------------------------------------
        # Convert Voice Authenticity → Voice Risk
        # ----------------------------------------------------

        voice_risk = 100 - voice_authenticity_score

        # ----------------------------------------------------
        # Calculate combined risk
        # ----------------------------------------------------

        final_risk = (
            voice_risk * self.voice_weight
            +
            conversation_risk_score * self.conversation_weight
        )

        final_risk = max(0, min(100, final_risk))

        # ----------------------------------------------------
        # Convert risk → Trust
        # ----------------------------------------------------

        final_trust = 100 - final_risk

        final_trust = max(0, min(100, final_trust))

        # ----------------------------------------------------
        # Determine risk level
        # ----------------------------------------------------

        if final_risk < 40:
            risk_level = "LOW"

        elif final_risk < 70:
            risk_level = "MEDIUM"

        else:
            risk_level = "HIGH"

        # ----------------------------------------------------
        # Determine confidence
        # ----------------------------------------------------

        # Difference between the two independent risk signals.
        signal_difference = abs(
            voice_risk - conversation_risk_score
        )

        # Strong agreement between signals gives higher
        # confidence. Large disagreement means manual review
        # may be useful.
        if signal_difference <= 20:
            confidence = "High Confidence"

        else:
            confidence = "Low Confidence — Manual Review Recommended"

        return {
            "voice_authenticity_score": round(
                voice_authenticity_score,
                2
            ),

            "voice_risk_score": round(
                voice_risk,
                2
            ),

            "conversation_risk_score": round(
                conversation_risk_score,
                2
            ),

            "final_risk_score": round(
                final_risk,
                2
            ),

            "final_trust_score": round(
                final_trust,
                2
            ),

            "risk_level": risk_level,

            "confidence": confidence,

            "signal_difference": round(
                signal_difference,
                2
            )
        }