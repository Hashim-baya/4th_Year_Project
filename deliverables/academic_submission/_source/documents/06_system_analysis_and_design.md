---
doc_type: System Analysis and Design
out: 06_system_analysis_and_design/System_Analysis_and_Design
version: Document 6 of the academic submission package · Sources: pre_development/05_system_analysis, pre_development/06_system_design, pre_development/08_ui_ux
fig_max_h: 8.2
---

# Document Information

This document presents the analysis and design of the School-Level Performance and Resource Allocation Analytics System (SPRAAS): the analysis of the current situation, the architecture, the context and data flow diagrams, the use case and other UML diagrams, the entity relationship diagram and database design, the API architecture, the data science workflow, the components and the user interface structure. All diagrams are rendered from the approved Mermaid and PlantUML sources in the repository; no element or relationship has been added.

> **Status.** This is a design. No application code has been written; the API and database are proposed, not implemented. The system is a decision-support tool: it does not allocate resources automatically.

> References in the form "FILE.md §n" point to the project's repository documents.

::toc
::lot
::lof
::body

# System Analysis

::include pre_development/05_system_analysis/SYSTEM_ANALYSIS.md

# System Workflow

::include pre_development/05_system_analysis/SYSTEM_WORKFLOW.md

# System Architecture

::include pre_development/06_system_design/SYSTEM_ARCHITECTURE.md

## Architecture Diagrams

::include pre_development/06_system_design/ARCHITECTURE_DIAGRAMS.md level=3

# Context and Data Flow Diagrams

::include pre_development/06_system_design/DATA_FLOW_DIAGRAMS.md

# UML Models

::include pre_development/06_system_design/UML_DIAGRAMS.md skip_figs=use_case_mermaid_approximation

# Activity and State Diagrams

::include pre_development/05_system_analysis/SYSTEM_DIAGRAMS.md

# Database Design

::include pre_development/06_system_design/DATABASE_DESIGN.md

# API Architecture

::include pre_development/06_system_design/API_SPECIFICATION.md keep_intro

# Data Science Workflow

The analytical pipeline that the system implements follows the data science methodology (Document 3).

::include pre_development/07_data_science/DATA_SCIENCE_METHODOLOGY.md sections=workflow level=2

# User Interface Structure

::include pre_development/08_ui_ux/SITEMAP.md

::include pre_development/08_ui_ux/UI_UX_REQUIREMENTS_AND_DESIGN.md sections=1,2,3

::appendices

# Detailed Entity Relationship Diagram

The overview ERD in the Database Design chapter shows the key attributes only. The figure below shows every attribute of the 17 tables.

::figure entity_relationship_diagram_detailed | Detailed entity relationship diagram (all attributes of the 17 tables)

# Low-Fidelity Wireframes

::include pre_development/08_ui_ux/WIREFRAMES.md level=2
