# Low-Fidelity Wireframes

ASCII wireframes communicate layout and content only. Visual design follows in Phase F.

## 1. Application shell + dashboard

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│ ◧ SPRAAS   Dataset: [Synthetic Kenya schools ▾] v3 [SYNTHETIC]  ✔Val ✔Cln ✔Feat ⚠Model  🔔 👤 │
├──────────────┬───────────────────────────────────────────────────────────────────────┤
│ ▣ Dashboard  │ ⚠ Synthetic data — results demonstrate methods, not real performance.  │
│ ▢ Datasets   │ Filters: Year [2024▾] Level [All▾] Region [All▾] Ownership [All▾]       │
│ ▢ Validation │ ┌──────────┐┌──────────┐┌──────────┐┌──────────┐┌──────────┐            │
│ ▢ Cleaning   │ │Records   ││Schools   ││Mean score││Median PTR││Flagged    │            │
│ ▢ Explore    │ │100,000   ││11,081    ││51.4      ││34.4      ││25.0%      │            │
│ ▢ Features   │ └──────────┘└──────────┘└──────────┘└──────────┘└──────────┘            │
│ ▢ Train      │ ┌────────────────────────────────┐┌────────────────────────────────┐    │
│ ▢ Models     │ │ Resource disparity highlights  ││ % flagged by region   [table]  │    │
│ ▢ Predictions│ │ • Funding/pupil P90/P10 = …    ││ ███████ Coast                  │    │
│ ▢ Compare    │ │ • PTR urban vs rural gap = …   ││ █████   Nairobi …              │    │
│ ▢ Reports    │ └────────────────────────────────┘└────────────────────────────────┘    │
│              │ ┌────────────────────────────────┐┌────────────────────────────────┐    │
│              │ │ Active models                  ││ Data quality (v3)              │    │
│              │ │ LR  MAE 5.6  R² 0.64           ││ Completeness 99% Validity 99%  │    │
│              │ │ LogR Recall 0.81 PR-AUC …      ││ Consistency 98% Uniqueness 100%│    │
│              │ └────────────────────────────────┘└────────────────────────────────┘    │
└──────────────┴───────────────────────────────────────────────────────────────────────┘
```
(The numbers are illustrative placeholders that echo the synthetic validation baselines.)

## 2. Dataset upload

```
┌ Upload dataset ─────────────────────────────────────────────────────┐
│  ┌───────────────────────────────────────────────────────────────┐  │
│  │      ⤒  Drag a CSV file here, or [Choose file]                 │  │
│  │      Max 50 MB · UTF-8 · school-level records only (no pupil  │  │
│  │      personal data)                                            │  │
│  └───────────────────────────────────────────────────────────────┘  │
│  Name*        [______________________________]                      │
│  Description  [______________________________]                      │
│  Source note  [______________________________]                      │
│  [x] This dataset is synthetic                                      │
│  ▓▓▓▓▓▓▓▓░░░░ 64% uploading…                                         │
│                                   [Cancel]  [Upload & inspect ▶]    │
└──────────────────────────────────────────────────────────────────────┘
```

## 3. Cleaning workflow

```
┌ Cleaning — v3 → (new v4) ───────────────────────────────────────────────────────────┐
│ Operations            │ Standardise categories: county                               │
│ ▸ Duplicates          │ Mapping table                       Rows affected: 3,534     │
│ ▸ Types & formats     │ ┌───────────────┬──────────────────┬───────┐                 │
│ ▾ Categories          │ │ Raw value     │ → Canonical       │ Count │                 │
│   • Standardise  ◀    │ │ "Muranga"     │ Murang'a  (0.93) │ 1xx   │                 │
│   • Yes/No normalise  │ │ "nairobi city"│ Nairobi   (rule) │ 1xx   │                 │
│ ▸ Identifiers         │ │ " KISUMU"     │ Kisumu    (trim) │ …     │                 │
│ ▸ Missing values      │ └───────────────┴──────────────────┴───────┘                 │
│ ▸ Outliers            │ Before/after sample:  "Homabay" → "Homa Bay" …               │
│ ▸ Consistency         │                         [Preview]  [Add to pending ➕]       │
├───────────────────────┴───────────────────────────────────────────────────────────────┤
│ Pending (3): 1 Remove exact duplicates (800) ↑↓✕ · 2 Parse numbers: budget ↑↓✕ ·      │
│              3 Standardise county ↑↓✕                    Message [__________] [Commit]│
└────────────────────────────────────────────────────────────────────────────────────────┘
```

## 4. EDA layout

```
┌ Explore ─ [Summary][Distributions][Relationships][Groups][Geography][Disparity][Trends][Missing] ┐
│ Variable [pupil_teacher_ratio ▾]  Group by [school_ownership ▾]  Chart [Box ▾]  Filters [+]   │
│ ┌──────────────────────────────────────────────┐ ┌──────────────────────────────────────┐ │
│ │        ┬                                     │ │ Group     n      median  IQR        │ │
│ │      ┌─┴─┐        ┬                           │ │ Public   81,8xx  37.1    …          │ │
│ │      │   │      ┌─┴─┐                         │ │ Private  18,2xx  18.4    …          │ │
│ │      └─┬─┘      └─┬─┘                         │ │                                      │ │
│ │     Public      Private                       │ │ Kruskal–Wallis p<…, ε² = …          │ │
│ └──────────────────────────────────────────────┘ └──────────────────────────────────────┘ │
│ [View as table] [Export PNG] [Add to report]                                               │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

