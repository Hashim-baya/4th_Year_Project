# Security, Privacy and Ethical Considerations

## 1. Data privacy

| Topic | Position |
|---|---|
| Unit of data | **School-level aggregates only.** The system's purposes do not require individual learner data, so it must not collect any. |
| Personally identifiable information | Learner PII (names, dates of birth, admission or assessment numbers, national IDs, contacts) is **out of scope**. Upload screening rejects columns whose names match PII patterns (e.g., `name` combined with `dob`, `birth`, `id_number`, `phone`, `email`, `admission`). A warning lists the columns, and the Analyst must remove them (NFR-PRIV-01). |
| Staff data | Only aggregates (counts, averages) are processed. No teacher-level records. |
| School identity | School names and IDs are not personal data, but school-level results can be **sensitive** (reputational harm). Access is restricted by role and sharing; public exposure of named school risk lists is prohibited by policy. |
| Small counts | Aggregates such as `students_with_special_needs` can be disclosive in very small schools. Reports should suppress or round counts below 5 in group tables (configurable). |
| Legal context | Kenya's Data Protection Act, 2019 governs personal data processing. The system's design minimises personal data (users' own account data only). If real data is used, obtain institutional ethics approval and a data-sharing agreement, and confirm the obligations with the university's data-protection guidance. *(Statutory details to be verified on Kenya Law before citing.)* |

## 2. Synthetic data
- Every synthetic dataset carries `record_provenance = SYNTHETIC`, the `is_synthetic` flag, a persistent banner, and a declaration in every report.
- Generated values must never be presented as Kenyan government, county, school or examination statistics.
- School names are invented, and sub-county labels are synthetic (`<County> SC-NN`). County names are real geographic labels only.
- Synthetic results are described as *demonstrations of methodology*.

## 3. Upload security and CSV validation

| Threat | Control |
|---|---|
| Oversized files / denial of service | 50 MB limit at the reverse proxy and in the application; row cap of 150k (configurable); timeouts on parsing |
| Malicious file types | Accept only `.csv`; check the MIME type and sniff the content (reject binary signatures such as ZIP or PE); never execute content |
| Malformed CSV (parser exploits, huge fields) | Use pandas with `engine="c"` plus field-size limits; parse in a worker process with memory limits; reject on error |
| Path traversal | Ignore client filenames for storage; store under server-generated UUID paths |
| CSV/formula injection on export | Prefix cells starting with `=`, `+`, `-`, `@`, tab or carriage return with `'` in all CSV exports (and in XLSX if added) |
| Stored XSS via cell values | Front end renders values as text (React escaping); no `dangerouslySetInnerHTML`; reports escape HTML in templates |
| Encoding attacks | Normalise to UTF-8; reject invalid byte sequences, or replace them with a warning |

## 4. Authentication and authorisation
- **Authentication:** email + password; Argon2id hashing; minimum 12-character passwords; login rate limiting (5 per minute per IP) and progressive lockout; short-lived access tokens (≤ 15–60 min) and rotating refresh tokens in httpOnly, Secure, SameSite cookies.
- **Authorisation:** role-based (Analyst, Viewer, Administrator) **plus** object-level checks (dataset owner or shared user) on every endpoint. This prevents IDOR (OWASP A01:2025 Broken Access Control). Default deny.
- **Separation of duties:** Administrators manage users but do not gain analytical access to every dataset by default.

## 5. API security
- HTTPS only (HSTS) in deployment; CORS restricted to the front-end origin.
- Input validation through Pydantic schemas; strict enums for operation types; no dynamic code evaluation (the feature-formula "editor" accepts only a whitelisted operation specification, never Python expressions).
- Rate limiting on expensive endpoints (training, reports).
- Uniform error responses with no stack traces in production.
- Dependency hygiene: `pip-audit` and `npm audit` in CI; pinned versions; Dependabot alerts.

## 6. Database security
- Least-privilege database user for the app (no superuser); separate migration user.
- Parameterised queries (SQLAlchemy ORM / bound parameters) against injection.
- Encryption in transit (TLS to managed PostgreSQL); encryption at rest as provided by the host.
- Daily backups (managed provider or `pg_dump`), with a restore tested once before the defence.
- Immutable dataset versions protected by revoking UPDATE on the `dataset_versions` table, or by a trigger.

## 7. Data retention and access
| Data | Retention |
|---|---|
| Uploaded datasets and versions | Until the owner deletes them; soft-deleted data is purged after 30 days (configurable) |
| Models, predictions, reports | Kept while the source dataset exists; purged with it |
| Audit logs | 1 year (configurable) |
| User accounts | Deactivated rather than deleted (audit integrity); personal fields anonymised on request |

## 8. User permissions and audit logs
- Permission matrix: see [SYSTEM_ANALYSIS.md §3](../05_system_analysis/SYSTEM_ANALYSIS.md#3-user-roles).
- Audit events: login (success or failure), upload, validation run, cleaning commit, revert, feature-set creation, training, activation, threshold change, prediction run, report generation, sharing, deletion, and role changes. Each records user, timestamp, entity, details and IP address.
- Audit logs are append-only and viewable by Administrators.

## 9. Data integrity and secure storage
- SHA-256 hash per version, verified on load.
- Atomic cleaning commits (write a temporary file, then rename; database transaction).
- Model artefacts are loaded with joblib **only from the application's own storage**, because joblib/pickle files must never be accepted from users (arbitrary code execution risk).
- File storage is not publicly listable; downloads go through authorised endpoints.

## 10. Responsible machine learning

| Risk | Mitigation |
|---|---|
| **Bias** (models encode historical inequities, e.g., rural or remote schools flagged more often because of resource gaps) | Subgroup error analysis (recall and FPR by region, urban/rural, ownership, level); report disparities; discuss whether flags reflect need (intended) or measurement artefacts |
| **Geographic disparities** | County and region effects reflect data patterns, not inherent qualities. Reports avoid league tables of counties and show uncertainty intervals |
| **Self-fulfilling prophecy** | Flags must not reduce support or expectations. Policy text: "Flags are a reason to look closer and offer support, never to penalise." |
| **Misinterpreted predictions → biased allocation** | If decision-makers read negative coefficients as "resources do not matter", or allocate *away* from low-predicted schools, resources could flow to already advantaged schools. Mitigations: limitations panels; associational language; no automatic allocation; human review notes; training material on interpretation |
| **Model limitations** | Always displayed: metrics, threshold, training data version, and the out-of-range (extrapolation) warning |
| **Over-trust in synthetic results** | Synthetic banner; report declarations |
| **Proxy discrimination** | No protected individual attributes are used. School-level `female_share` is used only for equity *analysis*, not in risk models by default |

## 11. Human oversight
- The system is **advisory**. All allocation decisions are made by accountable people through institutional processes.
- Reviewers record decisions and notes on flagged schools (`review_notes`), creating accountability.
- Model activation and threshold changes are audited and attributed.
- Periodic re-evaluation is recommended when new data arrives (distribution shift).

## 12. Research ethics (academic project)
- **Approved data basis:** the supervisor has approved the synthetic-dataset approach. Development and Data Science experimentation use synthetic data only, so they involve no human-subject or personal data.
- **Usability testing** with participants requires informed consent, anonymised notes and **Egerton University's ethics procedure**. That procedure (whether departmental approval or a formal ethics-committee review is needed for low-risk usability sessions) has **not yet been obtained**. Usability sessions must not start until it is confirmed and any required clearance is granted.
- Any future real-data use requires ethics approval, a data-sharing agreement and a data-protection assessment under the Data Protection Act, 2019. The Office of the Data Protection Commissioner has issued guidance for the education sector, which should be reviewed if real data is pursued (to be cited only after it has been read).

| Ethics item | Status (2026-12-03) |
|---|---|
| Synthetic-data approach | Approved by the supervisor |
| Experimentation on synthetic data | No ethics clearance needed (no human participants, no personal data) |
| Usability sessions with participants | **Pending:** Egerton University procedure to be obtained and followed |
| Real data | Not planned; would require approval, a data-sharing agreement and a data-protection assessment |

## References
- Baker, R. S., & Hawn, A. (2022). Algorithmic bias in education. *International Journal of Artificial Intelligence in Education, 32*(4), 1052–1092. https://doi.org/10.1007/s40593-021-00285-9
- OWASP Foundation. (2025). *OWASP Top 10:2025*. https://owasp.org/Top10/2025/
- OWASP Foundation. (n.d.-a). *CSV injection*. Retrieved December 3, 2026, from https://owasp.org/www-community/attacks/CSV_Injection
- OWASP Foundation. (n.d.-b). *File upload cheat sheet*. OWASP Cheat Sheet Series. Retrieved December 3, 2026, from https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
- Republic of Kenya. (2019). *Data Protection Act* (No. 24 of 2019). Kenya Law. https://new.kenyalaw.org/akn/ke/act/2019/24
- Slade, S., & Prinsloo, P. (2013). Learning analytics: Ethical issues and dilemmas. *American Behavioral Scientist, 57*(10), 1510–1529. https://doi.org/10.1177/0002764213479366

> Verified on 2026-12-03. The package previously cited OWASP Top 10:2021, which the 2025 edition has superseded; category references now use the 2025 numbering. See [REFERENCES.md](../../docs/REFERENCES.md).
