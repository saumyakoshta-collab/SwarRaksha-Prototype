import os
import json
import base64
from datetime import datetime
from cryptography.fernet import Fernet


# --------------------------------------------------
# Storage locations
# --------------------------------------------------

EVIDENCE_DIR = "saved_evidence"
METADATA_FILE = os.path.join(EVIDENCE_DIR, "evidence_metadata.json")
KEY_FILE = os.path.join(EVIDENCE_DIR, "encryption.key")


# --------------------------------------------------
# Setup
# --------------------------------------------------

def setup_storage():
    """
    Create evidence storage and encryption key
    if they do not already exist.
    """

    os.makedirs(EVIDENCE_DIR, exist_ok=True)

    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()

        with open(KEY_FILE, "wb") as file:
            file.write(key)

    if not os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "w") as file:
            json.dump([], file)


def load_key():
    """
    Load the encryption key.
    """

    with open(KEY_FILE, "rb") as file:
        return file.read()


# --------------------------------------------------
# Save evidence
# --------------------------------------------------

def save_evidence(audio_data, risk_score):
    """
    Encrypt and save a high-risk audio segment.

    Parameters:
        audio_data: raw audio bytes
        risk_score: computed final risk score

    Returns:
        metadata describing the saved evidence
    """

    setup_storage()

    key = load_key()
    cipher = Fernet(key)

    encrypted_audio = cipher.encrypt(audio_data)

    evidence_id = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    audio_filename = f"evidence_{evidence_id}.enc"

    audio_path = os.path.join(
        EVIDENCE_DIR,
        audio_filename
    )

    with open(audio_path, "wb") as file:
        file.write(encrypted_audio)

    metadata = {
        "evidence_id": evidence_id,
        "timestamp": datetime.now().isoformat(),
        "risk_score": round(float(risk_score), 2),
        "risk_level": "HIGH",
        "encrypted": True,
        "filename": audio_filename
    }

    with open(METADATA_FILE, "r") as file:
        records = json.load(file)

    records.append(metadata)

    with open(METADATA_FILE, "w") as file:
        json.dump(records, file, indent=4)

    return metadata


# --------------------------------------------------
# List evidence
# --------------------------------------------------

def list_evidence():
    """
    Return metadata for all saved evidence.
    """

    setup_storage()

    with open(METADATA_FILE, "r") as file:
        return json.load(file)


# --------------------------------------------------
# Retrieve and decrypt evidence
# --------------------------------------------------

def retrieve_evidence(evidence_id):
    """
    Retrieve and decrypt a specific evidence entry.
    """

    setup_storage()

    records = list_evidence()

    record = next(
        (
            item for item in records
            if item["evidence_id"] == evidence_id
        ),
        None
    )

    if record is None:
        return None

    audio_path = os.path.join(
        EVIDENCE_DIR,
        record["filename"]
    )

    if not os.path.exists(audio_path):
        return None

    with open(audio_path, "rb") as file:
        encrypted_audio = file.read()

    key = load_key()
    cipher = Fernet(key)

    decrypted_audio = cipher.decrypt(encrypted_audio)

    return {
        "metadata": record,
        "audio_data": decrypted_audio
    }