## 5. Model training layout

```
┌ Train model ────────────────────────────────────────────────────────────────────────┐
│ Task: (•) Predict score (Linear Regression)   ( ) Classify risk (Logistic Regression)│
│ Feature set: [FS-12 (v4) ▾]                                                          │
│ Features                                    │ Split                                   │
│ [x] pupil_teacher_ratio                     │ (•) Group by school  (recommended)      │
│ [x] textbook_to_pupil_ratio                 │ ( ) Temporal: train ≤ [2021▾]           │
│ [x] infrastructure_score                    │ ( ) Random rows ⚠ may overestimate      │
│ [ ] good_classroom_share  ⚠ collinear with  │     [ ] I understand the leakage risk   │
│     infrastructure_score                    │ Folds [5]  Seed [42]  Test size [20%]   │
│ [—] performance_category 🔒 target-derived  │ Preprocessing: median impute · scale ·  │
│ [ ] previous_year_mean_score (temporal only)│                one-hot   [Advanced ▸]   │
│                                             │                                         │
│ Summary: 13 features · 79,8xx labelled rows · GroupKFold(5) · seed 42   [Train ▶]   │
└───────────────────────────────────────────────────────────────────────────────────────┘
```

## 6. Prediction / risk layout

```
┌ Predictions — Risk (LogR v2, threshold 0.41 → recall ≥ 0.80 on validation) ─────────┐
│ ⓘ Flags indicate schools for further review. They are associations, not causes, and │
│   must not be used for automatic decisions.                          [Limitations ▸]  │
│ Filter [Region ▾] [Level ▾]  Threshold what-if ──●───── 0.41   Confusion matrix ▸     │
│ ┌──────────┬────────────────────────┬──────┬────────┬──────────┬─────────────────────┐│
│ │ School   │ Name                   │ Year │ Prob.  │ Flag     │ Top contributors    ││
│ ├──────────┼────────────────────────┼──────┼────────┼──────────┼─────────────────────┤│
│ │SCH-00xxxx│ ……… Primary School     │ 2024 │ 0.87 ██│ ⚑ Review │ PTR↑, textbooks↓    ││
│ │SCH-00xxxx│ ……… Secondary School   │ 2024 │ 0.12 ▏ │ —        │ infrastructure↑     ││
│ └──────────┴────────────────────────┴──────┴────────┴──────────┴─────────────────────┘│
│ [Export CSV] [Open in Compare] [Add review note]                       Page 1 of 200  │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

## 7. Reporting layout

```
┌ New report ─────────────────────────────────────────────────────────────┐
│ 1 Type ─── 2 Sources ─── 3 Details ─── 4 Generate                       │
│ ( ) Data quality report      (•) Model evaluation report                │
│ ( ) School comparison report ( ) Analysis summary                       │
│ Sources: Model [LogR v2 ▾]  Dataset version [v4 ▾]                      │
│ Title [Risk model evaluation — v4]                                      │
│ Included automatically: version metadata · synthetic declaration ·      │
│ limitations statement · generation timestamp                            │
│                                               [Back]  [Generate PDF ▶]  │
├ History ────────────────────────────────────────────────────────────────┤
│ Title                          Type          Date        Status  ⤓      │
│ Data quality — v3              data_quality  …           Ready   PDF CSV│
└──────────────────────────────────────────────────────────────────────────┘
```
