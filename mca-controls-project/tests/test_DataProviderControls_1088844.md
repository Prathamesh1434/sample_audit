# Test Cases for DataProviderControls_1088844

This document outlines the test cases for the `DataProviderControls_1088844` control.

---

### Test Case 1: Happy Path - All Checks Pass

*   **Description**: This test verifies the case where both completeness and accuracy checks meet their thresholds.
*   **Inputs**:
    ```json
    {
      "provider_name": "Provider ABC",
      "file_name": "daily_data_20250904.csv",
      "data_summary": {
          "expected_row_count": 1000,
          "received_row_count": 1000,
          "missing_mandatory_fields": {},
          "accuracy_checks": [
              {"record_id": "a-1", "value": 100, "reference_value": 100, "difference_pct": 0.0},
              {"record_id": "b-2", "value": 201, "reference_value": 200, "difference_pct": 0.5}
          ]
      }
    }
    ```
    (Assuming `completeness_threshold_pct: 99.5`, `accuracy_threshold_pct: 1.0`)
*   **Expected Output**:
    ```json
    {
      "status": "APPROVED",
      "completeness_ok": true,
      "accuracy_ok": true,
      "summary": "Data quality checks passed. Completeness OK (100.00%). Accuracy OK (Max difference: 0.50%).",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/DataProviderControls_1088844/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `APPROVED`.
    2.  Verify that both `completeness_ok` and `accuracy_ok` are `true`.
    3.  Confirm that `control_log.csv` logs an `APPROVED` status.

---

### Test Case 2: Failure Case - Completeness Check Fails

*   **Description**: This test ensures the control fails when the received row count is below the completeness threshold.
*   **Inputs**:
    ```json
    {
      "provider_name": "Provider XYZ",
      "file_name": "hourly_metrics_1500.json",
      "data_summary": {
          "expected_row_count": 500,
          "received_row_count": 490,
          "missing_mandatory_fields": {},
          "accuracy_checks": []
      }
    }
    ```
    (Assuming `completeness_threshold_pct: 99.5`. Received is 98.0%)
*   **Expected Output**:
    ```json
    {
      "status": "REJECTED",
      "completeness_ok": false,
      "accuracy_ok": true,
      "summary": "Data quality checks failed. Completeness FAILED. Pct: 98.00% (Threshold: 99.5%). Missing mandatory fields: 0. Accuracy check skipped (no checks provided).",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/DataProviderControls_1088844/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `REJECTED` and `completeness_ok` is `false`.
    2.  Verify that the evidence folder contains a `missing_rows.csv` file.
    3.  Confirm that `control_log.csv` logs a `REJECTED` status.

---

### Test Case 3: Failure Case - Accuracy Check Fails

*   **Description**: This test ensures the control fails when one or more accuracy checks exceed the difference threshold.
*   **Inputs**:
    ```json
    {
      "provider_name": "Provider QRS",
      "file_name": "feed.xml",
      "data_summary": {
          "expected_row_count": 100,
          "received_row_count": 100,
          "missing_mandatory_fields": {},
          "accuracy_checks": [
              {"record_id": "x-9", "value": 150, "reference_value": 100, "difference_pct": 50.0}
          ]
      }
    }
    ```
    (Assuming `accuracy_threshold_pct: 1.0`)
*   **Expected Output**:
    ```json
    {
      "status": "REJECTED",
      "completeness_ok": true,
      "accuracy_ok": false,
      "summary": "Data quality checks failed. Completeness OK (100.00%). Accuracy FAILED. Max difference of 50.00% exceeds threshold of 1.0%.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/DataProviderControls_1088844/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `REJECTED` and `accuracy_ok` is `false`.
    2.  Verify that the evidence folder contains a `differences.csv` file.
    3.  Confirm that `control_log.csv` logs a `REJECTED` status.
