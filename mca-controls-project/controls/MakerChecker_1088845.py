# Control: MakerChecker_1088845
# Purpose: Ensures that any action is reviewed by a second person (checker) before it is finalized.
# Inputs: {
#   "maker_details": {"id": "user_a", "name": "Alice"},
#   "checker_details": {"id": "user_b", "name": "Bob", "decision": "APPROVED" | "REJECTED", "notes": "Optional notes"}, # Can be null
#   "action_details": {"type": "CREATE_USER", "payload": {"username": "new_user"}},
#   "associated_evidence": {"request_ticket": "REQ-123", "approval_email_id": "email-abc"} # Example evidence
# }
# Outputs: {
#   "status": "APPROVED" | "REJECTED" | "PENDING_REVIEW",
#   "reason": "Details on the status",
#   "run_id": "unique_run_identifier",
#   "artifact_path": "path/to/artifact.json"
# }
# Evidence: {
#   "artifact.json": "The main JSON artifact with all details of the run.",
#   "maker_submission.json": "A copy of the original input from the maker."
# }

import uuid
import json
from lib.evidence_helpers import create_evidence_metadata, save_evidence_artifact, append_to_control_log

CONTROL_NAME = "MakerChecker_1088845"

def run_MakerChecker_1088845(inputs: dict, config: dict) -> dict:
    """
    Executes the Maker-Checker control logic.

    Args:
        inputs (dict): A dictionary containing the details of the action and review.
        config (dict): A dictionary containing configuration for this control.

    Returns:
        dict: A dictionary with the results of the control execution.
    """
    run_id = str(uuid.uuid4())
    status = ""
    reason = ""

    maker_details = inputs.get("maker_details")
    checker_details = inputs.get("checker_details")

    # Basic validation
    if not maker_details or "id" not in maker_details:
        status = "REJECTED"
        reason = "Invalid input: Missing maker details."

    # Main logic based on checker's presence and decision
    elif checker_details is None:
        status = "PENDING_REVIEW"
        reason = "Action is awaiting review from a checker."

    elif checker_details.get("id") == maker_details.get("id"):
        status = "REJECTED"
        reason = "Maker and Checker cannot be the same person."

    else:
        decision = checker_details.get("decision", "").upper()
        if decision == "APPROVED":
            status = "APPROVED"
            reason = f"Action approved by checker '{checker_details.get('name', 'N/A')}'. " + checker_details.get('notes', '')
        elif decision == "REJECTED":
            status = "REJECTED"
            reason = f"Action rejected by checker '{checker_details.get('name', 'N/A')}'. " + checker_details.get('notes', '')
        else:
            status = "REJECTED"
            reason = f"Invalid checker decision: '{checker_details.get('decision')}'. Decision must be 'APPROVED' or 'REJECTED'."

    # --- Evidence Generation ---

    # Create the main artifact data
    artifact_data = {
        "control_name": CONTROL_NAME,
        "run_id": run_id,
        "status": status,
        "reason": reason,
        "inputs": inputs, # Include the original inputs for traceability
        "config_used": config,
        "evidence_metadata": create_evidence_metadata(source="MakerChecker_1088845_run_script")
    }

    # Define supporting files
    supporting_files = {
        "maker_submission.json": json.dumps(inputs, indent=4)
    }

    # Save the evidence artifact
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
