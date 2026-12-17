# Documentation Index

## Start here
| Document | Purpose |
|---|---|
| [README.md](../README.md) | Project overview and repository map |
| [PRE_DEVELOPMENT_READINESS_REPORT.md](../pre_development/13_readiness/PRE_DEVELOPMENT_READINESS_REPORT.md) | Final readiness assessment: approvals, what is complete, what is pending, what blocks which phase |
| [DOCUMENTATION_AUDIT_REPORT.md](../pre_development/13_readiness/DOCUMENTATION_AUDIT_REPORT.md) | Independent audit of the package: findings and resolutions |
| [REFERENCES.md](REFERENCES.md) | Consolidated APA 7 reference list and verification register |
| [PRE_DEVELOPMENT_CHECKLIST.md](PRE_DEVELOPMENT_CHECKLIST.md) | Deliverable checklist |
| [PRE_DEVELOPMENT_COMPLETION_REPORT.md](../pre_development/13_readiness/PRE_DEVELOPMENT_COMPLETION_REPORT.md) | Summary of everything produced in this phase |
| [PROJECT_GLOSSARY.md](PROJECT_GLOSSARY.md) | Terms and abbreviations |

## Pre-development (SDLC phases)
| Phase | Folder | Documents |
|---|---|---|
| 1 Initiation | [01_project_initiation](../pre_development/01_project_initiation/) | [PID](../pre_development/01_project_initiation/PROJECT_INITIATION_DOCUMENT.md) · [Problem analysis](../pre_development/01_project_initiation/PROBLEM_ANALYSIS.md) · [Justification](../pre_development/01_project_initiation/PROJECT_JUSTIFICATION.md) · [Stakeholders](../pre_development/01_project_initiation/STAKEHOLDER_ANALYSIS.md) |
| 2 Research | [02_research](../pre_development/02_research/) | [RQs and objectives](../pre_development/02_research/RESEARCH_QUESTIONS_AND_OBJECTIVES.md) · [Research methodology](../pre_development/02_research/RESEARCH_METHODOLOGY.md) · [Literature framework](../pre_development/02_research/LITERATURE_REVIEW_FRAMEWORK.md) · [Search strategy](../pre_development/02_research/LITERATURE_SEARCH_STRATEGY.md) · [Research gap](../pre_development/02_research/RESEARCH_GAP_ANALYSIS.md) · [Conceptual framework](../pre_development/02_research/CONCEPTUAL_FRAMEWORK.md) |
| 3 Feasibility | [03_feasibility](../pre_development/03_feasibility/) | [Feasibility study](../pre_development/03_feasibility/FEASIBILITY_STUDY.md) · [Timeline](../pre_development/03_feasibility/PROJECT_TIMELINE.md) |
| 4 Requirements | [04_requirements](../pre_development/04_requirements/) | [SRS](../pre_development/04_requirements/SRS.md) · [RTM](../pre_development/04_requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md) · [Use cases](../pre_development/04_requirements/USE_CASES.md) |
| 5 System analysis | [05_system_analysis](../pre_development/05_system_analysis/) | [System analysis](../pre_development/05_system_analysis/SYSTEM_ANALYSIS.md) · [Workflow](../pre_development/05_system_analysis/SYSTEM_WORKFLOW.md) · [Diagrams](../pre_development/05_system_analysis/SYSTEM_DIAGRAMS.md) |
| 6 System design | [06_system_design](../pre_development/06_system_design/) | [Architecture](../pre_development/06_system_design/SYSTEM_ARCHITECTURE.md) · [Architecture diagrams](../pre_development/06_system_design/ARCHITECTURE_DIAGRAMS.md) · [DFDs](../pre_development/06_system_design/DATA_FLOW_DIAGRAMS.md) · [UML](../pre_development/06_system_design/UML_DIAGRAMS.md) · [Database](../pre_development/06_system_design/DATABASE_DESIGN.md) · [API](../pre_development/06_system_design/API_SPECIFICATION.md) |
| 7/8 Data science | [07_data_science](../pre_development/07_data_science/) | [Methodology](../pre_development/07_data_science/DATA_SCIENCE_METHODOLOGY.md) · [ML data preparation](../pre_development/07_data_science/ML_DATA_PREPARATION_PLAN.md) · [Features](../pre_development/07_data_science/FEATURE_ENGINEERING_PLAN.md) · [Modelling](../pre_development/07_data_science/MODELING_PLAN.md) · [Evaluation](../pre_development/07_data_science/MODEL_EVALUATION_PLAN.md) |
| 9 UI/UX | [08_ui_ux](../pre_development/08_ui_ux/) | [Requirements and design](../pre_development/08_ui_ux/UI_UX_REQUIREMENTS_AND_DESIGN.md) · [Sitemap](../pre_development/08_ui_ux/SITEMAP.md) · [Wireframes](../pre_development/08_ui_ux/WIREFRAMES.md) |
| 10 Security | [09_security](../pre_development/09_security/) | [Security, privacy and ethics](../pre_development/09_security/SECURITY_PRIVACY_AND_ETHICS.md) |
| 11 Testing | [10_testing](../pre_development/10_testing/) | [Testing and QA plan](../pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md) |
| 12 Project management | [11_project_management](../pre_development/11_project_management/) | [Implementation plan](../pre_development/11_project_management/PROJECT_IMPLEMENTATION_PLAN.md) · [Risk register](../pre_development/11_project_management/PROJECT_RISK_REGISTER.md) · [Milestones](../pre_development/11_project_management/PROJECT_MILESTONES.md) · [Dev environment](../pre_development/11_project_management/DEVELOPMENT_ENVIRONMENT_PLAN.md) |
| 13 Academic | [12_academic_documentation](../pre_development/12_academic_documentation/) | [Final report structure](../pre_development/12_academic_documentation/FINAL_REPORT_STRUCTURE.md) |
| 14 Readiness | [13_readiness](../pre_development/13_readiness/) | [Readiness report](../pre_development/13_readiness/PRE_DEVELOPMENT_READINESS_REPORT.md) · [Audit report](../pre_development/13_readiness/DOCUMENTATION_AUDIT_REPORT.md) · [Completion report](../pre_development/13_readiness/PRE_DEVELOPMENT_COMPLETION_REPORT.md) |

