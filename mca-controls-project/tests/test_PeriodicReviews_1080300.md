# Test Cases for PeriodicReviews_1080300

This document outlines the test cases for the `PeriodicReviews_1080300` control.

---

### Test Case 1: Happy Path - Review Completed Successfully

*   **Description**: This test verifies the standard workflow for a successfully completed periodic review where all artifacts are present.
*   **Inputs**:
    ```json
    {
      "review_period": "2025-08",
      "aggregated_results": [
          "audit_evidence/MakerChecker_1088845/7b29d654-cb75-4177-834b-f719f7447834/artifact.json",
          "audit_evidence/VarianceAnalysis_1080360/a1b2c3d4-e5f6-7890-1234-567890abcdef/artifact.json"
      ],
      "reviewer_info": {"id": "manager_01", "name": "Sheila"},
      "notes": "All controls reviewed and found to be operating effectively."
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "REVIEW_COMPLETED",
      "summary": "All artifacts verified present. Review completed and signed off.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/PeriodicReviews_1080300/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `REVIEW_COMPLETED`.
    2.  Verify that `control_log.csv` has a new entry with the `REVIEW_COMPLETED` status.
    3.  Confirm the evidence folder contains `artifact.json`, `review_checklist.json`, and `meeting_minutes.txt`.
    4.  Check that the `review_checklist.json` shows all artifacts as "PRESENT".

---

### Test Case 2: Failure Case - Missing Evidence Artifacts

*   **Description**: This test ensures the control correctly identifies and logs when an expected evidence artifact is missing.
*   **Inputs**:
    ```json
    {
      "review_period": "2025-07",
      "aggregated_results": [
          "audit_evidence/MakerChecker_1088845/7b29d654-cb75-4177-834b-f719f7447834/artifact.json",
          "audit_evidence/VarianceAnalysis_1080360/a_run_that_does_not_exist/artifact.json"
      ],
      "reviewer_info": {"id": "manager_01", "name": "Sheila"},
      "notes": "Review could not be completed due to missing evidence for VarianceAnalysis."
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "REVIEW_COMPLETED",
      "summary": "Review found 1 missing artifacts. Review completed and signed off.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/PeriodicReviews_1080300/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the summary correctly reports the number of missing artifacts.
    2.  Verify that `review_checklist.json` correctly marks the missing artifact's status as "MISSING".
    3.  Confirm the `control_log.csv` is updated correctly.

---

### Test Case 3: Edge Case - Pending Review

*   **Description**: This test verifies that the control correctly assigns a `REVIEW_PENDING` status when reviewer details and notes are not yet provided.
*   **Inputs**:
    ```json
    {
      "review_period": "2025-09",
      "aggregated_results": [
          "audit_evidence/MakerChecker_1088845/7b29d654-cb75-4177-834b-f719f7447834/artifact.json"
      ],
      "reviewer_info": null,
      "notes": null
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "REVIEW_PENDING",
      "summary": "All artifacts verified present. Review is pending sign-off from the reviewer.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/PeriodicReviews_1080300/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `REVIEW_PENDING`.
    2.  Verify that `control_log.csv` logs the `REVIEW_PENDING` status.
