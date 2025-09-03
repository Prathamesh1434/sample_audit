# Test Cases for AdjustmentTracking_1088847

This document outlines the test cases for the `AdjustmentTracking_1088847` control.

---

### Test Case 1: Happy Path - Approved Low-Impact Adjustment

*   **Description**: This test verifies a standard adjustment that is below the mandatory approval threshold and is properly approved.
*   **Inputs**:
    ```json
    {
      "adjustment_id": "ADJ-2025-09-010",
      "control_name": "User Data Correction",
      "maker_info": {"id": "user_dave", "name": "Dave"},
      "rows_affected": 10,
      "before_after_sample": "--- before\n- ID: 456, Email: test@old.com\n+++ after\n+ ID: 456, Email: test@new.com",
      "approval": {
        "checker_info": {"id": "user_eve", "name": "Eve"},
        "decision": "APPROVED",
        "notes": "Approved."
      }
    }
    ```
    (Assuming `rows_affected_threshold: 100` in config)
*   **Expected Output**:
    ```json
    {
      "status": "APPROVED",
      "reason": "Adjustment approved by checker 'Eve'. Approved.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/AdjustmentTracking_1088847/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `APPROVED`.
    2.  Verify that `control_log.csv` logs the `APPROVED` status.
    3.  Confirm the evidence folder contains `artifact.json` and `adjustment.diff`.

---

### Test Case 2: Failure Case - Mandatory Approval Missing

*   **Description**: This test ensures the control rejects an adjustment when it exceeds the `rows_affected_threshold` and is missing the required approval.
*   **Inputs**:
    ```json
    {
      "adjustment_id": "ADJ-2025-09-011",
      "control_name": "Bulk Data Re-classification",
      "maker_info": {"id": "user_frank", "name": "Frank"},
      "rows_affected": 250,
      "before_after_sample": "--- before\n...multiple rows...\n+++ after\n...multiple rows...",
      "approval": null
    }
    ```
    (Assuming `rows_affected_threshold: 100` in config)
*   **Expected Output**:
    ```json
    {
      "status": "REJECTED",
      "reason": "Approval is mandatory for adjustments affecting more than 100 rows. Adjustment is unapproved.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/AdjustmentTracking_1088847/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `REJECTED`.
    2.  Verify the `reason` message is correct.
    3.  Confirm that `control_log.csv` logs the `REJECTED` status.

---

### Test Case 3: Edge Case - Missing Diff File

*   **Description**: This test verifies that the control rejects any adjustment where the `before_after_sample` is not provided.
*   **Inputs**:
    ```json
    {
      "adjustment_id": "ADJ-2025-09-012",
      "control_name": "Minor Data Tweak",
      "maker_info": {"id": "user_grace", "name": "Grace"},
      "rows_affected": 1,
      "before_after_sample": null,
      "approval": null
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "REJECTED",
      "reason": "Adjustment rejected. Reason: missing_diff. A before/after sample is required.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/AdjustmentTracking_1088847/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `REJECTED`.
    2.  Verify the `reason` message is correct.
    3.  Confirm that the evidence artifact does not contain an `adjustment.diff` file.
