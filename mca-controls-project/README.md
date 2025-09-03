# MCA (Manager's Control Assessment) Automation Project

## Overview

Welcome to the MCA Automation Project. This project provides a set of automated "controls" designed to perform common audit and data governance tasks. Each control is a self-contained script that takes some information as input, performs a check, and produces a standardized, auditable evidence trail as output.

The goal is to make these routine checks faster, more reliable, and less prone to human error, while ensuring that a clear record of every action is stored for review by managers or auditors.

## How to Use These Controls

Using a control is a straightforward process, even for those who are not developers. It involves two main steps:

1.  **Prepare Your Input**: Each control needs specific pieces of information to do its job. This information is provided in a structured format (a dictionary, for those familiar with Python). You will need to gather the required details for the control you want to run. For example, for the `MakerChecker` control, you would need to provide details about the person making a change and the person reviewing it.

2.  **Run the Control Function**: Once your input is ready, you call the specific function for the control you want to run. For example, to run the `MakerChecker` control, you would call the `run_MakerChecker_1088845` function, passing your prepared input to it.

After a control runs, it will tell you the result (e.g., `APPROVED`, `REJECTED`, `FAIL`) and, most importantly, it will automatically generate and save all the evidence for that run in the `audit_evidence/` directory.

---

## The Controls

Here is a simple, non-technical explanation of what each control does:

### 1. Maker-Checker (`MakerChecker_1088845`)

*   **Purpose**: To enforce the "two-person rule".
*   **What it does**: This control ensures that any action taken by one person (the "maker") is reviewed and approved by a second, different person (the "checker") before it is considered final. It prevents a single person from making un-reviewed changes.

### 2. Variance Analysis (`VarianceAnalysis_1080360`)

*   **Purpose**: To automatically flag significant changes in important numbers (metrics).
*   **What it does**: It compares a number from a current period (e.g., this month's sales) to the number from the previous period (last month's sales). If the difference (the "variance") is larger than a pre-defined warning or failure percentage, it raises an alert so that a manager can investigate.

### 3. Periodic Reviews (`PeriodicReviews_1080300`)

*   **Purpose**: To make sure someone is regularly reviewing the results of all these automated controls.
*   **What it does**: This control acts as a checklist for a manager or reviewer. It takes a list of evidence files from other control runs and verifies that they all exist. It creates a formal record (like meeting minutes) that the review was completed.

### 4. Adjustment Tracking (`AdjustmentTracking_1088847`)

*   **Purpose**: To keep a detailed record of any manual data corrections.
*   **What it does**: When someone needs to manually fix data, this control tracks that change. It records who made the change, what was changed (a "before and after" snapshot), and who approved it. For large changes (affecting many rows of data), it makes approval from a second person mandatory.

### 5. Data Provider SLA (`DataProviderSLA_1088848`)

*   **Purpose**: To check if our data suppliers are sending us files on time.
*   **What it does**: This control checks the delivery time of a file from an external provider against the expected time, as defined in a Service Level Agreement (SLA). It calculates the delay and reports whether the delivery was on time or in breach of the SLA.

### 6. Change Governance (`ChangeGovernance_1086525`)

*   **Purpose**: To safely manage changes to important system configuration files.
*   **What it does**: This is the most powerful control. It manages a formal process for changing critical configuration files. A change is submitted, reviewed, and must be approved by a checker. If approved, the control automatically and safely applies the change to the configuration file, keeping snapshots of the file from before and after the change for a perfect audit trail.

### 7. Data Provider Controls (`DataProviderControls_1088844`)

*   **Purpose**: To check the quality of the data we receive from suppliers.
*   **What it does**: This control runs two main checks on a data file:
    *   **Completeness**: Did we receive all the data we were expecting?
    *   **Accuracy**: Does the data look correct when compared to a reference?
    It flags any files that fail these quality checks.

---

## Finding the Evidence

Every time a control is run, a complete set of evidence is saved in the `audit_evidence/` directory. Each control has its own folder, and inside that, each individual run has its own unique folder, ensuring no evidence is ever overwritten.

Additionally, every single run is recorded as a new line in the `control_log.csv` file in the main project directory, providing a high-level overview of all control activities.
