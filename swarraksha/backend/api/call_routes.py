from fastapi import APIRouter, HTTPException
from datetime import datetime, timezone
from pathlib import Path
import json
import uuid

import numpy as np

from audio.feature_extraction import extract_features
from audio.voice_detector import VoiceDetector
from audio.conversation_analyzer import ConversationAnalyzer
from audio.risk_fusion import RiskFusion
from evidence import evidence_service
from challenge import challenge_service


router = APIRouter(
    prefix="/api/calls",
    tags=["Calls"]
)


# =========================================================
# PERSISTENT CALL STORAGE
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

STORAGE_DIR = BASE_DIR / "storage"
CALLS_FILE = STORAGE_DIR / "calls.json"

STORAGE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def load_calls():

    if not CALLS_FILE.exists():
        return {}

    try:

        with open(
            CALLS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, dict):
            return data

    except (json.JSONDecodeError, OSError):
        pass

    return {}


def save_calls(calls):

    with open(
        CALLS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            calls,
            file,
            indent=2
        )


calls = load_calls()


# =========================================================
# ANALYSIS COMPONENTS
# =========================================================

voice_detector = VoiceDetector(
    mode="mock"
)

conversation_analyzer = ConversationAnalyzer()

risk_fusion = RiskFusion(
    voice_weight=0.6,
    conversation_weight=0.4
)


# =========================================================
# TEMPORARY AUDIO STORAGE
# =========================================================

latest_audio_chunks = {}


# =========================================================
# START CALL
# =========================================================

@router.post("/start")
def start_call():

    call_id = str(uuid.uuid4())

    started_at = datetime.now(
        timezone.utc
    ).isoformat()

    call = {
        "call_id": call_id,
        "started_at": started_at,
        "ended_at": None,
        "duration_seconds": None,
        "status": "active",

        "analysis": None,

        "challenge": None,
    }

    calls[call_id] = call

    save_calls(calls)

    return call


# =========================================================
# ANALYZE AUDIO
# =========================================================

