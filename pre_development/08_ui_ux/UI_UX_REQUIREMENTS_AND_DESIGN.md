# UI/UX Requirements and Design

## 1. Design principles
1. **Guided workflow.** A persistent pipeline stepper (Upload → Validate → Clean → Explore → Features → Train → Evaluate → Predict → Compare → Report) shows where the user is and what is stale.
2. **Safe defaults.** Group split, leakage guard and preview-before-apply are defaults. Risky choices need explicit acknowledgement.
3. **Honest outputs.** Every prediction or classification view shows its metrics, threshold, limitations and (where applicable) the synthetic-data banner.
4. **Progressive disclosure.** Basic settings are visible; advanced settings sit in collapsible panels.
5. **Accessibility (WCAG 2.1 AA).** Keyboard operation, visible focus, contrast ≥ 4.5:1, labelled controls, and a table alternative for every chart. Colour is never the only cue (icons and text accompany status colours). Colour-blind-safe chart palette.
6. **Consistency.** One layout: top bar (dataset/version selector, user menu), left navigation, content, and a right-hand context panel for help and limitations.

## 2. Global components
| Component | Behaviour |
|---|---|
| Dataset/version selector | In the top bar; shows the name, version and a synthetic badge; switching updates every page |
| Pipeline status bar | ✔ / ⚠ stale / ○ not started per stage, with links |
| Synthetic-data banner | Persistent amber banner when `is_synthetic`: "Synthetic data — results demonstrate methods, not real school performance." |
| Limitations panel | Collapsible text on model pages (associational, unobserved factors, threshold meaning) |
| Toasts and job tracker | Background job progress (validation, training, reports) |
| Empty, error and loading patterns | Skeleton loaders (> 300 ms); error cards stating cause + action + retry; empty states with a primary call to action |

## 3. Page specifications

### 3.1 Dashboard
| Aspect | Specification |
|---|---|
| Purpose | At-a-glance overview of the active dataset and models |
| Users | Analyst, Viewer |
| Components | KPI cards (records, schools, years, counties; mean and median score; % flagged); resource cards (median PTR, TPR, infrastructure score); disparity highlights (top 3 gaps); risk-by-group bar chart; active model metric cards; data-quality summary gauge; global filters |
| Data displayed | Dashboard bundle for the active version (FR-DB-01…08) |
| Actions | Filter by year, level, region and ownership; drill into a card (navigates to the relevant page) |
| Interactions | Hover tooltips; clicking a bar filters |
| Validation | Filters restricted to values present in the data |
| Empty state | "No dataset selected — upload or choose a dataset" + button |
| Error state | Per-card error with retry; other cards still render |
| Loading state | Card skeletons |
| Accessibility | KPIs as text with units; charts with "View as table" toggle; landmarks (`main`, `nav`) |

### 3.2 Dataset management
| Aspect | Specification |
|---|---|
| Purpose | Upload, list, share, delete datasets |
| Users | Analyst (Viewer sees shared datasets read-only) |
| Components | Dataset table (name, versions, rows, synthetic badge, owner, updated); upload button → upload modal/page; share dialog; delete confirmation |
| Actions | Upload; search, sort; open; share; soft-delete |
| Validation | Name required (3–100 characters); file type and size checked client-side before upload, then on the server |
| Empty | "No datasets yet" + Upload button + link to the demo dataset instructions |
| Error | Upload errors listed with line or column context |
| Loading | Upload progress bar (bytes), then a "Parsing…" spinner |
| Accessibility | Drop zone also operable by a file-picker button; progress announced through `aria-live` |

### 3.3 Dataset inspection
| Aspect | Specification |
|---|---|
| Purpose | Understand structure before validation |
| Components | Metadata panel (hash, size, uploader); column list with inferred type, nulls and unique counts; paginated data grid with column filter; version lineage graph |
| Actions | Run validation; download version; map columns |
| Empty | n/a (only reachable for existing datasets) |
| Error | Preview load failure, with retry |
| Loading | Grid skeleton |
| Accessibility | Data grid with proper table semantics and keyboard cell navigation |

