import random


CHALLENGE_PHRASES = [
    "4827",
    "7315",
    "9062",
    "2584",
    "6149",
]


def generate_challenge():
    """
    Generate a random challenge that the caller must repeat.
    """

    challenge = random.choice(CHALLENGE_PHRASES)

    return {
        "challenge": challenge,
        "state": "triggered"
    }


def start_challenge():
    """
    Start a new challenge and wait for the caller's response.
    """

    challenge_data = generate_challenge()

    challenge_data["state"] = "awaiting_response"

    return challenge_data


def evaluate_challenge(expected_challenge, caller_response, response_risk_score=0):
    """
    Evaluate the caller's response.

    The caller must repeat the exact challenge number.

    PASS:
        - Caller response matches the challenge.
        - Response risk is acceptable.

    FAIL:
        - Caller gives the wrong number.
        - Caller gives no usable response.
        - Response risk is too high.
    """

    expected = str(expected_challenge).strip()
    response = str(caller_response).strip()

    # Normalize spoken-number formats a little
    response = response.replace(" ", "")
    expected = expected.replace(" ", "")

    # First and most important check:
    # Did the caller actually say the correct challenge?
    if not response:
        return {
            "state": "failed",
            "result": "FAIL",
            "risk_score": response_risk_score,
            "reason": "NO_RESPONSE"
        }

    if response != expected:
        return {
            "state": "failed",
            "result": "FAIL",
            "risk_score": response_risk_score,
            "reason": "INCORRECT_RESPONSE",
            "expected": expected,
            "received": response
        }

    # Correct number, now check voice/response risk
    if response_risk_score < 70:
        return {
            "state": "passed",
            "result": "PASS",
            "risk_score": response_risk_score,
            "reason": "CORRECT_RESPONSE"
        }

    return {
        "state": "failed",
        "result": "FAIL",
        "risk_score": response_risk_score,
        "reason": "HIGH_RESPONSE_RISK"
    }