## Phase C (data science experimentation)
| Document | Purpose |
|---|---|
| [PHASE_C_STATUS_AND_REMAINING_WORK.md](phase_c/PHASE_C_STATUS_AND_REMAINING_WORK.md) | Implementation status, verified results, outstanding work, required fixes and pending approvals for Notebooks 01–06 |
| [notebooks/README.md](../notebooks/README.md) | Notebook execution order, outputs and export checksums |

## Dataset (Phase 7)
| Item | Path |
|---|---|
| Raw dataset (working file) | `dataset/raw/school_performance_resource_allocation_raw.csv` |
| Reference dataset (verification only) | `dataset/reference/school_performance_resource_allocation_reference.csv` |
| Injection log (verification only) | `dataset/reference/data_quality_injection_log.csv` |
| Schema | [dataset/schema/dataset_schema.json](../dataset/schema/dataset_schema.json) |
| Scripts | [generate_dataset.py](../dataset/scripts/generate_dataset.py) · [validate_dataset.py](../dataset/scripts/validate_dataset.py) · [verify_dataset_integrity.py](../dataset/scripts/verify_dataset_integrity.py) · [schema_definition.py](../dataset/scripts/schema_definition.py) |
| Documentation | [Data dictionary](../dataset/documentation/DATA_DICTIONARY.md) · [Generation report](../dataset/documentation/DATASET_GENERATION_REPORT.md) · [Quality report](../dataset/documentation/DATASET_QUALITY_REPORT.md) · [Preview](../dataset/documentation/DATASET_PREVIEW.md) · [Usage guide](../dataset/documentation/DATASET_USAGE_GUIDE.md) |
| Validation | [validation_report.md](../dataset/validation/validation_report.md) · [dataset_integrity_report.md](../dataset/validation/dataset_integrity_report.md) · `validation_results.json` · `generation_summary.json` |

## Deviations from the requested directory structure
| Change | Reason |
|---|---|
| The repository root serves as `school-performance-resource-allocation/` | The existing Git repository is the project root; nesting another folder would add no value |
| Added `dataset/scripts/schema_definition.py` | Single source of truth shared by the generator, validator, schema JSON and data dictionary |
| Added `dataset/reference/data_quality_injection_log.csv` | Exact ground truth for each injected issue (enables cleaning-accuracy measurement) |
| Added `dataset/validation/validation_results.json`, `generation_summary.json` | Machine-readable results and generation metadata |
| Added `dataset/scripts/verify_dataset_integrity.py` and `dataset_integrity_report.md` | Independent cross-check of raw vs reference vs injection log |
| Added `docs/REFERENCES.md`, `02_research/RESEARCH_METHODOLOGY.md`, `13_readiness/DOCUMENTATION_AUDIT_REPORT.md` | Consolidated references; research methodology; audit trail of the finalisation |
| The data science documents live in `pre_development/07_data_science/` (including `ML_DATA_PREPARATION_PLAN.md` and `DATA_SCIENCE_METHODOLOGY.md`) | As in the requested tree; Phases 7.8 and 8 both point there |
