# Test Cases for DataProviderSLA_1088848

This document outlines the test cases for the `DataProviderSLA_1088848` control.

---

### Test Case 1: Happy Path - File Received Within SLA

*   **Description**: This test verifies the standard case where a provider's file is delivered on time.
*   **Inputs**:
    ```json
    {
      "provider_info": {"id": "prov_xyz", "name": "Provider XYZ"},
      "provider_file_name": "hourly_metrics_1400.json",
      "expected_time": "2025-09-03T14:00:00Z",
      "actual_time": "2025-09-03T14:25:00Z"
    }
    ```
    (Assuming `sla_delay_minutes: 60` in config)
*   **Expected Output**:
    ```json
    {
      "status": "WITHIN_SLA",
      "within_sla": true,
      "delay_minutes": 25.0,
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/DataProviderSLA_1088848/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `WITHIN_SLA` and `within_sla` is `true`.
    2.  Verify that `control_log.csv` logs an `APPROVED` status.
    3.  Verify that `timestamp_log.csv` contains a new entry for this file delivery.

---

### Test Case 2: Failure Case - SLA Breached

*   **Description**: This test ensures the control correctly identifies when a file is delivered late, breaching the SLA.
*   **Inputs**:
    ```json
    {
      "provider_info": {"id": "prov_abc", "name": "Provider ABC"},
      "provider_file_name": "daily_feed_20250903.csv",
      "expected_time": "2025-09-03T08:00:00Z",
      "actual_time": "2025-09-03T09:30:00Z"
    }
    ```
    (Assuming `sla_delay_minutes: 60` in config. Delay is 90 minutes.)
*   **Expected Output**:
    ```json
    {
      "status": "BREACHED_SLA",
      "within_sla": false,
      "delay_minutes": 90.0,
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/DataProviderSLA_1088848/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `BREACHED_SLA` and `within_sla` is `false`.
    2.  Verify that `control_log.csv` logs a `REJECTED` status.
    3.  Verify that `timestamp_log.csv` is updated with the 90-minute delay.

---

### Test Case 3: Edge Case - File Not Received

*   **Description**: This test verifies the control's behavior when a file is not received at all (`actual_time` is null).
*   **Inputs**:
    ```json
    {
      "provider_info": {"id": "prov_qrs", "name": "Provider QRS"},
      "provider_file_name": "nightly_batch.dat",
      "expected_time": "2025-09-04T01:00:00Z",
      "actual_time": null
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "MISSED",
      "within_sla": false,
      "delay_minutes": null,
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/DataProviderSLA_1088848/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `MISSED`.
    2.  Verify that `control_log.csv` logs a `MISSED` status.
    3.  Verify that `timestamp_log.csv` contains an entry for this file with "N/A" for the actual time and delay.
