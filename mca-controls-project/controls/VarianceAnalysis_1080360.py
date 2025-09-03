# Control: VarianceAnalysis_1080360
# Purpose: To analyze the variance of a metric between two periods and flag significant deviations.
# Inputs: {
#   "metric_name": "Monthly Active Users",
#   "current_period_value": 1150,
#   "previous_period_value": 1000,
#   "rca_provided": false
# }
# Outputs: {
#   "status": "FAIL" | "WARN" | "NONE",
#   "variance_pct": 15.0,
#   "rca_required": true,
#   "run_id": "unique_run_identifier",
#   "artifact_path": "path/to/artifact.json"
# }
# Evidence: {
#   "artifact.json": "Main JSON artifact with variance calculation and results.",
#   "escalation_notice.txt": "If status is FAIL, a notice for the manager.",
#   "rca_request.txt": "If status is FAIL and no RCA is provided, a request for one."
# }

import uuid
import json
from lib.evidence_helpers import create_evidence_metadata, save_evidence_artifact, append_to_control_log

CONTROL_NAME = "VarianceAnalysis_1080360"

def run_VarianceAnalysis_1080360(inputs: dict, config: dict) -> dict:
    """
    Executes the Variance Analysis control logic.
    """
    run_id = str(uuid.uuid4())
    status = "NONE"
    variance_pct = None
    rca_required = False
    summary = ""
    supporting_files = {}

    current_value = inputs.get("current_period_value")
    previous_value = inputs.get("previous_period_value")
    metric_name = inputs.get("metric_name", "unnamed_metric")

    # --- Main Logic ---

    if previous_value is None or current_value is None:
        status = "REJECTED"
        summary = "Invalid input: Missing current or previous period value."
        variance_pct = "not_applicable"
    elif previous_value == 0:
        variance_pct = "not_calculable"
        summary = f"Variance for '{metric_name}' is not calculable because the previous period value was 0."
        # Status remains NONE as this isn't a failure, just a mathematical impossibility.
    else:
        variance_pct = ((current_value - previous_value) / previous_value) * 100
        warn_pct = config.get("thresholds", {}).get("warn_pct")
        fail_pct = config.get("thresholds", {}).get("fail_pct")

        # Handle missing thresholds as per global rules
        if warn_pct is None or fail_pct is None:
             status = "CONFIG_ERROR"
             summary = "Control could not be run. Reason: Missing warn_pct or fail_pct in config/controls.yaml."
             # Set variance to null as per rule 7
             variance_pct = None
        else:
            abs_variance = abs(variance_pct)
            if abs_variance > fail_pct:
                status = "FAIL"
                summary = f"'{metric_name}' variance of {variance_pct:.2f}% exceeded failure threshold of {fail_pct}%."
                if not inputs.get("rca_provided", False):
                    rca_required = True
                    summary += " RCA is required."
                    supporting_files["rca_request.txt"] = f"An RCA is required for the {status} on metric '{metric_name}'."
                else:
                    summary += " RCA was provided."

                # Generate escalation artifact for manager
                supporting_files["escalation_notice.txt"] = f"Managerial Escalation: The metric '{metric_name}' reported a variance of {variance_pct:.2f}%, which is above the failure threshold."

            elif abs_variance > warn_pct:
                status = "WARN"
                summary = f"'{metric_name}' variance of {variance_pct:.2f}% exceeded warning threshold of {warn_pct}%."
            else:
                status = "NONE"
                summary = f"'{metric_name}' variance of {variance_pct:.2f}% is within acceptable limits."

    # --- Evidence Generation ---
    artifact_data = {
        "control_name": CONTROL_NAME,
        "run_id": run_id,
        "status": status,
        "metric_name": metric_name,
        "inputs": inputs,
        "variance_pct": variance_pct if isinstance(variance_pct, str) else f"{variance_pct:.2f}" if variance_pct is not None else None,
        "thresholds_used": config.get("thresholds"),
        "rca_required": rca_required,
        "summary": summary,
        "evidence_metadata": create_evidence_metadata(source="VarianceAnalysis_1080360_run_script")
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
        summary=summary,
        artifact_path=artifact_path
    )

    # --- Return Output ---
    return {
        "status": status,
        "variance_pct": variance_pct,
        "rca_required": rca_required,
        "run_id": run_id,
        "artifact_path": artifact_path
    }
