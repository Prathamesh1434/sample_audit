# mca-controls-project/lib/evidence_helpers.py

import json
import csv
import os
from datetime import datetime
from pathlib import Path

# Define project-level constants for paths
# This makes the paths consistent and easy to change later if needed.
AUDIT_EVIDENCE_PATH = Path('audit_evidence')
CONTROL_LOG_PATH = Path('control_log.csv')
TIMESTAMP_LOG_PATH = Path('timestamp_log.csv')

# Ensure the base directory for evidence exists.
AUDIT_EVIDENCE_PATH.mkdir(parents=True, exist_ok=True)

def get_timestamp() -> str:
    """
    Returns the current timestamp in ISO 8601 format (UTC).
    """
    return datetime.utcnow().isoformat() + "Z"

def create_evidence_metadata(source: str, collected_by: str = "Jules") -> dict:
    """
    Creates a standard metadata block for an evidence artifact.

    Args:
        source (str): The origin of the data or the system being checked.
        collected_by (str): The name of the agent or process collecting the evidence.

    Returns:
        dict: A dictionary containing the evidence metadata.
    """
    return {
        "source": source,
        "collected_by": collected_by,
        "collected_at": get_timestamp()
    }

def save_evidence_artifact(control_name: str, run_id: str, artifact_data: dict, supporting_files: dict = None) -> str:
    """
    Saves the primary JSON artifact and any supporting files for a control run.
    The main artifact is named `artifact.json`.

    Args:
        control_name (str): The name of the control (e.g., 'MakerChecker_1088845').
        run_id (str): A unique identifier for this specific run, used for folder naming.
        artifact_data (dict): The main dictionary to be saved as artifact.json.
        supporting_files (dict, optional): A dictionary where keys are filenames
                                          (e.g., 'diff.txt') and values are the file content (as strings).

    Returns:
        str: The path to the primary saved artifact JSON file.
    """
    # Create a unique directory for this specific control run
    evidence_dir = AUDIT_EVIDENCE_PATH / control_name / run_id
    evidence_dir.mkdir(parents=True, exist_ok=True)

    # Save the main artifact.json
    artifact_path = evidence_dir / 'artifact.json'
    with open(artifact_path, 'w') as f:
        json.dump(artifact_data, f, indent=4)

    # Save any supporting files
    if supporting_files:
        for filename, content in supporting_files.items():
            file_path = evidence_dir / filename
            with open(file_path, 'w') as f:
                f.write(content)

    return str(artifact_path)


def append_to_control_log(control_name: str, run_id: str, status: str, summary: str, artifact_path: str):
    """
    Appends a new entry to the global control_log.csv.

    Args:
        control_name (str): The name of the control.
        run_id (str): A unique identifier for the control run.
        status (str): The final status of the control run.
        summary (str): A brief summary of the outcome.
        artifact_path (str): The path to the saved evidence artifact.
    """
    fieldnames = [
        "timestamp", "control_name", "run_id", "status", "summary", "artifact_path"
    ]

    log_entry = {
        "timestamp": get_timestamp(),
        "control_name": control_name,
        "run_id": run_id,
        "status": status,
        "summary": summary,
        "artifact_path": artifact_path
    }

    file_exists = CONTROL_LOG_PATH.is_file()

    with open(CONTROL_LOG_PATH, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(log_entry)

def append_to_timestamp_log(provider_name: str, file_name: str, expected_time: str, actual_time: str, delay_minutes: float):
    """
    Appends a new entry to the timestamp_log.csv.
    """
    fieldnames = [
        "log_timestamp", "provider_name", "file_name", "expected_time", "actual_time", "delay_minutes"
    ]

    log_entry = {
        "log_timestamp": get_timestamp(),
        "provider_name": provider_name,
        "file_name": file_name,
        "expected_time": expected_time,
        "actual_time": actual_time if actual_time else "N/A",
        "delay_minutes": f"{delay_minutes:.2f}" if delay_minutes is not None else "N/A"
    }

    file_exists = TIMESTAMP_LOG_PATH.is_file()

    with open(TIMESTAMP_LOG_PATH, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(log_entry)
