# Control: PeriodicReviews_1080300
# Purpose: To formalize and record the periodic review of control execution artifacts.
# Inputs: {
#   "review_period": "2025-08",
#   "aggregated_results": [
#       "audit_evidence/MakerChecker_1088845/7b29d654-cb75-4177-834b-f719f7447834/artifact.json",
#       "audit_evidence/VarianceAnalysis_1080360/a1b2c3d4-e5f6-7890-1234-567890abcdef/artifact.json"
#   ],
#   "reviewer_info": {"id": "manager_01", "name": "Sheila"},
#   "notes": "All controls reviewed. The variance failure was discussed and an action plan is in place."
# }
# Outputs: {
#   "status": "REVIEW_COMPLETED" | "REVIEW_PENDING" | "MISSED",
#   "summary": "A summary of the review outcome.",
#   "run_id": "unique_run_identifier",
#   "artifact_path": "path/to/artifact.json"
# }
# Evidence: {
#   "artifact.json": "Main JSON artifact with review details.",
#   "review_checklist.json": "A checklist of all artifacts and their verification status.",
#   "meeting_minutes.txt": "A text file summarizing the review meeting."
# }

import uuid
import json
import os
from datetime import datetime, timedelta
from lib.evidence_helpers import create_evidence_metadata, save_evidence_artifact, append_to_control_log

CONTROL_NAME = "PeriodicReviews_1080300"

def is_review_overdue(review_period: str, config: dict) -> bool:
    """
    Checks if the review is overdue based on the review period and config.
    This is a simplified implementation assuming YYYY-MM format.
    """
    try:
        review_period_days = int(config.get("review_period_days", 30))
        year, month = map(int, review_period.split('-'))

        # Find the last day of the review month
        if month == 12:
            end_of_month = datetime(year + 1, 1, 1, tzinfo=None) - timedelta(days=1)
        else:
            end_of_month = datetime(year, month + 1, 1, tzinfo=None) - timedelta(days=1)

        due_date = end_of_month + timedelta(days=review_period_days)
        # Compare naive datetime objects
        return datetime.utcnow().replace(tzinfo=None) > due_date
    except (ValueError, TypeError):
        # If period format is wrong or config is bad, can't determine.
        return False


def run_PeriodicReviews_1080300(inputs: dict, config: dict) -> dict:
    """
    Executes the Periodic Reviews control logic.
    """
    run_id = str(uuid.uuid4())
    status = ""
    summary = ""

    reviewer_info = inputs.get("reviewer_info")
    notes = inputs.get("notes")
    review_period = inputs.get("review_period", "N/A")

    # --- Artifact Verification ---
    artifact_paths = inputs.get("aggregated_results", [])
    checklist = {}
    missing_artifacts = []
    for path in artifact_paths:
        # The script runs from the repo root, so the path should be relative to that
        full_path = os.path.join('mca-controls-project', path)
        if os.path.exists(full_path):
            checklist[path] = "PRESENT"
        else:
            checklist[path] = "MISSING"
            missing_artifacts.append(path)

    if missing_artifacts:
        summary = f"Review found {len(missing_artifacts)} missing artifacts. "
    else:
        summary = "All artifacts verified present. "

    # --- Status Logic ---
    if is_review_overdue(review_period, config):
        status = "MISSED"
        summary += f"Review for period '{review_period}' is overdue."
    elif reviewer_info and notes:
        status = "REVIEW_COMPLETED"
        summary += "Review completed and signed off."
    else:
        status = "REVIEW_PENDING"
        summary += "Review is pending sign-off from the reviewer."

    # --- Evidence Generation ---
    meeting_minutes = (
        f"Meeting Minutes for Period: {review_period}\n"
        f"Reviewer: {reviewer_info.get('name', 'N/A') if reviewer_info else 'N/A'}\n\n"
        f"--- Notes ---\n{notes if notes else 'No notes provided.'}\n\n"
        f"--- Action Items ---\n"
        f"TODO: Define action items based on review."
    )

    supporting_files = {
        "review_checklist.json": json.dumps(checklist, indent=4),
        "meeting_minutes.txt": meeting_minutes
    }

    artifact_data = {
        "control_name": CONTROL_NAME,
        "run_id": run_id,
        "status": status,
        "summary": summary,
        "review_period": review_period,
        "missing_artifacts_count": len(missing_artifacts),
        "verified_artifacts_count": len(artifact_paths) - len(missing_artifacts),
        "inputs": inputs,
        "evidence_metadata": create_evidence_metadata(source="PeriodicReviews_1080300_run_script")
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

    return {
        "status": status,
        "summary": summary,
        "run_id": run_id,
        "artifact_path": artifact_path
    }
