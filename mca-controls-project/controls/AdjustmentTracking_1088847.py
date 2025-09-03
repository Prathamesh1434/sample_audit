# Control: AdjustmentTracking_1088847
# Purpose: To track manual adjustments to data, ensuring they are documented, reviewed, and approved.
# Inputs: {
#   "adjustment_id": "ADJ-2025-09-001",
#   "control_name": "SourceSystem-A Data Feed",
#   "maker_info": {"id": "data_eng_01", "name": "David"},
#   "rows_affected": 5,
#   "before_after_sample": "--- before\n+++ after\n- ID: 123, Value: A\n+ ID: 123, Value: B",
#   "approval": {"checker_info": {"id": "data_mgr_01", "name": "Eve"}, "decision": "APPROVED", "notes": "Approved for data correction."} # Can be null
# }
# Outputs: {
#   "status": "APPROVED" | "REJECTED" | "PENDING_REVIEW",
#   "reason": "Details on the status.",
#   "run_id": "unique_run_identifier",
#   "artifact_path": "path/to/artifact.json"
# }
# Evidence: {
#   "artifact.json": "Main JSON artifact with adjustment details.",
#   "adjustment.diff": "The provided diff file showing before/after state."
# }

import uuid
import json
from lib.evidence_helpers import create_evidence_metadata, save_evidence_artifact, append_to_control_log

CONTROL_NAME = "AdjustmentTracking_1088847"

def run_AdjustmentTracking_1088847(inputs: dict, config: dict) -> dict:
    """
    Executes the Adjustment Tracking control logic.
    """
    run_id = str(uuid.uuid4())
    status = ""
    reason = ""
    supporting_files = {}

    maker_info = inputs.get("maker_info")
    approval = inputs.get("approval")
    rows_affected = inputs.get("rows_affected", 0)
    before_after_sample = inputs.get("before_after_sample")

    # --- Input Validation ---
    if not before_after_sample:
        status = "REJECTED"
        reason = "Adjustment rejected. Reason: missing_diff. A before/after sample is required."
    elif not maker_info or "id" not in maker_info:
        status = "REJECTED"
        reason = "Adjustment rejected. Reason: Missing maker_info."
    else:
        # --- Approval Logic ---
        threshold = config.get("rows_affected_threshold")
        is_approval_mandatory = threshold is not None and rows_affected > threshold

        if approval is None:
            if is_approval_mandatory:
                status = "REJECTED"
                reason = f"Approval is mandatory for adjustments affecting more than {threshold} rows. Adjustment is unapproved."
            else:
                status = "PENDING_REVIEW"
                reason = "Adjustment is awaiting review."
        else:
            checker_info = approval.get("checker_info")
            if not checker_info or "id" not in checker_info:
                 status = "REJECTED"
                 reason = "Invalid approval format: Missing checker_info."
            elif checker_info.get("id") == maker_info.get("id"):
                status = "REJECTED"
                reason = "Maker and Checker cannot be the same person."
            else:
                decision = approval.get("decision", "").upper()
                if decision == "APPROVED":
                    status = "APPROVED"
                    reason = f"Adjustment approved by checker '{checker_info.get('name', 'N/A')}'. " + approval.get('notes', '')
                elif decision == "REJECTED":
                    status = "REJECTED"
                    reason = f"Adjustment rejected by checker '{checker_info.get('name', 'N/A')}'. " + approval.get('notes', '')
                else:
                    status = "REJECTED"
                    reason = f"Invalid checker decision: '{approval.get('decision')}'."

    # --- Evidence Generation ---
    if before_after_sample:
        supporting_files["adjustment.diff"] = before_after_sample

    artifact_data = {
        "control_name": CONTROL_NAME,
        "run_id": run_id,
        "status": status,
        "reason": reason,
        "inputs": inputs,
        "config_used": config,
        "evidence_metadata": create_evidence_metadata(source="AdjustmentTracking_1088847_run_script")
    }

    artifact_path = save_evidence_artifact(
        control_name=CONTROL_NAME,
        run_id=run_id,
        artifact_data=artifact_data,
        supporting_files=supporting_files
    )

    # --- Logging ---
    append_to_control_log(
        control_name=CONTROL_NAME,
        run_id=run_id,
        status=status,
        summary=reason,
        artifact_path=artifact_path
    )

    # --- Return Output ---
    return {
        "status": status,
        "reason": reason,
        "run_id": run_id,
        "artifact_path": artifact_path
    }
