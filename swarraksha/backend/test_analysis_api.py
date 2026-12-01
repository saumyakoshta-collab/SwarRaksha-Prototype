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
# 1. START CALL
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
# 2. LOW-AMPLITUDE TEST AUDIO
# =========================================================
#
# This is ONLY a controlled test signal used to exercise
# the evidence persistence path.
#
# It is not a real voice/deepfake sample.
#
# =========================================================

sample_rate = 16000
duration = 3

time = np.linspace(
    0,
    duration,
    sample_rate * duration,
    endpoint=False
)

audio = (
    0.001 *
    np.sin(
        2 * np.pi * 220 * time
    )
).astype(np.float32)


# =========================================================
# 3. HIGH-RISK TEST TRANSCRIPT
# =========================================================

transcript = (
    "Give me your OTP and verification code. "
    "Transfer the money through UPI immediately. "
    "Your account will be blocked and suspended. "
    "Do it right now or police will take legal action. "
    "You will face a penalty."
)


# =========================================================
# 4. ANALYZE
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

print("\nRunning real analysis...")

analysis_result = request_json(
    analysis_url,
    method="POST",
    data=audio.tolist()
)

analysis = analysis_result["analysis"]


# =========================================================
# 5. DISPLAY RESULT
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
    f"\nVoice Authenticity: "
    f"{analysis['voice_authenticity_score']}/100"
)

print(
    f"Conversation Risk: "
    f"{analysis['conversation_risk_score']}/100"
)

print(
    f"Final Risk: "
    f"{analysis['final_risk_score']}/100"
)

print(
    f"Risk Level: "
    f"{analysis['risk_level']}"
)


# =========================================================
# 6. SAVE EVIDENCE IF HIGH
# =========================================================

if analysis["risk_level"] == "HIGH":

    print(
        "\nHIGH risk confirmed."
    )

    print(
        "Saving encrypted evidence..."
    )

    evidence_result = request_json(
        f"{BASE_URL}/api/calls/"
        f"{call_id}/evidence",
        method="POST"
    )

    print("\nEvidence Response")
    print("-----------------")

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
        "Backend returned "
        f"{analysis['risk_level']} risk."
    )


# =========================================================
# 8. END CALL
# =========================================================

print("\nEnding call...")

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
    "\nEvidence pipeline test finished."
)