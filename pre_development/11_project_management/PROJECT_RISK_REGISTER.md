# Project Risk Register

Scales: Likelihood (L) and Impact (I) from 1 (low) to 5 (high). **Severity = L × I**: 1–6 Low, 8–12 Medium, 15–25 High.

| ID | Risk | L | I | Severity | Mitigation | Contingency | Owner |
|---|---|---|---|---|---|---|---|
| R01 | **Dataset quality:** the injected issues are unrepresentative of real data problems | 3 | 3 | 9 Medium | 32 issue types based on common administrative-data problems; documented | State as a limitation; if real data arrives, extend the checks | Student |
| R02 | **Synthetic dataset limitations:** examiners question external validity | 4 | 3 | 12 Medium | Clear declarations; frame the contribution as system + methodology; the pipeline accepts real data unchanged | Seek a small real or public aggregate dataset for a supplementary demonstration | Student / Supervisor |
| R03 | **Research limitations:** few studies are directly comparable (school-level risk classification in Kenya) | 3 | 2 | 6 Low | Broaden the search (LMIC, EDM); clearly separate confirmed from candidate gaps | Position by method and system type rather than country | Student |
| R04 | **Model performance** too low to be useful, or unrealistically high | 2 | 3 | 6 Low | Preliminary synthetic-data results (R² 0.64, ROC-AUC 0.89) show the data is learnable but not trivially so; sanity bounds in tests | Investigate the pipeline; report honestly | Student |
| R05 | **Data leakage** inflates the reported results | 3 | 5 | 15 High | Group and temporal splits; pipeline preprocessing; automated leakage tests; audit checklist | Re-run the evaluation; correct the report before submission | Student |
| R06 | **Development complexity / scope creep** (11 modules) | 4 | 4 | 16 High | MoSCoW; vertical slices; "Could" items deferred; de-scoping order defined | Drop "Should" features in this order: column mapping → SHAP → model comparison → PDF styling | Student / Supervisor |
| R07 | **Time constraints** (coursework, exams) | 4 | 4 | 16 High | 3-week buffer; fortnightly milestones; write the report progressively | Reduce scope per R06; request supervisor guidance early | Student |
| R08 | **Integration failures** between the front end and back end | 3 | 4 | 12 Medium | OpenAPI-generated TypeScript client; contract tests; vertical slice by W14 | Freeze the API; fix forward | Student |
| R09 | **Hosting constraints** (free-tier sleep, memory limits for 100k rows, storage) | 3 | 3 | 9 Medium | Parquet storage; aggregated responses; test on the target tier early | Docker Compose local demo; recorded demo video | Student |
| R10 | **Security** vulnerabilities (upload, authorisation, IDOR) | 2 | 4 | 8 Medium | OWASP controls; object-level checks; scans; security tests | Hot-fix before the demo; restrict the demo to invited users | Student |
| R11 | **Academic documentation:** fabricated or unverifiable references, plagiarism | 1 | 5 | 5 Low | Verification register (all cited works verified 2026-12-03, [REFERENCES.md](../../docs/REFERENCES.md)); reference manager; similarity check | Remove unverifiable sources; rewrite | Student |
| R12 | **Misinterpretation of outputs** (causal claims) in the report or the demo | 3 | 4 | 12 Medium | Associational language; limitations panels; supervisor review | Correct the wording; add caveats | Student |
| R13 | **Loss of work** (laptop failure) | 2 | 5 | 10 Medium | Git with frequent pushes to GitHub; cloud backup of the report | Restore from the remote | Student |
| R14 | **Library or version changes** break reproducibility | 2 | 3 | 6 Low | Pinned dependencies and lock files; versions recorded in metadata | Recreate the environment from the lock files | Student |
| R15 | **Usability testing participants** unavailable | 3 | 2 | 6 Low | Recruit peers and lecturers early as proxies | Heuristic evaluation plus a smaller sample (documented) | Student |
| R16 | **Ethics approval** needed unexpectedly (usability tests, real data) | 2 | 3 | 6 Low | Obtain Egerton University's procedure in Phase A; usability tests are gated on it (test plan); synthetic data needs no clearance | Use only synthetic data and anonymous SUS | Student / Supervisor |
| R17 | **Python 3.15 / library compatibility** issues (the development machine runs 3.15; some packages may lag). The registered Python 3.12 installation fails to start (verified 2026-12-03) | 3 | 2 | 6 Low | Phase C can use 3.15 (all required data science packages verified); repair or reinstall 3.12/3.13 before Phase D for the application | Pin an earlier interpreter with pyenv or the py launcher | Student |

## Monitoring
Review the register at each fortnightly supervisor meeting. Escalate any risk whose severity rises to High. Record the date and action taken in a log below.

| Date | Risk ID | Change | Action |
|---|---|---|---|
| (W0) | All | Initial assessment | — |
| 2026-12-03 | R11 | Likelihood 2 → 1 (Medium → Low) | All cited works verified; claims corrected where needed |
| 2026-12-03 | R16 | Unchanged | Usability tests gated on Egerton University's ethics procedure |
| 2026-12-03 | R17 | Unchanged; new evidence | The 3.12 install is broken; 3.15 is sufficient for Phase C |
| 2026-12-03 | R05 | Unchanged | Leakage rules and the notebook plan finalised; a leakage demonstration is required in notebook 07 |
