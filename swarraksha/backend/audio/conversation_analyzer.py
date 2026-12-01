import re


class ConversationAnalyzer:
    """
    Analyzes transcribed speech for scam/fraud indicators.

    Returns a Conversation Risk Score from 0–100.
    Higher score = higher conversation risk.
    """

    # Patterns associated with common phone scams.
    RISK_PATTERNS = {
        "otp": [
            r"\botp\b",
            r"one[- ]time password",
            r"verification code",
            r"security code",
        ],

        "money_transfer": [
            r"transfer (the )?money",
            r"send (the )?money",
            r"pay (the )?amount",
            r"make (the )?payment",
            r"upi",
            r"bank transfer",
        ],

        "account_threat": [
            r"account will be blocked",
            r"account will be suspended",
            r"account is going to be blocked",
            r"your account will close",
            r"your account will be closed",
        ],

        "urgency": [
            r"urgent",
            r"immediately",
            r"right now",
            r"do it now",
            r"within \d+ minutes?",
            r"act quickly",
            r"don't waste time",
        ],

        "threat": [
            r"legal action",
            r"police complaint",
            r"police will",
            r"arrest",
            r"fine",
            r"penalty",
        ],
    }

    # Maximum contribution of each category to the risk score.
    CATEGORY_WEIGHTS = {
        "otp": 30,
        "money_transfer": 25,
        "account_threat": 20,
        "urgency": 15,
        "threat": 20,
    }

    def analyze(self, text, duration_seconds=None):
        """
        Analyze one transcript segment.

        Parameters
        ----------
        text : str
            Speech-to-text transcript.

        duration_seconds : float, optional
            Duration of the audio segment.
            Used to calculate approximate speech rate.

        Returns
        -------
        dict
            Conversation risk information.
        """

        if not text:
            return {
                "risk_score": 0.0,
                "risk_level": "LOW",
                "matched_indicators": [],
                "speech_rate_wpm": 0.0,
            }

        text_lower = text.lower()

        matched_indicators = []
        score = 0.0

        # ----------------------------------------------------
        # Detect scam indicators
        # ----------------------------------------------------

        for category, patterns in self.RISK_PATTERNS.items():

            category_matched = False

            for pattern in patterns:

                if re.search(pattern, text_lower):

                    category_matched = True

                    if category not in matched_indicators:
                        matched_indicators.append(category)

                    break

            if category_matched:
                score += self.CATEGORY_WEIGHTS[category]

        # ----------------------------------------------------
        # Speech rate
        # ----------------------------------------------------

        word_count = len(text.split())

        speech_rate = 0.0

        if duration_seconds and duration_seconds > 0:

            speech_rate = (
                word_count / duration_seconds
            ) * 60

            # Very fast speech can contribute to risk.
            if speech_rate > 190:
                score += 10

            # Extremely slow/unnatural conversational pacing.
            elif speech_rate < 70 and word_count >= 5:
                score += 5

        # ----------------------------------------------------
        # Keep score inside 0–100
        # ----------------------------------------------------

        score = min(score, 100.0)

        # ----------------------------------------------------
        # Risk level
        # ----------------------------------------------------

        if score >= 70:
            risk_level = "HIGH"

        elif score >= 40:
            risk_level = "MEDIUM"

        else:
            risk_level = "LOW"

        return {
            "risk_score": round(score, 2),
            "risk_level": risk_level,
            "matched_indicators": matched_indicators,
            "speech_rate_wpm": round(speech_rate, 2),
        }