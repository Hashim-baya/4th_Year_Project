# Project Glossary

| Term | Definition |
|---|---|
| Academic year | The year of a school-year observation (2015–2024 in the synthetic data) |
| Analyst / Viewer / Administrator | The three system roles (see the SRS §2.2) |
| Baseline model | A naive model (mean predictor, majority/prior classifier) that real models must beat |
| Binary variant | A non-canonical representation of Yes/No (Y, 1, true, …) |
| Cohort (underperformance) | All schools of the same education level in the same academic year |
| Conflicting duplicate | Two records with the same key (`school_id`, `academic_year`) but different values. In the synthetic raw file they differ in `total_teachers`; resolve by keeping the copy consistent with its component totals, not the first one |
| CRLF / LF | Line-ending conventions (Windows / Linux and macOS). The committed CSVs use CRLF |
| CRISP-DM | Cross-Industry Standard Process for Data Mining |
| Data leakage | Information in training that is unavailable at prediction time, or derived from the target, which inflates measured performance |
| Dataset version | An immutable snapshot of a dataset; cleaning creates a new version |
| Design-science research (DSR) | A research approach whose contribution is a purposeful artefact, designed and evaluated against stated objectives |
| Decision-support system (DSS) | A system that informs, but does not replace, human decisions |
| Derived indicator | A column computed from others by a documented formula (e.g., PTR) |
| EDA | Exploratory Data Analysis |
| Extrapolation | Predicting for inputs outside the range seen in training |
| Feature registry | The catalogue of feature definitions with formula, inputs, timing and leakage flag |
| Group split / GroupKFold | Splitting so that all rows of a school are in the same partition |
| Integrity check | The independent cross-check of the raw file, the reference file and the injection log (`verify_dataset_integrity.py`) |
| Infrastructure score | A 0–100 composite of facility indicators (documented weights) |
| Injection log | A file recording every intentionally introduced data-quality problem in the raw dataset |
| LF-normalised hash | A SHA-256 hash computed after converting CRLF to LF, so the same content gives the same hash on every platform |
| IQR rule | Flags values outside [Q1 − k·IQR, Q3 + k·IQR] (default k = 1.5) |
| MAD / robust z-score | Outlier score based on the median absolute deviation |
| MAE / RMSE / R² | Regression metrics: mean absolute error, root mean squared error, coefficient of determination |
| MAR / MCAR / MNAR | Missing at random / completely at random / not at random |
| MoSCoW | Must / Should / Could / Won't prioritisation |
| PPC | Pupils per classroom |
| Preliminary synthetic-data results | The learnability check run by the validator (R² ≈ 0.64, ROC-AUC ≈ 0.89). Properties of the generated data, not research findings |
| Precision / Recall / F1 | Classification metrics: share of flags that are correct / share of true cases flagged / their harmonic mean |
| PR-AUC / ROC-AUC | Area under the precision-recall / receiver-operating-characteristic curve |
| PTR | Pupil–teacher ratio = enrollment / teachers |
| Q-A / Q-B | The two prediction questions: generalise to unseen schools / forecast next year for known schools |
| Raw dataset | The synthetic working dataset with intentional data-quality problems |
| Reference dataset | The same records before problems were injected; used only for verification |
| Resource availability score | A 0–100 composite of PTR, TPR, PPC and trained-teacher adequacy |
| RTM | Requirements Traceability Matrix |
| School-year record | One row describing one school in one academic year |
| SPRAAS | School-Level Performance and Resource Allocation Analytics System (this project) |
| SDG 4 | United Nations Sustainable Development Goal 4: Quality Education |
| Sentinel value | A placeholder number meaning "unknown" (e.g., −999, 9999) |
| SRS | Software Requirements Specification |
| SUS | System Usability Scale (0–100; ≈ 68 is the commonly cited average) |
| Synthetic data | Artificially generated data that mimics plausible patterns but does not describe real entities |
| Temporal split | Training on earlier years and testing on later years |
| TPR | Textbook-to-pupil ratio = core-subject textbooks / (3 × enrollment) |
| Underperformance status | 1 if a school's score is below its cohort's 25th percentile (synthetic analytical definition, approved by the supervisor) |
| VIF | Variance Inflation Factor (multicollinearity diagnostic) |
