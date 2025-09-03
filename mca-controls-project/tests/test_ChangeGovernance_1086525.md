# Test Cases for ChangeGovernance_1086525

This document outlines the test cases for the `ChangeGovernance_1086525` control.

---

### Test Case 1: Happy Path - Successful Change Request and Approval

This test involves two separate calls to the control function to simulate the lifecycle of a change request.

*   **Part 1: Initial Submission**
    *   **Description**: A developer submits a valid change request.
    *   **Inputs**:
        ```json
        {
          "change_request_id": "CR-2025-015",
          "maker_details": {"id": "dev_gina", "name": "Gina"},
          "requested_diffs": "-    warn_pct: 10.0\n+    warn_pct: 12.5",
          "submission_timestamp": "2025-09-03T10:00:00Z",
          "checker_approval": null
        }
        ```
    *   **Expected Output**:
        ```json
        {
          "status": "PENDING_REVIEW",
          "summary": "Change request CR-2025-015 submitted and is pending review.",
          "run_id": "<some_uuid>",
          "artifact_path": "audit_evidence/ChangeGovernance_1086525/<some_uuid>/artifact.json"
        }
        ```
    *   **Verification**:
        1.  Check that the output `status` is `PENDING_REVIEW`.
        2.  Verify the evidence folder contains `artifact.json` and `change_request_CR-2025-015.json`.

*   **Part 2: Checker Approval**
    *   **Description**: A different user approves the pending change request.
    *   **Inputs**:
        ```json
        {
          "change_request_id": "CR-2025-015",
          "maker_details": {"id": "dev_gina", "name": "Gina"},
          "requested_diffs": "-    warn_pct: 10.0\n+    warn_pct: 12.5",
          "submission_timestamp": "2025-09-03T10:00:00Z",
          "checker_approval": {
            "checker_details": {"id": "mgr_hank", "name": "Hank"},
            "decision": "APPROVED",
            "notes": "Change is acceptable."
          }
        }
        ```
    *   **Expected Output**:
        ```json
        {
          "status": "APPROVED",
          "summary": "Change request CR-2025-015 was approved and applied successfully.",
          "run_id": "<some_uuid>",
          "artifact_path": "audit_evidence/ChangeGovernance_1086525/<some_uuid>/artifact.json"
        }
        ```
    *   **Verification**:
        1.  Check that the output `status` is `APPROVED`.
        2.  Verify the evidence folder contains `pre_change_controls.yaml` and `post_change_controls.yaml`.
        3.  Manually inspect `config/controls.yaml` to confirm the change was applied.

---

### Test Case 2: Failure Case - Apply Fails

*   **Description**: This test ensures the control correctly handles a scenario where a change is approved but the patch fails to apply, and that the original config is restored.
*   **Inputs**:
    ```json
    {
      "change_request_id": "CR-2025-016",
      "maker_details": {"id": "dev_irene", "name": "Irene"},
      "requested_diffs": "-    non_existent_key: 10\n+    non_existent_key: 20",
      "submission_timestamp": "2025-09-03T11:00:00Z",
      "checker_approval": {
        "checker_details": {"id": "mgr_hank", "name": "Hank"},
        "decision": "APPROVED",
        "notes": "Approving this."
      }
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "APPROVED_APPLY_FAILED",
      "summary": "Change was approved, but failed to apply. Error: ...",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/ChangeGovernance_1086525/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `APPROVED_APPLY_FAILED`.
    2.  Verify that `config/controls.yaml` has not been modified (i.e., it was successfully restored).
    3.  Check that the log entry reflects the `APPROVED_APPLY_FAILED` status.