### 3.4 Data validation
| Aspect | Specification |
|---|---|
| Purpose | Show data-quality issues and guide fixes |
| Components | Quality-dimension scores (completeness, validity, consistency, uniqueness); issue table (severity icon + text, check, column, count, recommendation); sample-rows drawer; category-suggestion table; settings (IQR multiplier, group-by) |
| Actions | Run or re-run; filter; "Fix in cleaning" (pre-fills an operation); export CSV or PDF |
| Validation | IQR multiplier 0.5–5; MAD threshold 2–6 |
| Empty | "Not validated yet" + Run validation button |
| Error | Run failed (reason) + retry |
| Loading | Progress with the current check name |
| Accessibility | Severity conveyed by icon and text, not colour alone |

### 3.5 Data cleaning
| Aspect | Specification |
|---|---|
| Purpose | Build, preview and commit cleaning operations |
| Components | Operation palette (grouped: duplicates, types, categories, identifiers, missing, outliers, consistency); parameter form; preview panel (rows affected, before/after sample); pending-operations list (reorder, remove); commit dialog (message); cleaning log; version comparison view |
| Actions | Add an operation; preview; queue; commit; revert to a version; export or apply a recipe |
| Validation | Parameter schema per operation; warning and confirmation if > 20% of rows would be dropped; mapping-table conflicts highlighted |
| Empty | "No pending operations — start from validation issues" |
| Error | Preview or commit errors with details; commit failure leaves the version unchanged (stated) |
| Loading | Preview spinner; commit progress |
| Accessibility | Reorder with keyboard (move up/down buttons) as well as drag |

### 3.6 Exploratory data analysis
| Aspect | Specification |
|---|---|
| Purpose | Explore distributions, relationships, groups, geography and disparities |
| Components | Tabs: Summary · Distributions · Relationships (scatter, correlation heatmap) · Groups · Geography · Disparity · Trends · Missingness; variable pickers; filter bar; chart + table toggle; "Add to report" |
| Actions | Select variables and chart type; group by; filter; export chart (PNG/SVG); add to report |
| Validation | Chart type compatible with the variable type; correlation limited to ≤ 40 variables |
| Empty | "Select a variable to begin" |
| Error | Incompatible selection message, with a suggested chart |
| Loading | Chart skeleton; aggregated computation on the server |
| Accessibility | Each chart has a caption and a data table; heatmap values readable in the table view |

### 3.7 Feature engineering
| Aspect | Specification |
|---|---|
| Purpose | Select and compute documented features |
| Components | Feature registry table (name, formula, inputs, timing, leakage badge, availability); preview distributions; infrastructure-weight editor (advanced); feature set list |
| Actions | Select features; preview; create a feature set; create a new weight version |
| Validation | Inputs present; weights sum to 100; leakage-flagged features cannot be selected |
| Empty | "No feature sets — select features to create one" |
| Error | Missing inputs listed per feature |
| Loading | Preview spinner |
| Accessibility | Formula text available to screen readers (not image-only) |

### 3.8 Model training
| Aspect | Specification |
|---|---|
| Purpose | Configure and launch Linear or Logistic Regression training |
| Components | Task toggle (Predict score / Classify risk); feature checklist with warnings (leakage blocked, collinearity ⚠); preprocessing options; split strategy (Group by school — recommended; Temporal; Random ⚠ with an acknowledgement checkbox); folds; seed; hyper-parameters (C, class weight); threshold policy (classification); a summary card before launch |
| Actions | Train; cancel queued job |
| Validation | ≥ 1 feature; ≥ 1,000 labelled rows; folds 3–10; random split needs acknowledgement; Q-B lag feature only with a temporal split |
| Empty | "Create a feature set first" link |
| Error | Job failure reason; configuration errors inline |
| Loading | Job progress (fold k/5) |
| Accessibility | Warnings associated with their fields via `aria-describedby` |

