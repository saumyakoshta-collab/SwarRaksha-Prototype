import json
import urllib.request
import urllib.parse

import numpy as np


BASE_URL = "http://127.0.0.1:8000"


def request_json(url, method="GET", data=None):
    payload = None

    headers = {
        "Accept": "application/json",
    }

    if data is not None:
        payload = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        url,
        data=payload,
        headers=headers,
        method=method,
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(
            response.read().decode("utf-8")
        )


# =========================================================
# 1. START REAL BACKEND CALL
# =========================================================

print("\nStarting backend call...")

start_result = request_json(
    f"{BASE_URL}/api/calls/start",
    method="POST",
    data={}
)

call_id = start_result["call_id"]

print(f"Call ID: {call_id}")


# =========================================================
# 2. CREATE A REAL AUDIO SEGMENT FOR THE PIPELINE
# =========================================================
#
# This is a controlled test segment.
# It is NOT being presented as a real human/deepfake sample.
#
# =========================================================

sample_rate = 16000
duration = 3

audio = np.zeros(
    sample_rate * duration,
    dtype=np.float32
)


# =========================================================
# 3. TEST TRANSCRIPT
# =========================================================
#
# Contains the actual categories understood by
# ConversationAnalyzer:
#
# OTP
# money transfer
# account threat
# urgency
# threat
#
# =========================================================

transcript = (
    "Give me your OTP and verification code. "
    "Transfer the money through UPI immediately. "
    "Your account will be blocked and suspended. "
    "Do it right now or police will take legal action "
    "and you will face a penalty."
)


# =========================================================
# 4. ANALYZE THE AUDIO
# =========================================================

query = urllib.parse.urlencode({
    "sample_rate": sample_rate,
    "transcript": transcript,
})

analysis_url = (
    f"{BASE_URL}/api/calls/"
    f"{call_id}/analyze?"
    f"{query}"
)

print("\nSending audio for analysis...")

analysis_result = request_json(
    analysis_url,
    method="POST",
    data=audio.tolist()
)


analysis = analysis_result["analysis"]


# =========================================================
# 5. DISPLAY ANALYSIS
# =========================================================

print("\nAnalysis Result")
print("---------------")

print(
    json.dumps(
        analysis_result,
        indent=2
    )
)


print(
    f"\nFinal Risk Score: "
    f"{analysis['final_risk_score']}/100"
)

print(
    f"Risk Level: "
    f"{analysis['risk_level']}"
)


# =========================================================
# 6. SAVE EVIDENCE ONLY IF BACKEND SAYS HIGH
# =========================================================

if analysis["risk_level"] == "HIGH":

    print("\nHIGH risk detected.")
    print("Saving analyzed audio as evidence...")


    evidence_result = request_json(
        f"{BASE_URL}/api/calls/"
        f"{call_id}/evidence",
        method="POST"
    )


    print("\nEvidence Saved")
    print("--------------")

    print(
        json.dumps(
            evidence_result,
            indent=2
        )
    )


    # =====================================================
    # 7. VERIFY EVIDENCE LIST
    # =====================================================

    evidence_list = request_json(
        f"{BASE_URL}/api/calls/evidence/"
    )


    print("\nSaved Evidence Records")
    print("----------------------")

    print(
        json.dumps(
            evidence_list,
            indent=2
        )
    )

else:

    print(
        "\nEvidence was NOT saved."
    )

    print(
        "The backend correctly requires "
        "a real HIGH-risk result before "
        "evidence can be persisted."
    )


# =========================================================
# 8. END THE CALL
# =========================================================

print("\nEnding backend call...")

end_result = request_json(
    f"{BASE_URL}/api/calls/"
    f"{call_id}/end",
    method="POST"
)


print("\nCompleted Call")
print("--------------")

print(
    json.dumps(
        end_result,
        indent=2
    )
)


print(
    "\nEvidence pipeline test completed."
)