# Test Cases for VarianceAnalysis_1080360

This document outlines the test cases for the `VarianceAnalysis_1080360` control.

---

### Test Case 1: Happy Path - Variance within WARN band

*   **Description**: This test verifies that the control correctly identifies a variance that is above the warning threshold but below the failure threshold.
*   **Inputs**:
    ```json
    {
      "metric_name": "User Churn Rate",
      "current_period_value": 5.5,
      "previous_period_value": 5.0,
      "rca_provided": false
    }
    ```
    (Assuming `warn_pct: 8.0`, `fail_pct: 20.0` from config. Variance is 10.0%)
*   **Expected Output**:
    ```json
    {
      "status": "WARN",
      "variance_pct": 10.0,
      "rca_required": false,
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/VarianceAnalysis_1080360/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `WARN`.
    2.  Verify that `control_log.csv` has a new entry with the `WARN` status.
    3.  Confirm the evidence artifact is created and shows the correct variance calculation.

---

### Test Case 2: Failure Case - Variance exceeds FAIL threshold

*   **Description**: This test ensures the control flags a failure when variance exceeds the `fail_pct` and that it requests an RCA when one is not provided.
*   **Inputs**:
    ```json
    {
      "metric_name": "API Error Rate",
      "current_period_value": 1.5,
      "previous_period_value": 1.0,
      "rca_provided": false
    }
    ```
    (Assuming `warn_pct: 10.0`, `fail_pct: 25.0` from config. Variance is 50.0%)
*   **Expected Output**:
    ```json
    {
      "status": "FAIL",
      "variance_pct": 50.0,
      "rca_required": true,
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/VarianceAnalysis_1080360/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `FAIL` and `rca_required` is `true`.
    2.  Confirm that `control_log.csv` logs the `FAIL` status.
    3.  Verify that the evidence folder contains `artifact.json`, `escalation_notice.txt`, and `rca_request.txt`.

---

### Test Case 3: Edge Case - Previous Period Value is Zero

*   **Description**: This test verifies that the control handles cases where the previous period's value is zero, making percentage variance incalculable.
*   **Inputs**:
    ```json
    {
      "metric_name": "New Customer Signups",
      "current_period_value": 50,
      "previous_period_value": 0,
      "rca_provided": false
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "NONE",
      "variance_pct": "not_calculable",
      "rca_required": false,
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/VarianceAnalysis_1080360/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `NONE`.
    2.  Verify that `variance_pct` is the string `"not_calculable"`.
    3.  Confirm that `control_log.csv` logs the `NONE` status.
