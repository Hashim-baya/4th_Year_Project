---
doc_type: Testing and Quality Assurance Plan
out: 08_testing_and_quality_assurance/Testing_and_Quality_Assurance_Plan
version: Document 8 of the academic submission package · Sources: pre_development/10_testing, pre_development/07_data_science/MODEL_EVALUATION_PLAN.md, dataset/validation
---

# Document Information

This plan defines how the School-Level Performance and Resource Allocation Analytics System (SPRAAS) will be tested: the strategy and test levels (unit, integration, system, user acceptance), data validation, model evaluation, the sample test cases (89, each traced to requirements in the SRS) and the acceptance criteria. All content is from the approved test plan and model evaluation plan.

> **Status.** No test has been executed against the application, because the application has not been built. The test cases state expected results only. The dataset checks in Chapter 3 have been run on the synthetic dataset; their results are recorded in the repository's validation reports.

> **Ethics.** Usability tests and user acceptance sessions with participants must not start until the Egerton University ethics procedure has been obtained and followed (open item E1).

> References in the form "FILE.md §n" point to the project's repository documents.

::toc
::lot
::lof
::body

::include pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md sections=1 shift=-1

# Test Data, Environments and Defect Management

::include pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md sections=2,3,5 level=2

# Data Validation

The synthetic dataset was generated with known, logged data-quality problems (32 issue types), so the validation and cleaning functions can be tested against a known answer. The dataset itself has been checked by two independent scripts:

- `validate_dataset.py`: 43 of 43 checks pass on the reference file, and the raw file's injected problems are detected as intended;
- `verify_dataset_integrity.py`: 31 of 31 checks pass; every raw–reference difference is logged and every log entry matches.

The test cases for validation and cleaning are in Chapter 5 (sections 5.2 and 5.3). The recommended cleaning operations that these tests exercise are:

::include dataset/documentation/DATASET_QUALITY_REPORT.md sections=4 level=2

# Model Evaluation

::include pre_development/07_data_science/MODEL_EVALUATION_PLAN.md sections=1-9

::include pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md sections=7 level=2



::include pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md sections=6 level=1 shift=-1

# User Acceptance Testing

User acceptance testing checks that the system supports the work of its users (Analyst, Viewer, Administrator) as described in the use cases (SRS, Chapter 6). It is carried out in Phase H with stakeholders or proxy users, and only after the Egerton University ethics procedure has been followed (item E1). The usability and end-to-end test cases (section 5.8) form the core of it.

::include pre_development/08_ui_ux/UI_UX_REQUIREMENTS_AND_DESIGN.md sections=6 level=2

# Acceptance Criteria and Regression Testing

::include pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md sections=4,8 level=2

> The SUS benchmark of 68 must be cited from a verified source before the criterion is reported (docs/REFERENCES.md §4).

# References {-}

::references
