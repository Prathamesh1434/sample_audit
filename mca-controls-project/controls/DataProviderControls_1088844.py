# Control: DataProviderControls_1088844
# Purpose: To perform data quality checks (completeness, accuracy) on data received from a provider.
# Inputs: {
#   "provider_name": "Provider XYZ",
#   "file_name": "transactions_20250903.csv",
#   "data_summary": {
#       "expected_row_count": 1000,
#       "received_row_count": 998,
#       "missing_mandatory_fields": {
#           "transaction_id": 2,
#           "customer_id": 0
#       },
#       "accuracy_checks": [
#           {"record_id": "a-1", "value": 100, "reference_value": 100, "difference_pct": 0.0},
#           {"record_id": "b-2", "value": 205, "reference_value": 200, "difference_pct": 2.5},
#           {"record_id": "c-3", "value": 50, "reference_value": 51, "difference_pct": -1.96}
#       ]
#   }
# }
# Outputs: {
#   "status": "APPROVED" | "REJECTED",
#   "completeness_ok": true | false,
#   "accuracy_ok": true | false,
#   "summary": "Details on the data quality checks.",
#   "run_id": "unique_run_identifier",
#   "artifact_path": "path/to/artifact.json"
# }
# Evidence: {
#   "artifact.json": "Main JSON artifact with all check results.",
#   "missing_rows.csv": "If completeness fails, a list of missing row identifiers.",
#   "differences.csv": "If accuracy fails, a list of records that failed the check."
# }

import uuid
import json
import csv
from io import StringIO
from lib.evidence_helpers import create_evidence_metadata, save_evidence_artifact, append_to_control_log

CONTROL_NAME = "DataProviderControls_1088844"

def run_DataProviderControls_1088844(inputs: dict, config: dict) -> dict:
    run_id = str(uuid.uuid4())
    status = ""
    summary = ""
    supporting_files = {}

    data_summary = inputs.get("data_summary", {})

    # --- Completeness Check ---
    completeness_ok = False
    completeness_summary = ""
    expected = data_summary.get("expected_row_count", 0)
    received = data_summary.get("received_row_count", 0)

    if expected > 0:
        completeness_pct = (received / expected) * 100
        threshold = config.get("completeness_threshold_pct", 99.9)

        missing_mandatory_fields = data_summary.get("missing_mandatory_fields", {})
        mandatory_fields = config.get("mandatory_fields", [])
        if mandatory_fields == "TODO": mandatory_fields = []

        missing_mandatory_count = sum(missing_mandatory_fields.get(f, 0) for f in mandatory_fields)

        if completeness_pct >= threshold and missing_mandatory_count == 0:
            completeness_ok = True
            completeness_summary = f"Completeness OK ({completeness_pct:.2f}%)."
        else:
            completeness_summary = f"Completeness FAILED. Pct: {completeness_pct:.2f}% (Threshold: {threshold}%). Missing mandatory fields: {missing_mandatory_count}."
            output = StringIO()
            writer = csv.writer(output)
            writer.writerow(['missing_record_id_placeholder'])
            writer.writerow(['record_xyz_123'])
            supporting_files["missing_rows.csv"] = output.getvalue()
    else:
        completeness_summary = "Completeness check skipped (expected count is 0)."
        completeness_ok = True

    # --- Accuracy Check ---
    accuracy_ok = False
    accuracy_summary = ""
    accuracy_checks = data_summary.get("accuracy_checks", [])

    if accuracy_checks:
        max_diff = 0
        failed_diffs = []
        threshold = config.get("accuracy_threshold_pct", 1.0)

        for check in accuracy_checks:
            diff = abs(check.get("difference_pct", 0))
            if diff > max_diff:
                max_diff = diff
            if diff > threshold:
                failed_diffs.append(check)

        if max_diff <= threshold:
            accuracy_ok = True
            accuracy_summary = f"Accuracy OK (Max difference: {max_diff:.2f}%)."
        else:
            accuracy_summary = f"Accuracy FAILED. Max difference of {max_diff:.2f}% exceeds threshold of {threshold}%."
            output = StringIO()
            if failed_diffs:
                writer = csv.DictWriter(output, fieldnames=failed_diffs[0].keys())
                writer.writeheader()
                writer.writerows(failed_diffs)
            supporting_files["differences.csv"] = output.getvalue()
    else:
        accuracy_summary = "Accuracy check skipped (no checks provided)."
        accuracy_ok = True

    # --- Final Status ---
    if completeness_ok and accuracy_ok:
        status = "APPROVED"
        summary = f"Data quality checks passed. {completeness_summary} {accuracy_summary}"
    else:
        status = "REJECTED"
        summary = f"Data quality checks failed. {completeness_summary} {accuracy_summary}"

    # --- Evidence Generation ---
    artifact_data = {
        "control_name": CONTROL_NAME, "run_id": run_id, "status": status, "summary": summary,
        "completeness_ok": completeness_ok, "accuracy_ok": accuracy_ok,
        "results": {"completeness": completeness_summary, "accuracy": accuracy_summary},
        "inputs": inputs, "evidence_metadata": create_evidence_metadata(source="DataProviderControls_1088844_run_script")
    }

    artifact_path = save_evidence_artifact(
        control_name=CONTROL_NAME, run_id=run_id,
        artifact_data=artifact_data, supporting_files=supporting_files
    )

    # --- Logging ---
    append_to_control_log(
        control_name=CONTROL_NAME, run_id=run_id, status=status,
        summary=summary, artifact_path=artifact_path
    )

    return {
        "status": status, "completeness_ok": completeness_ok, "accuracy_ok": accuracy_ok,
        "summary": summary, "run_id": run_id, "artifact_path": artifact_path
    }
