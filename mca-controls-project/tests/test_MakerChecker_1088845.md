# Test Cases for MakerChecker_1088845

This document outlines the test cases for the `MakerChecker_1088845` control.

---

### Test Case 1: Happy Path - Successful Approval

*   **Description**: This test verifies the standard workflow where a maker's action is successfully approved by a different checker.
*   **Inputs**:
    ```json
    {
      "maker_details": {
        "id": "maker_001",
        "name": "Alice"
      },
      "checker_details": {
        "id": "checker_001",
        "name": "Bob",
        "decision": "APPROVED",
        "notes": "Looks good to me."
      },
      "action_details": {
        "type": "DATABASE_UPDATE",
        "payload": {
          "query": "UPDATE users SET status='ACTIVE' WHERE id=123;"
        }
      }
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "APPROVED",
      "reason": "Action approved by checker 'Bob'. Looks good to me.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/MakerChecker_1088845/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `APPROVED`.
    2.  Verify that `control_log.csv` has a new entry with the `APPROVED` status.
    3.  Confirm that the evidence artifact is created at the specified path and contains the correct details.

---

### Test Case 2: Failure Case - Maker and Checker are the Same Person

*   **Description**: This test ensures the control rejects an action if the maker and checker are the same individual.
*   **Inputs**:
    ```json
    {
      "maker_details": {
        "id": "maker_001",
        "name": "Alice"
      },
      "checker_details": {
        "id": "maker_001",
        "name": "Alice",
        "decision": "APPROVED",
        "notes": "I'll just approve this myself."
      },
      "action_details": {
        "type": "CONFIG_CHANGE",
        "payload": {
          "param": "timeout",
          "value": 60
        }
      }
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "REJECTED",
      "reason": "Maker and Checker cannot be the same person.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/MakerChecker_1088845/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `REJECTED`.
    2.  Verify that the `reason` in the output matches the expected message.
    3.  Confirm that `control_log.csv` logs the `REJECTED` status.

---

### Test Case 3: Edge Case - Pending Review

*   **Description**: This test verifies that the control correctly identifies an action as pending when a checker has not yet reviewed it.
*   **Inputs**:
    ```json
    {
      "maker_details": {
        "id": "maker_002",
        "name": "Charlie"
      },
      "checker_details": null,
      "action_details": {
        "type": "DEPLOYMENT",
        "payload": {
          "service": "api-gateway",
          "version": "v1.2.3"
        }
      }
    }
    ```
*   **Expected Output**:
    ```json
    {
      "status": "PENDING_REVIEW",
      "reason": "Action is awaiting review from a checker.",
      "run_id": "<some_uuid>",
      "artifact_path": "audit_evidence/MakerChecker_1088845/<some_uuid>/artifact.json"
    }
    ```
*   **Verification**:
    1.  Check that the output `status` is `PENDING_REVIEW`.
    2.  Verify that `control_log.csv` logs the `PENDING_REVIEW` status.
    3.  Confirm the evidence artifact is created.
