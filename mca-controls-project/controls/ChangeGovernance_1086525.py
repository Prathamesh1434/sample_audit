# Control: ChangeGovernance_1086525
# Purpose: To govern changes to critical configuration files (e.g., controls.yaml) through a formal review and approval process.
# Inputs: {
#   "change_request_id": "CR-2025-015",
#   "maker_details": {"id": "dev_01", "name": "Gina"},
#   "requested_diffs": "--- a/config/controls.yaml\n+++ b/config/controls.yaml\n-    warn_pct: 10.0\n+    warn_pct: 12.0",
#   "submission_timestamp": "2025-09-03T10:00:00Z",
#   "checker_approval": null # OR {"checker_details": {...}, "decision": "...", "notes": "..."}
# }
# Outputs: {
#   "status": "PENDING_REVIEW" | "PENDING_ESCALATION" | "REJECTED" | "APPROVED" | "APPROVED_APPLY_FAILED",
#   "summary": "Details on the status.",
#   "run_id": "unique_run_identifier",
#   "artifact_path": "path/to/artifact.json"
# }
# Evidence: {
#   "artifact.json": "Main JSON artifact for this specific run/state change.",
#   "change_request_CR-2025-015.json": "Immutable record of the initial change request.",
#   "pre_change_controls.yaml": "Snapshot of the config file before applying the change.",
#   "post_change_controls.yaml": "Snapshot of the config file after applying the change.",
#   "escalation_notice.txt": "Notice generated if review SLA is breached."
# }

import uuid
import json
import os
from datetime import datetime, timezone, timedelta
from lib.evidence_helpers import create_evidence_metadata, save_evidence_artifact, append_to_control_log

CONTROL_NAME = "ChangeGovernance_1086525"
# NOTE: The path is relative to the project root where the runner would be.
CONFIG_FILE_PATH = "mca-controls-project/config/controls.yaml"

def apply_yaml_changes(diff: str, current_yaml_content: str) -> str:
    """
    A simplified function to apply changes to a YAML file.
    This is a placeholder for a real, robust diff/patch utility.
    This simulation just finds a line to remove and a line to add.
    """
    lines_to_remove = [line[1:].strip() for line in diff.split('\n') if line.startswith('-')]
    lines_to_add = [line[1:].strip() for line in diff.split('\n') if line.startswith('+')]

    if not lines_to_remove or not lines_to_add:
        raise ValueError("Invalid diff format for simulation. Must contain at least one '-' and one '+' line.")

    new_content = current_yaml_content
    for line in lines_to_remove:
        if line in new_content:
            corresponding_add = lines_to_add.pop(0)
            new_content = new_content.replace(line, corresponding_add, 1) # Replace only the first instance
        else:
            raise ValueError(f"Line to remove '{line}' not found in the config file.")

    return new_content

def run_ChangeGovernance_1086525(inputs: dict, config: dict) -> dict:
    run_id = str(uuid.uuid4())
    status = ""
    summary = ""
    supporting_files = {}

    change_request_id = inputs.get("change_request_id")
    maker_details = inputs.get("maker_details")
    checker_approval = inputs.get("checker_approval")

    # --- Initial Submission Logic ---
    if checker_approval is None:
        immutable_request_filename = f"change_request_{change_request_id}.json"
        supporting_files[immutable_request_filename] = json.dumps(inputs, indent=4)

        submission_time_str = inputs.get("submission_timestamp", "")
        sla_hours = config.get("sla_review_hours", 48)
        try:
            submission_time = datetime.fromisoformat(submission_time_str.replace('Z', '+00:00'))
            sla_breached = datetime.now(timezone.utc) > (submission_time + timedelta(hours=sla_hours))
        except (TypeError, ValueError):
            sla_breached = False

        if sla_breached:
            status = "PENDING_ESCALATION"
            summary = f"Change request {change_request_id} has breached the {sla_hours}-hour review SLA."
            supporting_files["escalation_notice.txt"] = summary
        else:
            status = "PENDING_REVIEW"
            summary = f"Change request {change_request_id} submitted and is pending review."

    # --- Review and Approval Logic ---
    else:
        checker_details = checker_approval.get("checker_details")
        if not checker_details or checker_details.get("id") == maker_details.get("id"):
            status = "REJECTED"
            summary = "Change rejected. Checker cannot be the same as the maker."
        elif checker_approval.get("decision", "").upper() == "REJECTED":
            status = "REJECTED"
            summary = f"Change request {change_request_id} was rejected by the checker."
        elif checker_approval.get("decision", "").upper() == "APPROVED":
            pre_change_content = ""
            try:
                with open(CONFIG_FILE_PATH, 'r') as f:
                    pre_change_content = f.read()
                supporting_files["pre_change_controls.yaml"] = pre_change_content

                diff = inputs.get("requested_diffs")
                new_yaml_content = apply_yaml_changes(diff, pre_change_content)

                with open(CONFIG_FILE_PATH, 'w') as f:
                    f.write(new_yaml_content)

                supporting_files["post_change_controls.yaml"] = new_yaml_content
                status = "APPROVED"
                summary = f"Change request {change_request_id} was approved and applied successfully."
            except Exception as e:
                status = "APPROVED_APPLY_FAILED"
                summary = f"Change was approved, but failed to apply. Error: {e}"
                if pre_change_content:
                    with open(CONFIG_FILE_PATH, 'w') as f:
                        f.write(pre_change_content)

    # --- Evidence and Logging ---
    artifact_data = {
        "control_name": CONTROL_NAME, "run_id": run_id, "change_request_id": change_request_id,
        "status": status, "summary": summary, "inputs": inputs,
        "evidence_metadata": create_evidence_metadata(source="ChangeGovernance_1086525_run_script")
    }

    artifact_path = save_evidence_artifact(
        control_name=CONTROL_NAME, run_id=run_id,
        artifact_data=artifact_data, supporting_files=supporting_files
    )

    append_to_control_log(
        control_name=CONTROL_NAME, run_id=run_id,
        status=status, summary=summary, artifact_path=artifact_path
    )

    return {
        "status": status, "summary": summary, "run_id": run_id, "artifact_path": artifact_path
    }