### 3.9 Model evaluation
| Aspect | Specification |
|---|---|
| Purpose | Assess and compare models; choose the active model |
| Components | Metric cards vs baseline (CV mean ± SD, test with CI); regression: predicted-vs-actual, residual plots; classification: confusion matrix, ROC and PR curves, calibration curve, threshold slider; coefficient chart with CIs; subgroup metric table; leakage-audit checklist; limitations panel; comparison view |
| Actions | Mark active; save a threshold as a new configuration; download the evaluation report |
| Validation | Comparison only for the same task; warning for different dataset versions |
| Empty | "No trained models" |
| Error | Model not ready (status shown) |
| Loading | Skeletons |
| Accessibility | Confusion matrix as a real table; the curves have data-table alternatives |

### 3.10 Predictions (performance and risk)
| Aspect | Specification |
|---|---|
| Purpose | Generate and review predicted scores and risk flags |
| Components | Run panel (dataset version, model, defaulting to active); results table (school, year, predicted, actual, residual, probability, flag, top contributors, extrapolation ⚠); threshold explanation; what-if form (single school); review-note drawer; limitations banner |
| Actions | Run; sort and filter; export CSV; add a review note; open the school in Compare |
| Validation | Required features present; what-if values within type ranges (extrapolation warning outside the training range) |
| Empty | "No prediction runs — run predictions with the active model" |
| Error | Missing features listed; no active model, with a link to Evaluation |
| Loading | Progress, then paginated results |
| Accessibility | "Flagged for review" shown as text plus an icon; probability shown as a number as well as a bar |

### 3.11 School comparison
| Aspect | Specification |
|---|---|
| Purpose | Compare 2–10 schools, or groups |
| Components | School search (autocomplete) and chips; year selector; comparison table; normalised bar or radar chart; peer-median toggle; trend lines; group-comparison mode |
| Actions | Add and remove schools; toggle peers; add to report; export |
| Validation | 2–10 schools; year available for each school (gaps indicated) |
| Empty | "Search and add at least two schools" |
| Error | School not found or no data for the year |
| Loading | Table skeleton |
| Accessibility | The radar chart has a table equivalent; chips are removable by keyboard |

### 3.12 Reports
| Aspect | Specification |
|---|---|
| Purpose | Generate and download reports |
| Components | New-report wizard (type → sources → title → generate); report history table; status of generation jobs |
| Actions | Generate; download PDF/CSV/ZIP; delete own report |
| Validation | Sources exist and are accessible |
| Empty | "No reports yet" |
| Error | Generation failure, with a retry |
| Loading | Job status |
| Accessibility | Generated PDFs are tagged (headings, alternative text for charts) where the PDF library supports it |

### 3.13 Settings / administration (justified by FR-UA-03/04)
| Aspect | Specification |
|---|---|
| Purpose | Manage users and roles; view the audit log |
| Users | Administrator |
| Components | User table (email, role, active); create-user form; role change; audit log with filters |
| Validation | Unique email; password policy; cannot deactivate the last admin |
| Empty, error, loading | Standard patterns |
| Accessibility | Standard form accessibility |

## 4. User workflow
See [SYSTEM_WORKFLOW.md](../05_system_analysis/SYSTEM_WORKFLOW.md). Navigation order mirrors the pipeline. Viewers see a reduced navigation (Dashboard, EDA, Evaluation, Predictions, Compare, Reports).

## 5. Navigation, sitemap and wireframes
- [SITEMAP.md](SITEMAP.md): navigation structure and sitemap.
- [WIREFRAMES.md](WIREFRAMES.md): low-fidelity wireframes (dashboard, upload, cleaning, EDA, training, prediction, reporting).

## 6. Usability evaluation plan
- 5–8 participants (proxies for planners and analysts), think-aloud protocol, 6 tasks (upload, validate, fix categories, train LR, interpret a flagged school, generate a report).
- Measures: task success, time on task, errors, SUS (target ≥ 68), and qualitative issues prioritised by severity.