@router.post("/{call_id}/analyze")
def analyze_call(
    call_id: str,
    audio: list[float],
    sample_rate: int = 16000,
    transcript: str = ""
):

    call = calls.get(call_id)

    if call is None:

        raise HTTPException(
            status_code=404,
            detail="Call not found"
        )


    if not audio:

        raise HTTPException(
            status_code=400,
            detail="Audio data is empty"
        )


    if sample_rate <= 0:

        raise HTTPException(
            status_code=400,
            detail="Invalid sample rate"
        )


    try:

        # -------------------------------------------------
        # AUDIO → NUMPY
        # -------------------------------------------------

        audio_array = np.asarray(
            audio,
            dtype=np.float32
        )


        # -------------------------------------------------
        # SAVE LATEST ANALYZED AUDIO
        # -------------------------------------------------

        latest_audio_chunks[call_id] = (
            audio_array.copy()
        )


        # -------------------------------------------------
        # STEP 1 — FEATURE EXTRACTION
        # -------------------------------------------------

        features = extract_features(
            audio=audio_array,
            sample_rate=sample_rate
        )


        # -------------------------------------------------
        # STEP 2 — VOICE AUTHENTICITY
        # -------------------------------------------------

        voice_authenticity_score = (
            voice_detector.predict(
                features
            )
        )


        # -------------------------------------------------
        # STEP 3 — CONVERSATION ANALYSIS
        # -------------------------------------------------

        conversation_result = (
            conversation_analyzer.analyze(
                text=transcript,
                duration_seconds=(
                    len(audio_array) /
                    sample_rate
                )
            )
        )


        conversation_risk_score = (
            conversation_result[
                "risk_score"
            ]
        )


        # -------------------------------------------------
        # STEP 4 — RISK FUSION
        # -------------------------------------------------

        fusion_result = risk_fusion.calculate(
            voice_authenticity_score=(
                voice_authenticity_score
            ),
            conversation_risk_score=(
                conversation_risk_score
            )
        )


        # -------------------------------------------------
        # STEP 5 — COMPLETE RESULT
        # -------------------------------------------------

        analysis_result = {

            "voice_features": {

                "spectral_centroid":
                    features[
                        "spectral_centroid"
                    ],

                "spectral_bandwidth":
                    features[
                        "spectral_bandwidth"
                    ],

                "spectral_rolloff":
                    features[
                        "spectral_rolloff"
                    ],

                "zero_crossing_rate":
                    features[
                        "zero_crossing_rate"
                    ],

                "rms_energy":
                    features[
                        "rms_energy"
                    ],

                "pitch_mean":
                    features[
                        "pitch_mean"
                    ],

                "pitch_std":
                    features[
                        "pitch_std"
                    ],
            },


            "voice_authenticity_score":
                fusion_result[
                    "voice_authenticity_score"
                ],


            "voice_risk_score":
                fusion_result[
                    "voice_risk_score"
                ],


            "conversation_risk_score":
                fusion_result[
                    "conversation_risk_score"
                ],


            "final_risk_score":
                fusion_result[
                    "final_risk_score"
                ],


            "final_trust_score":
                fusion_result[
                    "final_trust_score"
                ],


            "risk_level":
                fusion_result[
                    "risk_level"
                ],


            "confidence":
                fusion_result[
                    "confidence"
                ],


            "signal_difference":
                fusion_result[
                    "signal_difference"
                ],


            "matched_indicators":
                conversation_result[
                    "matched_indicators"
                ],


            "speech_rate_wpm":
                conversation_result[
                    "speech_rate_wpm"
                ],
        }


        # -------------------------------------------------
        # STORE ANALYSIS
        # -------------------------------------------------

        call["analysis"] = analysis_result


        # -------------------------------------------------
        # TRIGGER LAYER 2 CHALLENGE
        # -------------------------------------------------
        # For the prototype, every completed Layer 1 analysis
        # starts a challenge-response verification. The actual
        # risk score is NOT modified by this decision.
        if call.get("challenge") is None:

            challenge_result = (
                challenge_service.start_challenge()
            )

            call["challenge"] = {
                **challenge_result,

                "triggered_at":
                    datetime.now(
                        timezone.utc
                    ).isoformat()
            }


        save_calls(calls)


        return {
            "call_id": call_id,
            "analysis": analysis_result,
            "challenge": call.get(
                "challenge"
            )
        }


    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Analysis failed: "
                f"{str(error)}"
            )
        )


# =========================================================
# GET CURRENT CHALLENGE
# =========================================================

@router.get("/{call_id}/challenge")
def get_call_challenge(
    call_id: str
):

    call = calls.get(call_id)

    if call is None:

        raise HTTPException(
            status_code=404,
            detail="Call not found"
        )


    challenge = call.get(
        "challenge"
    )


    if challenge is None:

        raise HTTPException(
            status_code=404,
            detail=(
                "No challenge has been triggered "
                "for this call"
            )
        )


    return {
        "call_id": call_id,
        "challenge": challenge
    }


# =========================================================
# EVALUATE CHALLENGE
# =========================================================

@router.post("/{call_id}/challenge/evaluate")
def evaluate_call_challenge(
    call_id: str,
    response_risk_score: float,
    caller_response: str = ""
):

    call = calls.get(call_id)

    if call is None:
        raise HTTPException(
            status_code=404,
            detail="Call not found"
        )

    challenge = call.get("challenge")

    if challenge is None:
        raise HTTPException(
            status_code=400,
            detail="No challenge is active for this call"
        )

    expected_challenge = str(
        challenge.get("challenge", "")
    ).strip()

    caller_response = str(
        caller_response
    ).strip()

    # Remove spaces so:
    # "4 8 2 7" == "4827"
    expected_normalized = (
        expected_challenge
        .replace(" ", "")
    )

    response_normalized = (
        caller_response
        .replace(" ", "")
    )

    # -----------------------------------------------------
    # CHECK THE ACTUAL NUMBER SPOKEN
    # -----------------------------------------------------

    if not response_normalized:
        result = {
            "state": "failed",
            "result": "FAIL",
            "risk_score": response_risk_score,
            "reason": "NO_RESPONSE"
        }

    elif response_normalized != expected_normalized:
        result = {
            "state": "failed",
            "result": "FAIL",
            "risk_score": response_risk_score,
            "reason": "INCORRECT_RESPONSE",
            "expected": expected_normalized,
            "received": response_normalized
        }

    # -----------------------------------------------------
    # CORRECT NUMBER → CHECK RESPONSE RISK
    # -----------------------------------------------------

    elif response_risk_score >= 70:
        result = {
            "state": "failed",
            "result": "FAIL",
            "risk_score": response_risk_score,
            "reason": "HIGH_RESPONSE_RISK"
        }

    # -----------------------------------------------------
    # CORRECT NUMBER + LOW RISK → PASS
    # -----------------------------------------------------

    else:
        result = {
            "state": "passed",
            "result": "PASS",
            "risk_score": response_risk_score,
            "reason": "CORRECT_RESPONSE"
        }

    challenge.update(result)

    challenge["evaluated_at"] = (
        datetime.now(
            timezone.utc
        ).isoformat()
    )

    save_calls(calls)

    return {
        "call_id": call_id,
        "challenge": challenge
    }

