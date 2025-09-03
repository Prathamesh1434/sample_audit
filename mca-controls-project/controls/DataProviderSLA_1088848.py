# Control: DataProviderSLA_1088848
# Purpose: To monitor the timeliness of data deliveries from third-party providers against their SLAs.
# Inputs: {
#   "provider_info": {"id": "prov_abc", "name": "Provider ABC"},
#   "provider_file_name": "daily_feed_20250903.csv",
#   "expected_time": "2025-09-03T08:00:00Z",
#   "actual_time": "2025-09-03T08:45:10Z" # Can be null if file not received
# }
# Outputs: {
#   "status": "WITHIN_SLA" | "BREACHED_SLA" | "MISSED",
#   "within_sla": true | false,
#   "delay_minutes": 45.17,
#   "run_id": "unique_run_identifier",
#   "artifact_path": "path/to/artifact.json"
# }
# Evidence: {
#   "artifact.json": "Main JSON artifact with SLA calculation.",
#   "timestamp_log.csv": "A log of all provider file timestamps."
# }

import uuid
import json
from datetime import datetime, timezone
from lib.evidence_helpers import (
    create_evidence_metadata,
    save_evidence_artifact,
    append_to_control_log,
    append_to_timestamp_log
)

CONTROL_NAME = "DataProviderSLA_1088848"

def parse_time(time_str: str) -> datetime:
    """Helper to parse ISO 8601 timestamps."""
    if time_str.upper().endswith('Z'):
        time_str = time_str[:-1] + '+00:00'
    return datetime.fromisoformat(time_str)

def run_DataProviderSLA_1088848(inputs: dict, config: dict) -> dict:
    """
    Executes the Data Provider SLA control logic.
    """
    run_id = str(uuid.uuid4())
    status = ""
    summary = ""
    delay_minutes = None
    within_sla = None

    provider_info = inputs.get("provider_info", {})
    provider_name = provider_info.get("name", "Unknown Provider")
    file_name = inputs.get("provider_file_name")
    expected_time_str = inputs.get("expected_time")
    actual_time_str = inputs.get("actual_time")

    if not actual_time_str:
        status = "MISSED"
        within_sla = False
        summary = f"File '{file_name}' from '{provider_name}' was not received."
    else:
        try:
            expected_time = parse_time(expected_time_str)
            actual_time = parse_time(actual_time_str)

            delay = actual_time - expected_time
            delay_minutes = delay.total_seconds() / 60

            sla_threshold = config.get("sla_delay_minutes")

            if sla_threshold is None:
                status = "CONFIG_ERROR"
                summary = "SLA check could not be performed. Reason: Missing sla_delay_minutes in config."
                within_sla = None
            elif delay_minutes <= sla_threshold:
                status = "WITHIN_SLA"
                within_sla = True
                summary = f"File '{file_name}' from '{provider_name}' was received within SLA. Delay: {delay_minutes:.2f} mins."
            else:
                status = "BREACHED_SLA"
                within_sla = False
                summary = f"File '{file_name}' from '{provider_name}' breached SLA by {delay_minutes - sla_threshold:.2f} mins. Total delay: {delay_minutes:.2f} mins."

        except (ValueError, TypeError) as e:
            status = "REJECTED"
            summary = f"Invalid input: Could not parse time strings. Error: {e}"
            within_sla = None

    # --- Logging to timestamp_log.csv ---
    append_to_timestamp_log(
        provider_name=provider_name,
        file_name=file_name,
        expected_time=expected_time_str,
        actual_time=actual_time_str,
        delay_minutes=delay_minutes
    )

    # --- Evidence Generation ---
    artifact_data = {
        "control_name": CONTROL_NAME,
        "run_id": run_id,
        "status": status,
        "summary": summary,
        "within_sla": within_sla,
        "delay_minutes": f"{delay_minutes:.2f}" if delay_minutes is not None else "N/A",
        "inputs": inputs,
        "config_used": config,
        "evidence_metadata": create_evidence_metadata(source="DataProviderSLA_1088848_run_script")
    }

    artifact_path = save_evidence_artifact(
        control_name=CONTROL_NAME,
        run_id=run_id,
        artifact_data=artifact_data
    )

    # --- Main Control Logging ---
    log_status_map = {
        "WITHIN_SLA": "APPROVED",
        "BREACHED_SLA": "REJECTED",
        "MISSED": "MISSED",
        "CONFIG_ERROR": "REJECTED",
        "REJECTED": "REJECTED"
    }
    log_status = log_status_map.get(status, "REJECTED")

    append_to_control_log(
        control_name=CONTROL_NAME,
        run_id=run_id,
        status=log_status,
        summary=summary,
        artifact_path=artifact_path
    )

    # --- Return Output ---
    return {
        "status": status,
        "within_sla": within_sla,
        "delay_minutes": delay_minutes,
        "run_id": run_id,
        "artifact_path": artifact_path
    }
