# Stakeholder Identification and Analysis

## 1. Stakeholder register

Influence: **H** = can change scope, requirements or acceptance; **M** = shapes requirements through feedback; **L** = affected but with limited direct influence.

| Stakeholder | Role | Interests | Needs | Expected interactions | Influence | Potential concerns |
|---|---|---|---|---|---|---|
| Education administrators (national/county level) | Decision-makers who use evidence to prioritise support | Equitable, defensible allocation; disparity overview | High-level dashboards, county summaries, exportable reports | View dashboards and reports (Viewer role) | H (as requirement sources, if engaged) | Over-reliance on models; misinterpreting correlations; reputational risk of "naming" schools |
| School administrators (head teachers, boards) | Subjects of analysis; potential secondary users | Fair representation of their school; recognising resource gaps | Comparison with similar schools; clear explanations | View school comparison and reports | M | Being labelled "underperforming"; data errors about their school |
| Education researchers | Analysts and methodologists | Valid methods, reproducibility, access to data | Transparent pipeline, exports, model details | Full Analyst workflow | M | Leakage, unrealistic synthetic data, unsupported claims |
| Education planning officers | Primary users who carry out analyses | Efficient data cleaning; identifying schools needing review | Validation, cleaning, EDA, models, risk lists, reports | Full Analyst workflow | H | Usability; time to learn; trust in outputs |
| County / sub-county education stakeholders | Regional planners and implementers | Local disparity insight; comparisons within the county | Geographic filters, county-level summaries | Viewer or Analyst | M | Inter-county comparisons that ignore context |
| Data analysts | Technical users | Data quality, flexibility, export | Profiling, cleaning logs, raw exports, model metrics | Analyst workflow, exports | M | Limited flexibility compared with notebooks |
| System administrators | Operate and secure the system | Security, uptime, manageable maintenance | User management, logs, configuration | Administrator role | M | Security of uploads; backups; resource limits |
| Academic supervisor | Project governance and assessment | Academic rigour, progress, scope control | Milestone deliverables, documentation, demos | Reviews documents; approves milestones | H | Scope creep; fabricated references; weak evaluation |
| Examiners / defence panel | Final assessment | Achievement of objectives; validity | Report, demonstration, evidence of testing | Read the report; attend the demo | H | Unclear contribution; synthetic-data limitations |
| End users (general) | Anyone using the UI | Usable, accessible interface | Clear workflow, help text, accessible design | Usability testing participants | M | Complexity; jargon |
| Learners and communities (indirect) | Ultimately affected by allocation decisions | Fair access to resources | Not direct users | None (represented through ethics considerations) | L | Biased or harmful decisions based on misused outputs |

## 2. Power–interest grid

```mermaid
quadrantChart
    title Stakeholder power vs interest
    x-axis Low interest --> High interest
    y-axis Low influence --> High influence
    quadrant-1 Manage closely
    quadrant-2 Keep satisfied
    quadrant-3 Monitor
    quadrant-4 Keep informed
    Academic supervisor: [0.85, 0.9]
    Examiners: [0.6, 0.85]
    Planning officers: [0.9, 0.7]
    Education administrators: [0.7, 0.75]
    Researchers: [0.75, 0.45]
    County stakeholders: [0.65, 0.5]
    School administrators: [0.8, 0.35]
    Data analysts: [0.7, 0.4]
    System administrators: [0.4, 0.45]
    Learners and communities: [0.75, 0.15]
```

*Figure 1. Stakeholder power–interest grid (positions are qualitative judgements).*

## 3. Engagement plan

| Stakeholder group | Engagement method | Frequency | Purpose |
|---|---|---|---|
| Supervisor | Progress meetings; milestone submissions | Fortnightly | Approve requirements, design and readiness |
| Planning officers / analysts (or proxies such as fellow students and lecturers) | Requirements interviews; usability tests | Requirements phase; testing phase | Validate the workflow and usability (SUS) |
| Researchers | Methodology review of the DS plan | Once, before modelling | Check validity and leakage controls |
| System administrators (proxy: developer) | Deployment checklist review | Deployment phase | Security and operations |
| Indirectly affected communities | Represented through the ethics review | Design phase | Ensure outputs are framed as advisory |

**Note on proxies.** Access to real education officials may be limited during a student project. Where proxies are used (for example, lecturers or classmates role-playing planners), this is reported as a limitation.

## 4. User roles derived from the analysis

To avoid unnecessary complexity, the system defines **three roles** (detailed in [SYSTEM_ANALYSIS.md](../05_system_analysis/SYSTEM_ANALYSIS.md#3-user-roles)):

| Role | Maps to stakeholders |
|---|---|
| Analyst | Planning officers, data analysts, researchers |
| Viewer | Education administrators, school administrators, county stakeholders |
| Administrator | System administrators |