# =========================================================
# SAVE EVIDENCE
# =========================================================

@router.post("/{call_id}/evidence")
def save_call_evidence(
    call_id: str
):

    call = calls.get(call_id)

    if call is None:

        raise HTTPException(
            status_code=404,
            detail="Call not found"
        )


    analysis = call.get(
        "analysis"
    )


    if not analysis:

        raise HTTPException(
            status_code=400,
            detail=(
                "No analysis available "
                "for this call"
            )
        )


    risk_score = float(
        analysis.get(
            "final_risk_score",
            0
        )
    )


    if risk_score < 70:

        raise HTTPException(
            status_code=400,
            detail=(
                "Evidence can only be saved "
                "for HIGH-risk calls."
            )
        )


    audio_array = latest_audio_chunks.get(
        call_id
    )


    if audio_array is None:

        raise HTTPException(
            status_code=404,
            detail=(
                "No analyzed audio segment "
                "is available for this call."
            )
        )


    try:

        audio_bytes = audio_array.astype(
            np.float32
        ).tobytes()


        metadata = (
            evidence_service.save_evidence(
                audio_data=audio_bytes,
                risk_score=risk_score
            )
        )


        return {
            "call_id": call_id,
            "evidence": metadata
        }


    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Evidence save failed: "
                f"{str(error)}"
            )
        )


# =========================================================
# GET ALL EVIDENCE
# =========================================================

@router.get("/evidence/")
def get_all_evidence():

    try:

        return evidence_service.list_evidence()

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Unable to load evidence: "
                f"{str(error)}"
            )
        )


# =========================================================
# GET ONE EVIDENCE
# =========================================================

@router.get("/evidence/{evidence_id}")
def get_evidence(
    evidence_id: str
):

    try:

        result = (
            evidence_service.retrieve_evidence(
                evidence_id
            )
        )


        if result is None:

            raise HTTPException(
                status_code=404,
                detail="Evidence not found"
            )


        return {
            "metadata": result[
                "metadata"
            ]
        }


    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Unable to retrieve evidence: "
                f"{str(error)}"
            )
        )


# =========================================================
# END CALL
# =========================================================

@router.post("/{call_id}/end")
def end_call(
    call_id: str
):

    call = calls.get(call_id)

    if call is None:

        raise HTTPException(
            status_code=404,
            detail="Call not found"
        )


    if call["status"] != "active":

        return call


    ended_at = datetime.now(
        timezone.utc
    )


    started_at = datetime.fromisoformat(
        call["started_at"].replace(
            "Z",
            "+00:00"
        )
    )


    duration_seconds = max(
        0,
        int(
            (
                ended_at - started_at
            ).total_seconds()
        )
    )


    call["ended_at"] = (
        ended_at.isoformat()
    )

    call["duration_seconds"] = (
        duration_seconds
    )

    call["status"] = "completed"


    save_calls(calls)


    return call


# =========================================================
# GET ALL CALLS
# =========================================================

@router.get("/")
def get_calls():

    return list(
        calls.values()
    )


# =========================================================
# GET ONE CALL
# =========================================================

@router.get("/{call_id}")
def get_call(
    call_id: str
):

    call = calls.get(call_id)

    if call is None:

        raise HTTPException(
            status_code=404,
            detail="Call not found"
        )

    return call