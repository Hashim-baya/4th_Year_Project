# Research Gap Analysis

**Principle.** This document does not claim that "no previous research exists". It separates gaps that are **supported by the seed literature** from **candidate gaps** that must be confirmed through the structured search in [LITERATURE_SEARCH_STRATEGY.md](LITERATURE_SEARCH_STRATEGY.md).

## 1. Gaps supported by the seed literature

| ID | Gap | Basis | How the project responds |
|---|---|---|---|
| G1 | **Resource–achievement relationships are context-dependent and mixed**, so generic allocation rules are weakly supported. Context-specific, transparent analysis is needed. | Reviews report inconsistent associations (Hanushek, 1997, 2003) alongside positive meta-analytic findings (Hedges et al., 1994). In developing countries, most measured inputs show insignificant effects in high-quality studies, with a few exceptions such as desks and teachers' subject knowledge (Glewwe et al., 2013). | Provides a tool for context-specific, reproducible analysis rather than fixed rules. |
| G2 | **Predictive models in education risk invalid evaluation and over-interpretation** (explaining vs predicting confusion, leakage). | Shmueli (2010); Kaufman et al. (2012); Roberts et al. (2017). | Builds group and temporal validation and leakage controls into the system design. |
| G3 | **Ethical and bias risks of educational prediction** need explicit mitigation. | Slade & Prinsloo (2013); Baker & Hawn (2022). | Decision-support framing, subgroup error analysis and human oversight. |

## 2. Candidate gaps requiring further investigation

| ID | Candidate gap | What must be checked | Evidence that would refute it |
|---|---|---|---|
| C1 | Few **integrated, open tools** combine data-quality auditing, EDA, interpretable regression and classification, and reporting for **school-level resource data** in a single guided workflow. | Survey of EMIS tools, learning-analytics dashboards, and open-source education analytics platforms. | An existing open tool with equivalent end-to-end features. |
| C2 | Limited published work applies **Logistic Regression risk classification at the school level** (rather than the student level) for Kenyan or East African contexts. | Search combinations 2–3 with a Kenya/SSA filter. | Several such studies, which would then be cited and compared. |
| C3 | Published school-level EDM studies rarely report **data-quality handling and its effect on model reliability** quantitatively. | Review the methods sections of included EDM studies. | Common, rigorous reporting of quality-impact analyses. |
| C4 | Limited availability of **openly documented benchmark datasets with ground truth for cleaning** in the education domain. | Search data repositories (Kaggle, UCI, Zenodo, HDX) and the literature. | Existing education datasets with paired clean and messy versions. |
| C5 | Limited guidance on **communicating uncertainty and limitations** in education decision-support interfaces. | HCI and learning-analytics dashboard literature. | Established design guidelines, which would then be adopted. |

## 3. Positioning statement (draft)

> Prior research establishes that relationships between school resources and outcomes are mixed and context-dependent (G1), and that predictive analytics in education carries validity and ethical risks (G2, G3). This project contributes a reproducible, transparent decision-support system that integrates data-quality auditing with interpretable regression and classification at the school level, together with a documented synthetic benchmark dataset. Whether comparable integrated tools already exist (C1) and the extent of school-level risk-classification research in the Kenyan context (C2) will be established through the literature search.

Finalise this statement only after the search has confirmed or refuted C1–C5.

## 4. Contribution type

The contribution is primarily **design and engineering** (an artefact plus a method), in the spirit of design-science research. It also includes a **methodological demonstration** on synthetic data. It is *not* a new empirical finding about Kenyan schools.
