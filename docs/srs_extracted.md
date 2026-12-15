SOFTWARE REQUIREMENTS SPECIFICATION

School Management System

Web-based platform for student, academic, attendance, examination, fee and reporting management

| Document ID | SMS-SRS-001 |
| --- | --- |
| Version | 0.9 |
| Status | Draft for stakeholder review — not approved |
| Date | 26 October 2026 |
| Prepared by | Business Analysis and Solution Architecture (Project Team) |
| Classification | Internal — Project Confidential |

This document is a draft prepared for stakeholder review. Assumptions, proposed targets and decisions requiring confirmation are labelled throughout. It does not describe implemented or tested software.

# 1. Document Control

## 1.1 Document Identification

| Item | Detail |
| --- | --- |
| Document title | Software Requirements Specification — School Management System (SMS) |
| Document identifier | SMS-SRS-001 |
| Document version | 0.9 |
| Status | Draft for stakeholder review — not approved |
| Date | 26 October 2026 |
| Author / responsible role | Business Analysis and Solution Architecture (Project Team) |
| Document owner | Project Manager (to be confirmed) |
| Classification | Internal — Project Confidential |
| File name | School_Management_System_SRS.docx |

## 1.2 Revision History

| Version | Date | Author / Role | Description of Change |
| --- | --- | --- | --- |
| 0.1 | 26 October 2026 | Business Analyst | Initial structure and scope definition |
| 0.5 | 26 October 2026 | Business Analyst, Solution Architect | Functional, non-functional and business rules drafted |
| 0.9 | 26 October 2026 | Business Analyst, Solution Architect, Database Designer | Architecture, database, API, UI, testing and roadmap sections added; internal consistency review completed (Appendix A) |
| 1.0 | Pending | — | Reserved for the version approved by stakeholders |

## 1.3 Approval

This document has not been approved. The table below records the approvals required before version 1.0 is issued.

| Role | Name | Decision (Approve / Approve with changes / Reject) | Signature | Date |
| --- | --- | --- | --- | --- |
| School Director (Project Sponsor) |  |  |  |  |
| Academic Administrator |  |  |  |  |
| Registrar |  |  |  |  |
| Accountant / Finance Lead |  |  |  |  |
| IT / System Administrator |  |  |  |  |
| Project Manager |  |  |  |  |
| Solution Architect |  |  |  |  |

## 1.4 Intended Audience and Reading Guide

| Audience | Primary Interest | Recommended Sections |
| --- | --- | --- |
| School Director and administrators | Scope, benefits, policies requiring decisions | 2, 4, 5, 7, 18, 19, 20 |
| Registrar, academic and finance staff | Day-to-day functions and business rules | 5, 6, 7, 13, 14 |
| Project manager | Scope, phasing, risks, open decisions | 4, 17, 18, 19, 20 |
| Solution architects and developers | Architecture, data model, APIs, quality targets | 6, 8, 9, 10, 11, 12 |
| Database designers | Entities, constraints, integrity, history | 7, 10 |
| Quality assurance and testers | Acceptance criteria, traceability, test strategy | 6, 8, 13, 15 |
| AI coding assistants | Unambiguous, identifier-based specification | 6–12, 15, Appendix A |

## 1.5 Status of Statements in this Document

To avoid presenting assumptions as facts, statements in this document are labelled as follows.

| Label | Meaning |
| --- | --- |
| Requirement | A statement of required system behaviour, identified by FR-, NFR- or BR- identifiers. Requirements remain subject to approval while the document is in draft. |
| [Assumption A-nn] | A provisional assumption made so the design can proceed. It must be confirmed or replaced (Section 18.1). |
| [Decision required OQ-nn] | An open question requiring a stakeholder decision (Section 18.4). |
| Proposed target | A measurable quality target that has not been validated or agreed. It is not a measured result. |
| Illustrative | An example used for explanation only. It is not a confirmed school policy. |
| Configurable | A rule the system must allow authorised users to configure rather than hard-coding. |

# 2. Executive Summary

## 2.1 Purpose of the System

The School Management System (SMS) is a proposed web-based application that will centralise school administration, academic operations, student information, fee management, communication and reporting in one secure system. It is intended to replace fragmented records — such as separate spreadsheets, paper registers and individually maintained files — with a single, authoritative source of information that is accessible according to each user’s role.

## 2.2 Problems the System Intends to Address

The following problems are typical of schools that manage records manually or in disconnected tools. They are stated as the problems the system is designed to address; the extent to which they apply to the target school must be confirmed during stakeholder workshops [Decision required OQ-01].

| # | Problem | Consequence |
| --- | --- | --- |
| P1 | Student, guardian and enrolment data are held in multiple, inconsistent records | Duplicate or contradictory information; time spent reconciling records |
| P2 | Attendance is recorded on paper or in separate files | Late identification of absence patterns; laborious reporting |
| P3 | Marks are calculated manually or in personal spreadsheets | Risk of calculation errors and inconsistent application of grading rules |
| P4 | Fee invoices, payments and balances are tracked separately from student records | Difficulty determining accurate outstanding balances; risk of duplicate or unrecorded payments |
| P5 | Access to sensitive student information is not systematically controlled | Risk of unauthorised disclosure |
| P6 | Reports, certificates and report cards are prepared manually | Delays and inconsistent formatting |
| P7 | Changes to grades and financial records are not traceable | Limited accountability and difficulty investigating errors |
| P8 | Parents have limited, delayed visibility of attendance, results and fees | Weaker school–family communication |

## 2.3 Expected Operational Benefits

The benefits below are expected outcomes, contingent on successful implementation, data migration, user training and adoption. None has yet been achieved or measured.

- A single, authoritative record for each student across academic years.

- Consistent, rule-based calculation of grades using approved, configurable grading policies.

- Accurate, traceable invoice, payment and balance information.

- Faster preparation of class lists, report cards, receipts and administrative reports.

- Controlled access to information based on role and on the relationship between the user and the record.

- A complete audit trail for sensitive academic, financial and administrative changes.

- Timely information for parents and students through secure portals.

## 2.4 Principal Users

School Director, Deputy or Academic Administrator, Registrar, Teachers, Accountant, HR Officer, System Administrator, Students and Parents or Guardians (Section 5).

## 2.5 Main System Capabilities

| Area | Capabilities |
| --- | --- |
| Students | Admission, registration, profiles, guardians, documents, enrolment history, transfers, withdrawals, graduation |
| Academics | Academic years, terms, grade levels, classes, subjects, teacher assignments, calendars, timetables |
| Attendance | Daily and/or per-session attendance, corrections, absence alerts, attendance rates |
| Examinations | Assessments, components, weightings, score entry, configurable grading scales, approval, publication, report cards, transcripts |
| Finance | Fee structures, invoices, payments, allocations, concessions, refunds, reversals, receipts, balances, financial reports |
| Portals and communication | Parent and student portals, announcements, in-app notifications, optional email/SMS |
| Reporting and documents | Dashboards, PDF and Excel reports, certificates and transcripts from templates |
| Administration | Users, roles, permissions, system configuration, audit logs |

## 2.6 Proposed Technical Approach

The system is proposed as a three-tier web application:

- Frontend: Next.js, React, TypeScript, Tailwind CSS and shadcn/ui, providing a responsive interface for administrative users, teachers, parents and students.

- Backend: Python with FastAPI, exposing a versioned REST API. The backend enforces all business rules and authorisation; Pydantic validates requests and responses; SQLAlchemy provides data access; Alembic manages schema migrations.

- Database: PostgreSQL as the system of record, with constraints that protect referential and financial integrity.

- Reporting: WeasyPrint for PDF generation (preferred for Khmer text, subject to validation) and openpyxl for Excel exports.

- Operations: Git, Docker-based packaging, automated tests, environment-based configuration, structured logging and automated, tested database backups.

The system will initially serve one school [Assumption A-01], while the data model and architecture include provisions for future multi-school support (Section 10.12). English and Khmer support is assumed to be required [Assumption A-02], subject to confirmation of language and document-format policies [Decision required OQ-09].

# 3. Introduction

## 3.1 Purpose of this SRS

This SRS defines the functional requirements, business rules, quality attributes, architecture, data model, API conventions, user interface structure, use cases, reports, test approach, deployment considerations, risks and open decisions for the School Management System. It is intended to serve as the agreed baseline for implementation planning, design, development, testing and acceptance once approved.

## 3.2 Project Background

The school requires a modern, maintainable system to manage its administrative and academic operations. Specific details of the school — its type, size, academic policies, fee rules, hosting environment and regulatory obligations — have not yet been confirmed. This document therefore uses configurable business rules and clearly labelled provisional assumptions so that design work can begin without hard-coding policies that may change.

## 3.3 Business Objectives

| ID | Objective | Indicative Measure (to be agreed) |
| --- | --- | --- |
| BO-01 | Establish one authoritative student record | All active students registered with a unique student ID; no duplicate active records |
| BO-02 | Standardise academic assessment | All published results calculated by the system using approved grading rules |
| BO-03 | Improve accuracy of fee balances | Outstanding balances derived from recorded invoices, payments, refunds and approved adjustments, reconcilable to the transaction history |
| BO-04 | Protect student and financial information | Access restricted by role and record scope; sensitive changes audited |
| BO-05 | Reduce manual reporting effort | Standard reports and documents generated by the system |
| BO-06 | Improve communication with families | Parents can view permitted information for linked children through the portal |
| BO-07 | Ensure continuity of records | Automated, tested backups meeting agreed RPO and RTO |

## 3.4 Scope Summary

The system covers student management, academic structure, staff and teacher assignments, timetables, attendance, examinations and grades, fee and payment management, parent and student portals, notifications, reporting, document generation, configuration and audit logging. Detailed scope boundaries are given in Section 4.

## 3.5 Definitions and Abbreviations

| Term | Definition |
| --- | --- |
| Academic year | A configured period of study (for example, 2026–2027) containing one or more terms |
| API | Application Programming Interface — the documented HTTP interface between the frontend and backend |
| Assessment | An evaluated activity (for example, a quiz, midterm or final examination) for a class subject within a term |
| Assessment component | A weighted part of a subject’s term result (for example, “Coursework 40%”) grouping one or more assessments |
| Audit log | An append-only record of significant actions, including who, what, when and before/after values |
| Class (section) | A group of students within a grade level for an academic year (for example, Grade 7-A) |
| Concession | A discount, scholarship or waiver that reduces an amount payable |
| CRUD | Create, Read, Update, Delete — basic data operations |
| CSRF | Cross-Site Request Forgery |
| Enrolment | The record placing a student in a class for an academic year |
| Guardian | A parent or other adult with a recorded relationship to a student |
| Idempotency key | A client-supplied unique key that prevents a repeated request from being processed twice |
| Invoice | A statement of amounts charged to a student, composed of invoice items |
| MoSCoW | Prioritisation method: Must, Should, Could, Won’t (for this release) |
| MVP | Minimum Viable Product — the smallest release delivering core value |
| OWASP | Open Worldwide Application Security Project |
| Payment allocation | The assignment of all or part of a payment to one or more invoices |
| RBAC | Role-Based Access Control — permissions are granted to roles, and roles to users |
| Record scope | A restriction limiting a user to records related to them (for example, a teacher’s assigned classes) |
| Reversal | A compensating transaction that cancels the financial effect of an earlier transaction without deleting it |
| RPO | Recovery Point Objective — the maximum acceptable period of data loss, measured in time |
| RTO | Recovery Time Objective — the maximum acceptable time to restore service after a disruption |
| SMS | School Management System (this system). Where “SMS” refers to text messaging, the term SMS gateway or text message is used |
| SRS | Software Requirements Specification |
| Term | A subdivision of an academic year (term, semester or other configured period) |
| UAT | User Acceptance Testing — testing by school users to confirm the system meets agreed requirements |
| WCAG | Web Content Accessibility Guidelines |

## 3.6 References and Standards

The following documents are used as reference points. Their use does not imply that the system has been certified or assessed against them.

| Ref. | Document | Use in this SRS |
| --- | --- | --- |
| R1 | ISO/IEC/IEEE 29148:2018, Systems and software engineering — Life cycle processes — Requirements engineering | Structure and characteristics of good requirements |
| R2 | OWASP Top 10 (current edition) and OWASP Application Security Verification Standard (ASVS) 4.x | Reference for security requirements |
| R3 | OWASP Cheat Sheet Series (authentication, session management, file upload, CSRF) | Implementation guidance for security controls |
| R4 | W3C Web Content Accessibility Guidelines (WCAG) 2.2 | Proposed accessibility target (Level AA) |
| R5 | Unicode Standard (Khmer block U+1780–U+17FF) | Khmer text storage and rendering |
| R6 | RFC 9110 (HTTP Semantics) and RFC 9457 (Problem Details for HTTP APIs) | API conventions and error format |
| R7 | Applicable national laws, ministry regulations and school policies | To be identified by stakeholders [Decision required OQ-12] |

## 3.7 Document Conventions

- “Must”, “Should”, “Could” and “Won’t” in the Priority field follow MoSCoW. In requirement text, “shall” denotes a mandatory behaviour of the stated requirement.

- Identifiers are stable and unique: FR-<MODULE>-nnn (functional), BR-<AREA>-nnn (business rule), NFR-<CATEGORY>-nnn (non-functional), UC-nn (use case), RPT-nn (report), TST-nnn (test case), RISK-nn, A-nn (assumption), OQ-nn (open question), SD-nn (stakeholder decision).

- Module codes: AUTH (Authentication and Authorization), STU (Students), ACA (Academic Structure), STF (Staff), TTB (Timetable), ATT (Attendance), EXM (Examinations and Grades), FIN (Fees and Payments), PRT (Portals), NOT (Notifications), RPT (Reports and Dashboards), DOC (Documents), CFG (Configuration), AUD (Audit), FUT (Future modules).

- Permission keys are written in code style, for example student.create.

- Database tables and API paths are written in code style, for example enrollments and GET /api/v1/students.

- Monetary amounts are illustrative unless stated otherwise. The operating currency or currencies are not confirmed [Decision required OQ-08].

# 4. Project Scope

## 4.1 Feature Classification

| Classification | Meaning |
| --- | --- |
| Mandatory (Must) | Required for the first production release (MVP) |
| Recommended (Should) | Important; planned for the first release if capacity allows, otherwise the next release |
| Optional (Could) | Desirable; delivered only if time and budget permit |
| Future enhancement (Won’t — this release) | Acknowledged but deferred; architecture should not prevent it |

## 4.2 In Scope

| Module | Classification | Summary |
| --- | --- | --- |
| Authentication, roles and permissions | Mandatory | Secure login, RBAC with record scopes, account management |
| Student admission and registration | Mandatory | Applications, registration, profiles, guardians, documents, lifecycle events |
| Academic structure | Mandatory | Academic years, terms, grade levels, classes, subjects, assignments, calendar |
| Teacher and staff management | Mandatory (profiles, assignments); Optional (leave, staff attendance) | Staff records and teaching assignments |
| Timetable management | Recommended | Schedules with conflict detection |
| Attendance | Mandatory | Configurable daily and/or session attendance, corrections, alerts |
| Examinations and grades | Mandatory | Assessments, weighting, score entry, grading scales, approval, publication, report cards |
| Fee and payment management | Mandatory | Fee structures, invoices, payments, concessions, refunds, reversals, receipts, balances |
| Parent and student portals | Recommended | Read-only access to permitted, published information |
| Notifications and announcements | Mandatory (in-app); Optional (email, SMS gateway) | School communication |
| Reports and dashboards | Mandatory | Operational reports, PDF/Excel exports, dashboards |
| Document and certificate generation | Recommended | Templates, certificates, transcripts |
| System configuration | Mandatory | School profile, policies, numbering, languages |
| Audit logs | Mandatory | Traceability of sensitive operations |

## 4.3 Potential Future Scope

The following are excluded from the first release but should not be prevented by the architecture: library management; inventory and asset management; payroll; advanced analytics; external payment integrations (for example, bank or mobile-payment gateways); SMS gateway integrations beyond a basic optional connector; and multi-school management.

## 4.4 Out of Scope Unless Explicitly Approved

| Item | Reason for Exclusion | Boundary |
| --- | --- | --- |
| Full accounting or ERP (general ledger, payables, tax filing) | Distinct domain with separate controls | The SMS manages student fees and receivables only and can export financial data for an accounting system |
| Complex payroll processing | Requires statutory calculations and HR policy | Staff records are held; payroll is excluded |
| Online learning management (courses, assignments, e-learning content) | Separate product category | Grades and timetables only |
| Biometric attendance hardware | Hardware procurement and privacy implications | Attendance is entered through the web interface; an import interface may be considered later |
| Native mobile applications | Responsive web interface meets initial needs | Portals are mobile-responsive web pages |
| Government system integrations | Interfaces and obligations unknown | Data exports may be provided if formats are specified |

## 4.5 Core Application versus Optional Integrations

The core application (frontend, backend, database, report generation, file storage and in-app notifications) must operate fully without any external service. Optional integrations — email delivery, SMS gateway, external payment providers and external identity providers — are accessed only through backend integration adapters that:

- Are disabled by default and enabled through configuration.

- Fail safely: a failed external call must not roll back or corrupt core records (for example, a payment remains recorded even if the receipt email fails).

- Record delivery or call status for monitoring and retry.

- Store credentials only in the secret management mechanism (Section 16.5), never in source code or the database in plain text.

# 5. Stakeholders and User Roles

## 5.1 Stakeholders

| Stakeholder | Interest | Involvement |
| --- | --- | --- |
| School Director | Oversight, approval of policies, results and financial controls | Sponsor; approves SRS and key decisions |
| Academic Administrator | Academic structure, timetables, examinations, results | Requirements owner for academic modules |
| Registrar | Admissions, student records, enrolment, documents | Requirements owner for student modules |
| Accountant | Fees, invoices, payments, balances | Requirements owner for finance module |
| Teachers | Attendance, score entry, class information | Primary users; UAT participants |
| HR Officer | Staff records | Requirements owner for staff module |
| Parents and guardians | Visibility of children’s information | Portal users; consulted on portal usability |
| Students | Access to timetables, results and announcements | Portal users |
| IT / System Administrator | Operation, security, backups | Technical owner of the production environment |
| Project team | Delivery | Analysis, design, development, testing |

## 5.2 Access Control Model

Access is determined by three independent checks, all enforced by the backend:

- Authentication — the user is who they claim to be and the account is active.

- Role-based permission (RBAC) — at least one of the user’s roles grants the permission required by the operation (for example, attendance.record).

- Record-level scope — the specific record falls within the user’s scope.

| Scope | Applies to | Rule |
| --- | --- | --- |
| ALL | Administrative roles | All records of the school |
| ASSIGNED_CLASSES | Teacher | Only classes and class subjects assigned through teacher_assignments for the relevant academic year; for homeroom teachers, the whole homeroom class |
| LINKED_STUDENTS | Parent or Guardian | Only students linked through student_guardians with portal access enabled |
| SELF | Student, all staff for their own profile | Only the user’s own record |
| NONE | — | No access |

A permission without a matching scope grants no access. For example, a teacher holding student.view may view only students enrolled in their assigned classes, and only the fields permitted for teachers (Section 5.5).

## 5.3 Role Definitions

### 5.3.1 System Administrator (SYSADMIN)

| Aspect | Description |
| --- | --- |
| Responsibilities | User accounts, role assignment, permission configuration, system settings, integrations, monitoring of audit logs and backups |
| Information access | User accounts, roles, permissions, configuration, audit logs, system health. No routine access to grades, finance or sensitive student data unless additionally assigned an operational role |
| Operations | Create, deactivate and reactivate users; assign roles; configure permissions; manage settings; view audit logs |
| Restricted | Cannot approve or publish results; cannot record, reverse or approve financial transactions; cannot assign roles to their own account; cannot delete audit logs |
| Relevant reports | User activity report (RPT-13), user and role listing |

### 5.3.2 School Director (DIRECTOR)

| Aspect | Description |
| --- | --- |
| Responsibilities | Oversight of academic and financial operations; final approval of results publication and financial reversals, refunds and adjustments above configured limits |
| Information access | Read access to all academic, student, attendance and financial information (ALL) |
| Operations | Approve results, approve financial reversals/refunds/adjustments, publish announcements, view and export reports |
| Restricted | Does not perform routine data entry by default; cannot modify audit logs; cannot approve a request they initiated (segregation of duties, BR-FIN-009) |
| Relevant reports | All dashboards; enrolment, attendance, performance and financial summaries |

### 5.3.3 Academic Administrator (ACADADMIN)

| Aspect | Description |
| --- | --- |
| Responsibilities | Academic years, terms, grade levels, classes, subjects, teacher assignments, timetables, assessments, grading rules, results review and publication |
| Information access | Academic, enrolment, attendance and examination data for all classes; student profiles (non-financial) |
| Operations | Configure academic structure; manage timetables; create assessments; review and submit results for approval; publish approved results; approve attendance and grade corrections |
| Restricted | No financial transaction operations; cannot manage users or permissions |
| Relevant reports | Class lists, attendance summaries, examination results, class performance, report cards |

### 5.3.4 Registrar (REGISTRAR)

| Aspect | Description |
| --- | --- |
| Responsibilities | Admissions, registration, student and guardian records, enrolment, transfers, withdrawals, graduation, student documents, certificates |
| Information access | Full student and guardian profiles, enrolment history, documents; attendance and published results (read) |
| Operations | Create and edit students, guardians and admissions; enrol and transfer students; upload documents; issue certificates and transcripts |
| Restricted | Cannot enter or change scores; cannot record payments; cannot change permissions |
| Relevant reports | Enrolment report, class lists, student profile report, documents issued |

### 5.3.5 Teacher (TEACHER)

| Aspect | Description |
| --- | --- |
| Responsibilities | Record attendance and enter scores for assigned classes and subjects; view class information and timetables |
| Information access | ASSIGNED_CLASSES scope: class lists, limited student profiles (name, ID, photo, class, guardian contact if permitted by policy [Decision required OQ-14]), attendance and scores for assigned subjects |
| Operations | Record attendance (within the configured edit window); enter and edit scores before submission; submit scores; request corrections after submission |
| Restricted | Cannot view other classes, financial information, sensitive documents or medical notes; cannot publish results; cannot edit scores after submission without an approved correction |
| Relevant reports | Class list, attendance for own classes, subject result sheets |

### 5.3.6 Accountant (ACCOUNTANT)

| Aspect | Description |
| --- | --- |
| Responsibilities | Fee structures, invoice generation, payment recording, receipts, concessions within limits, requests for refunds and reversals, financial reports |
| Information access | Student identification and enrolment data needed for billing; all financial records |
| Operations | Configure fee structures (subject to approval if configured); generate and issue invoices; record payments; issue receipts; request reversals, refunds and adjustments |
| Restricted | Cannot approve own reversal, refund or adjustment requests; cannot view grades or sensitive student documents; cannot delete financial transactions |
| Relevant reports | Fee collection summary, outstanding fees, invoice statements, receipts |

### 5.3.7 HR Officer (HR)

| Aspect | Description |
| --- | --- |
| Responsibilities | Staff profiles, employment information and status; optional leave management |
| Information access | Staff records (ALL staff); no student academic or financial data |
| Operations | Create and edit staff profiles; change employment status; manage leave requests (optional module) |
| Restricted | Cannot create user accounts or assign roles (requests these from the System Administrator) |
| Relevant reports | Staff list, staff assignment summary, leave summary (optional) |

### 5.3.8 Student (STUDENT)

| Aspect | Description |
| --- | --- |
| Responsibilities | View own information |
| Information access | SELF scope: own profile (limited), timetable, attendance, published results, announcements; fee information only if enabled by policy [Decision required OQ-14] |
| Operations | View; update own notification preferences; download own published report cards (if enabled) |
| Restricted | No access to other students; no access to unpublished results; no edit of academic or financial records |
| Relevant reports | Own report card, own attendance history |

### 5.3.9 Parent or Guardian (GUARDIAN)

| Aspect | Description |
| --- | --- |
| Responsibilities | Monitor linked children’s progress and fees |
| Information access | LINKED_STUDENTS scope: profile summary, timetable, attendance, published results, fee statements and payment status, announcements |
| Operations | View; download statements and published report cards; manage own notification preferences and contact details (if enabled) |
| Restricted | No access to unlinked students or unpublished results; no edit of school records; access withdrawn if the relationship is ended or portal access disabled |
| Relevant reports | Children’s report cards, attendance history, invoice statements, receipts |

## 5.4 Role–Permission Matrix

Legend: V View · C Create · E Edit · D Deactivate / void (never physical deletion of protected records) · A Approve · P Publish · X Export · M Manage permissions · — No access. Scope qualifiers: (a) assigned classes only; (l) linked children only; (s) self only; (r) request only — requires approval by another user.

| Function | SYSADMIN | DIRECTOR | ACADADMIN | REGISTRAR | TEACHER | ACCOUNTANT | HR | STUDENT | GUARDIAN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Users and accounts | V C E D X | V | — | — | — | — | V (staff) | — | — |
| Roles and permissions | V M | V | — | — | — | — | — | — | — |
| System settings | V E | V | V | V | — | V | — | — | — |
| Academic structure | V | V X | V C E D X | V | V (a) | V | — | — | — |
| Admissions | — | V X | V | V C E D A X | — | V | — | — | — |
| Student profiles | — | V X | V X | V C E D X | V (a, limited) | V (billing fields) | — | V (s) | V (l) |
| Guardians and relationships | — | V | V | V C E D | V (a, contact only — OQ-14) | V | — | — | V (s) E (own contact, if enabled) |
| Enrolment, transfer, withdrawal | — | V A X | V A | V C E | V (a) | V | — | V (s) | V (l) |
| Staff profiles | V (account link) | V X | V | — | V (s) | — | V C E D X | — | — |
| Teacher assignments | — | V | V C E D | V | V (s) | — | V | — | — |
| Timetable | — | V | V C E D P X | V | V (a) | — | — | V (s) | V (l) |
| Attendance recording | — | V X | V C E X | V | V C E (a, within window) | — | — | V (s) | V (l) |
| Attendance correction (after window) | — | V | A | — | C (r, a) | — | — | — | — |
| Assessments and grading rules | — | V | V C E D | — | V (a) | — | — | — | — |
| Score entry | — | V | V | — | C E (a, before submission) | — | — | — | — |
| Results approval and publication | — | A | P X | V | V (a) | — | — | V (s, published) | V (l, published) |
| Grade correction after publication | — | A | C (r) | — | C (r, a) | — | — | — | — |
| Fee structures | — | V A | — | — | — | V C E D X | — | — | — |
| Invoices | — | V X | — | V | — | V C E (draft) D (void) X | — | V (s, if enabled) | V (l) |
| Payments and receipts | — | V X | — | — | — | V C X | — | V (s, if enabled) | V (l) |
| Reversals, refunds, adjustments | — | A | — | — | — | C (r) | — | — | — |
| Announcements | V | V C P | V C P | V C | V C (a, class-level) | V C | V C (staff) | V | V |
| Reports and dashboards | V (technical) | V X | V X (academic) | V X (student) | V (a) | V X (finance) | V X (staff) | V (s) | V (l) |
| Documents and certificates | — | V A | V | V C X | — | — | — | V (s, issued) | V (l, issued) |
| Audit logs | V X | V X | V (academic events) | — | — | V (finance events) | — | — | — |

The matrix is the proposed default configuration. Final assignments require approval [Decision required SD-03].

## 5.5 Field-Level Restrictions

Some fields within an accessible record are further restricted:

| Data Category | Examples | Default Access |
| --- | --- | --- |
| Identity and enrolment | Name, student ID, class, photograph | All staff roles with scope |
| Contact details | Address, phone, guardian contacts | Registrar, Academic Administrator, Director; teachers only if approved (OQ-14) |
| Sensitive personal information | Medical notes, special educational needs, custody restrictions | Registrar and Director; others only through an explicit permission student.sensitive.view |
| Financial information | Invoices, payments, balances | Accountant, Director, the student’s guardians; students only if enabled |
| Unpublished results | Scores before publication | Assigned teachers, Academic Administrator, Director |

## 5.6 Configuring Permissions Safely

Administrators configure permissions through roles, not by editing individual users, subject to these controls:

- Permission catalogue. Permissions are defined by the system (seeded through migrations) and cannot be invented through the user interface; administrators assign existing permissions to roles.

- Protected permissions. Permissions marked sensitive (for example, role.manage, payment.reverse.approve, result.publish, audit.view) can be granted only by a user holding role.manage, require a reason, and generate an audit event and an alert to the Director.

- No self-elevation. A user cannot assign roles or permissions to their own account (BR-SEC-003).

- Segregation of duties. The system prevents combinations configured as conflicting (for example, the same user requesting and approving a payment reversal) at the time of approval, regardless of role combinations.

- Built-in roles are templates. The nine default roles can be copied and adjusted; the System Administrator role cannot be deleted, and at least one active System Administrator must always exist.

- Review. A permission review report lists users, roles and sensitive permissions for periodic review by the Director.

# 6. Functional Requirements

## 6.0 Conventions and Summary

Each functional requirement is presented in the format below. Priorities use MoSCoW: Must (required for the first release), Should (important; first release if capacity allows), Could (desirable), Won’t (not in this release). All requirements remain subject to stakeholder approval while this document is in draft. Acceptance criteria are numbered within each requirement and are traced to test cases in Section 15.

| Field | Description |
| --- | --- |
| Requirement ID | Unique identifier, such as FR-STU-001 |
| Module | Functional module |
| Requirement Title | Short descriptive title |
| Requirement Description | Specific system behaviour |
| Priority | Must, Should, Could, or Won’t for this release |
| Actor | User or system component |
| Preconditions | Conditions required before execution |
| Expected Result | Expected outcome |
| Acceptance Criteria | Verifiable conditions |
| Dependencies | Related requirements |

Summary of functional requirements by module and priority

| Section | Module | Code | Must | Should | Could | Won’t | Total |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6.1 | Authentication and Authorization | AUTH | 12 | 1 | 0 | 0 | 13 |
| 6.2 | Student Admission and Registration | STU | 14 | 3 | 0 | 0 | 17 |
| 6.3 | Academic Structure | ACA | 9 | 2 | 0 | 0 | 11 |
| 6.4 | Teacher and Staff Management | STF | 6 | 2 | 2 | 0 | 10 |
| 6.5 | Timetable Management | TTB | 0 | 8 | 1 | 0 | 9 |
| 6.6 | Attendance Management | ATT | 9 | 3 | 1 | 0 | 13 |
| 6.7 | Examination and Grade Management | EXM | 14 | 3 | 1 | 0 | 18 |
| 6.8 | Fee and Payment Management | FIN | 19 | 3 | 0 | 0 | 22 |
| 6.9 | Parent and Student Portals | PRT | 1 | 9 | 0 | 0 | 10 |
| 6.10 | Notifications and Announcements | NOT | 2 | 5 | 3 | 0 | 10 |
| 6.11 | Reports and Dashboards | RPT | 8 | 3 | 0 | 0 | 11 |
| 6.12 | Document and Certificate Management | DOC | 3 | 5 | 1 | 0 | 9 |
| 6.13 | System Configuration | CFG | 9 | 2 | 0 | 0 | 11 |
| 6.14 | Audit Logs | AUD | 5 | 3 | 0 | 0 | 8 |
| 6.15 | Optional Future Modules | FUT | 0 | 0 | 0 | 6 | 6 |
|  | Total |  | 111 | 52 | 9 | 6 | 178 |

## 6.1 Authentication and Authorization

This module establishes user identity and enforces what each user may do. All checks are performed by the backend (Section 9); the frontend only hides controls the user cannot use. The access model is described in Section 5.2.

Requirements summary — Authentication and Authorization

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-AUTH-001 | User login | Must | All users |
| FR-AUTH-002 | User logout | Must | All users |
| FR-AUTH-003 | Password reset | Must | All users; SYSADMIN |
| FR-AUTH-004 | Account activation and deactivation | Must | SYSADMIN |
| FR-AUTH-005 | Role-based access control | Must | System |
| FR-AUTH-006 | Record-level access scope | Must | System |
| FR-AUTH-007 | Role and permission management | Must | SYSADMIN |
| FR-AUTH-008 | Session management | Must | System; all users |
| FR-AUTH-009 | Login throttling and lockout | Must | System |
| FR-AUTH-010 | Password policy | Must | System |
| FR-AUTH-011 | Multi-factor authentication for privileged users | Should | SYSADMIN, DIRECTOR, ACCOUNTANT |
| FR-AUTH-012 | Login auditing | Must | System |
| FR-AUTH-013 | Forced password change | Must | All users |

| FR-AUTH-001 | User login |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall authenticate users by username or email address and password, and on success establish an authenticated session. |
| Priority | Must |
| Actor | All users |
| Preconditions | User account exists and is active. |
| Expected Result | User is signed in and redirected to the dashboard for their role(s). |
| Acceptance Criteria | (1) Valid credentials create a session and return the user profile, roles and effective permissions. (2) Invalid credentials return a generic message that does not reveal whether the username exists. (3) Deactivated or locked accounts cannot sign in. (4) A login audit event is written for every success and failure. |
| Dependencies | FR-AUTH-008, FR-AUTH-009, FR-AUTH-012 |

| FR-AUTH-002 | User logout |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall allow users to sign out, invalidating the current session on the server. |
| Priority | Must |
| Actor | All users |
| Preconditions | User is signed in. |
| Expected Result | Session and refresh token are revoked; the user is returned to the login page. |
| Acceptance Criteria | (1) After logout, reuse of the previous session or refresh token is rejected with HTTP 401. (2) Logout is recorded in the audit log. |
| Dependencies | FR-AUTH-008 |

| FR-AUTH-003 | Password reset |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall support (a) self-service reset through a single-use, time-limited link sent to the verified email address when email is enabled, and (b) administrator-initiated reset that issues a temporary password requiring change at next login. |
| Priority | Must |
| Actor | All users; SYSADMIN |
| Preconditions | Account exists. For self-service reset, email delivery is configured (FR-NOT-006). |
| Expected Result | User sets a new password; all existing sessions of that user are revoked. |
| Acceptance Criteria | (1) The reset request response is identical whether or not the account exists. (2) Reset tokens expire after a configurable period (proposed default 30 minutes) and can be used once. (3) The new password satisfies the password policy (FR-AUTH-010). (4) All other active sessions are revoked after reset. (5) Reset events are audited. |
| Dependencies | FR-AUTH-010, FR-NOT-006 |

| FR-AUTH-004 | Account activation and deactivation |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall allow authorised administrators to create accounts in a pending state, activate them (by invitation link or temporary password), deactivate them and reactivate them. Accounts are never physically deleted while referenced by records. |
| Priority | Must |
| Actor | SYSADMIN |
| Preconditions | Administrator holds user.manage. |
| Expected Result | Account status changes to Pending, Active or Inactive; inactive accounts cannot sign in and their sessions are revoked immediately. |
| Acceptance Criteria | (1) Deactivation revokes all active sessions within one minute. (2) Deactivated users remain visible as authors in historical records and audit logs. (3) The last active System Administrator account cannot be deactivated. (4) Status changes record the reason and are audited. |
| Dependencies | FR-AUTH-008, FR-AUD-001 |

| FR-AUTH-005 | Role-based access control |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall check, for every API request, that the authenticated user holds a role granting the permission mapped to the endpoint and action. |
| Priority | Must |
| Actor | System |
| Preconditions | Permission catalogue and role assignments are configured. |
| Expected Result | Unauthorised requests are rejected with HTTP 403 and no data disclosure. |
| Acceptance Criteria | (1) Every API endpoint is mapped to at least one permission or is explicitly marked public (login, password-reset request, health check). (2) An automated test verifies that unmapped endpoints cause the test suite to fail. (3) Authorisation decisions do not depend on frontend state. |
| Dependencies | FR-AUTH-006, FR-AUTH-007, NFR-SEC-002 |

| FR-AUTH-006 | Record-level access scope |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall restrict access to individual records according to the scope attached to the user’s role (ALL, ASSIGNED_CLASSES, LINKED_STUDENTS, SELF), applied in database queries rather than after data retrieval. |
| Priority | Must |
| Actor | System |
| Preconditions | User holds the relevant permission. |
| Expected Result | Only in-scope records are returned or modified; out-of-scope record requests return HTTP 404 to avoid disclosing existence. |
| Acceptance Criteria | (1) A teacher requesting a student not enrolled in an assigned class receives 404. (2) A guardian can retrieve only students linked with portal access enabled. (3) List endpoints return only in-scope records and counts. (4) Scope rules are covered by automated authorisation tests (TST-080 to TST-086). |
| Dependencies | FR-AUTH-005, FR-STU-008, FR-STF-005 |

| FR-AUTH-007 | Role and permission management |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall allow authorised users to create, copy, rename and deactivate roles; assign permissions from the system permission catalogue to roles; and assign roles to users, subject to the safeguards in Section 5.6. |
| Priority | Must |
| Actor | SYSADMIN |
| Preconditions | User holds role.manage (roles and permissions) or user.manage (assigning non-sensitive roles). |
| Expected Result | Role definitions and assignments are updated and effective from the next request. |
| Acceptance Criteria | (1) Users cannot assign roles to themselves. (2) Granting a sensitive permission requires a reason and notifies the Director. (3) Built-in System Administrator role cannot be deleted. (4) All changes record before/after values in the audit log. |
| Dependencies | FR-AUD-001, BR-SEC-003 |

| FR-AUTH-008 | Session management |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall issue short-lived access tokens and rotating refresh tokens stored in secure, HttpOnly cookies; enforce idle and absolute session timeouts; and allow users to view and revoke their active sessions. |
| Priority | Must |
| Actor | System; all users |
| Preconditions | User is authenticated. |
| Expected Result | Sessions expire as configured and can be revoked. |
| Acceptance Criteria | (1) Proposed defaults: access token 15 minutes, idle timeout 30 minutes, absolute lifetime 12 hours (configurable). (2) Refresh token reuse after rotation revokes the whole session family. (3) Users can list and revoke their own sessions; SYSADMIN can revoke any user’s sessions. |
| Dependencies | NFR-SEC-004 |

| FR-AUTH-009 | Login throttling and lockout |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall limit repeated failed login attempts per account and per source address and temporarily lock accounts after a configurable number of consecutive failures. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Brute-force attempts are slowed or blocked. |
| Acceptance Criteria | (1) Proposed default: 5 consecutive failures lock the account for 15 minutes. (2) Per-IP rate limit applies to the login endpoint (NFR-SEC-009). (3) Lockouts are audited and visible to SYSADMIN, who may unlock accounts. |
| Dependencies | NFR-SEC-009 |

| FR-AUTH-010 | Password policy |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall enforce a configurable password policy: minimum length (proposed 12 characters for staff, 10 for portal users), rejection of common or breached passwords from a bundled list, and no forced periodic rotation unless required by policy. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Weak passwords are rejected with a clear message. |
| Acceptance Criteria | (1) Passwords shorter than the minimum are rejected. (2) Passwords on the deny-list are rejected. (3) Passwords are stored only as Argon2id (or bcrypt) hashes (NFR-SEC-003). |
| Dependencies | NFR-SEC-003 |

| FR-AUTH-011 | Multi-factor authentication for privileged users |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system should support time-based one-time passwords (TOTP) as a second factor and allow MFA to be required for roles holding sensitive permissions. |
| Priority | Should |
| Actor | SYSADMIN, DIRECTOR, ACCOUNTANT |
| Preconditions | MFA enabled in configuration. |
| Expected Result | Privileged users complete a second factor at login. |
| Acceptance Criteria | (1) When MFA is required for a role, users with that role cannot complete login without a valid TOTP code. (2) Recovery codes are issued once and stored hashed. (3) MFA enrolment and reset are audited. |
| Dependencies | FR-AUTH-001, NFR-SEC-001 |

| FR-AUTH-012 | Login auditing |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall record successful and failed logins, logouts, lockouts, password changes and resets, MFA events and session revocations with timestamp, user identifier (or attempted username), source IP address and user agent. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Authentication events are available in the audit log and user activity report. |
| Acceptance Criteria | (1) Each listed event produces exactly one audit entry. (2) Passwords and tokens are never written to logs. |
| Dependencies | FR-AUD-001, RPT-13 |

| FR-AUTH-013 | Forced password change |
| --- | --- |
| Module | Authentication and Authorization |
| Description | The system shall require users who sign in with a temporary password to set a new password before accessing any other function. |
| Priority | Must |
| Actor | All users |
| Preconditions | Account flagged must_change_password. |
| Expected Result | User sets a compliant password; the flag is cleared. |
| Acceptance Criteria | (1) All API calls other than password change return HTTP 403 with code PASSWORD_CHANGE_REQUIRED until the password is changed. |
| Dependencies | FR-AUTH-003, FR-AUTH-004 |

## 6.2 Student Admission and Registration

This module manages a student from application to graduation or withdrawal. A student has one permanent record and many enrolment records over time (BR-STU-003).

Student lifecycle statuses: Applicant → Registered → Enrolled → (Transferred within school) → Withdrawn / Transferred Out / Graduated / Completed. Admission application statuses: Draft, Submitted, Under Review, Accepted, Waitlisted, Rejected, Withdrawn, Converted (to student).

Requirements summary — Student Admission and Registration

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-STU-001 | Admission application | Must | REGISTRAR |
| FR-STU-002 | Admission decision | Must | REGISTRAR; DIRECTOR (if approval configured) |
| FR-STU-003 | Student registration | Must | REGISTRAR |
| FR-STU-004 | Unique student identifier | Must | System |
| FR-STU-005 | Student profile | Must | REGISTRAR |
| FR-STU-006 | Photograph and document upload | Must | REGISTRAR |
| FR-STU-007 | Guardian records | Must | REGISTRAR |
| FR-STU-008 | Student–guardian relationships | Must | REGISTRAR |
| FR-STU-009 | Duplicate detection | Should | System; REGISTRAR |
| FR-STU-010 | Enrolment history | Must | REGISTRAR; ACADADMIN |
| FR-STU-011 | Class assignment (enrolment) | Must | REGISTRAR |
| FR-STU-012 | Transfer between classes | Must | REGISTRAR; ACADADMIN (approval if configured) |
| FR-STU-013 | Withdrawal and transfer out | Must | REGISTRAR |
| FR-STU-014 | Graduation and completion | Must | REGISTRAR; ACADADMIN |
| FR-STU-015 | Search and filtering | Must | Staff roles with student.view |
| FR-STU-016 | Promotion to next academic year | Should | REGISTRAR; ACADADMIN |
| FR-STU-017 | Bulk import | Should | REGISTRAR; SYSADMIN |

| FR-STU-001 | Admission application |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall record admission applications, including applicant details, requested grade level and academic year, guardian details, previous school and supporting documents. |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | Target academic year exists and admissions are open (configurable). |
| Expected Result | Application saved with status Draft or Submitted and an application number. |
| Acceptance Criteria | (1) Required fields are validated (configurable list, BR-STU-007). (2) Application number is generated according to the numbering convention (FR-CFG-006). (3) Supporting documents can be attached (FR-STU-006). |
| Dependencies | FR-ACA-001, FR-CFG-006 |

| FR-STU-002 | Admission decision |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall support review of applications and recording of decisions (Accepted, Waitlisted, Rejected, Withdrawn) with reason, decision date and decision maker. |
| Priority | Must |
| Actor | REGISTRAR; DIRECTOR (if approval configured) |
| Preconditions | Application is Submitted or Under Review. |
| Expected Result | Application status updated; applicant optionally notified. |
| Acceptance Criteria | (1) Only users with admission.decide can record decisions. (2) Rejected and withdrawn applications become read-only. (3) Decisions are audited. |
| Dependencies | FR-STU-001, FR-NOT-004 |

| FR-STU-003 | Student registration |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall create a student record either by converting an Accepted application (copying applicant and guardian data) or by direct registration. |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | Application Accepted, or user holds student.create. |
| Expected Result | Student record created with status Registered and a unique student ID. |
| Acceptance Criteria | (1) Converted applications are marked Converted and linked to the student record. (2) Guardian records are created or linked without duplication (FR-STU-009). (3) Registration is a single database transaction: student, guardians and links are all saved or none. |
| Dependencies | FR-STU-004, FR-STU-007, FR-STU-008 |

| FR-STU-004 | Unique student identifier |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall generate a unique, immutable student ID according to a configurable pattern (for example {YYYY}{SEQ:5}), allocated from a database sequence that is safe under concurrent registration. |
| Priority | Must |
| Actor | System |
| Preconditions | Numbering convention configured. |
| Expected Result | Each student receives one ID that is never reused, even after withdrawal. |
| Acceptance Criteria | (1) Concurrent registrations never produce duplicate IDs (verified by TST-006). (2) The ID cannot be edited after creation; corrections require creating an alias with audit. (3) A database unique constraint protects the ID. |
| Dependencies | FR-CFG-006, BR-STU-001 |

| FR-STU-005 | Student profile |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall maintain student profiles with names in English and Khmer (Unicode), date of birth, gender (values configurable), nationality, contact address, previous schooling, and optional sensitive fields (medical notes, special needs, custody notes) subject to field-level permissions. |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | Student exists; user holds student.edit. |
| Expected Result | Profile updated with change history. |
| Acceptance Criteria | (1) Khmer and Latin names are stored, searched and displayed correctly (NFR-CMP-004). (2) Sensitive fields are returned only to users with student.sensitive.view. (3) Every change records before/after values in the audit log. |
| Dependencies | FR-AUD-001, NFR-PRV-001 |

| FR-STU-006 | Photograph and document upload |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall allow a student photograph and documents (for example, birth certificate, previous reports) to be uploaded, typed and associated with the student. |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | File type and size limits configured. |
| Expected Result | File stored in file storage; metadata recorded in stored_files and student_documents. |
| Acceptance Criteria | (1) Only permitted types are accepted (proposed: JPEG, PNG, PDF) and content type is verified. (2) Maximum size enforced (proposed default 10 MB). (3) Files are served only through authorised API requests, never by public URL. |
| Dependencies | NFR-SEC-012, FR-DOC-001 |

| FR-STU-007 | Guardian records |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall maintain guardian records (names, relationship type, phone numbers, email, address, occupation, preferred language) independently of students so that one guardian may be linked to several students. |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | User holds guardian.manage. |
| Expected Result | Guardian created or updated. |
| Acceptance Criteria | (1) Phone and email formats validated. (2) A guardian may be linked to multiple students without duplicate guardian records. |
| Dependencies | FR-STU-008 |

| FR-STU-008 | Student–guardian relationships |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall link students and guardians with attributes: relationship (mother, father, legal guardian, other), primary contact flag, emergency contact flag, financially responsible flag, portal access flag, and authorised pick-up flag, with effective dates. |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | Student and guardian exist. |
| Expected Result | Relationship created, updated or ended. |
| Acceptance Criteria | (1) Each active student has at least one guardian marked primary contact (BR-STU-005). (2) Ending a relationship or clearing the portal flag removes portal access to that student immediately. (3) Relationship changes are audited. |
| Dependencies | FR-AUTH-006, FR-PRT-010 |

| FR-STU-009 | Duplicate detection |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system should warn of possible duplicate students or guardians on creation, matching on name (Latin and Khmer), date of birth and guardian phone number. |
| Priority | Should |
| Actor | System; REGISTRAR |
| Preconditions | None. |
| Expected Result | User sees potential matches and either links to an existing record or confirms a new one with a reason. |
| Acceptance Criteria | (1) An exact match on name and date of birth displays a warning before saving. (2) Overriding the warning records the reason in the audit log. |
| Dependencies | FR-STU-003 |

| FR-STU-010 | Enrolment history |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall display all enrolment records of a student across academic years, including class, dates, status and reason for any change. |
| Priority | Must |
| Actor | REGISTRAR; ACADADMIN |
| Preconditions | Student exists. |
| Expected Result | Complete, chronological enrolment history shown. |
| Acceptance Criteria | (1) History includes closed academic years and is read-only for closed years. (2) History is available in the student profile report (RPT-03). |
| Dependencies | FR-ACA-010, BR-STU-003 |

| FR-STU-011 | Class assignment (enrolment) |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall enrol a registered student in a class of an academic year, with an enrolment date. |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | Student status Registered or Enrolled; class exists in an open academic year; class capacity rules satisfied. |
| Expected Result | Enrolment created with status Active; student status becomes Enrolled. |
| Acceptance Criteria | (1) A student cannot hold more than one active enrolment in the same academic year (BR-STU-004). (2) Capacity is enforced according to configuration (hard block or warning with override permission) (BR-ACA-004). (3) Enrolment triggers invoice eligibility for the year (FR-FIN-006). |
| Dependencies | FR-ACA-004, FR-ACA-008, BR-STU-004 |

| FR-STU-012 | Transfer between classes |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall move a student from one class to another within the same academic year by ending the current enrolment and creating a new one with the transfer date and reason. |
| Priority | Must |
| Actor | REGISTRAR; ACADADMIN (approval if configured) |
| Preconditions | Active enrolment exists; target class has capacity. |
| Expected Result | Previous enrolment status Transferred with end date; new enrolment Active. |
| Acceptance Criteria | (1) Attendance and scores already recorded remain linked to the original class subject. (2) The student appears in the target class lists from the effective date. (3) Transfer is a single transaction and is audited. |
| Dependencies | FR-STU-011, BR-STU-006 |

| FR-STU-013 | Withdrawal and transfer out |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall record withdrawal or transfer to another school with effective date, reason and destination school (if known). |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | Student has an active enrolment. |
| Expected Result | Enrolment ended; student status Withdrawn or Transferred Out; portal access for the student account disabled according to policy. |
| Acceptance Criteria | (1) Outstanding balances remain visible and are not automatically written off. (2) The student no longer appears on active class lists after the effective date. (3) A withdrawal or leaving certificate can be issued (FR-DOC-005). |
| Dependencies | FR-FIN-018, FR-DOC-005 |

| FR-STU-014 | Graduation and completion |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall record graduation or programme completion for individual students or in bulk for a final-year class. |
| Priority | Must |
| Actor | REGISTRAR; ACADADMIN |
| Preconditions | Final results approved (FR-EXM-011) where required by policy. |
| Expected Result | Enrolment status Completed; student status Graduated with graduation date. |
| Acceptance Criteria | (1) Bulk graduation shows a preview of affected students before confirmation. (2) Graduated students are excluded from active lists but remain searchable. |
| Dependencies | FR-EXM-011, FR-DOC-005 |

| FR-STU-015 | Search and filtering |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system shall provide search by student ID, Latin or Khmer name (partial match), guardian phone number, and filters by academic year, grade level, class, status and gender, with sorting and pagination. |
| Priority | Must |
| Actor | Staff roles with student.view |
| Preconditions | User holds student.view. |
| Expected Result | Matching, in-scope students are listed. |
| Acceptance Criteria | (1) Search returns results within NFR-PERF-002 targets. (2) Khmer partial-name search returns expected matches (TST-011). (3) Results respect record scope (FR-AUTH-006). |
| Dependencies | NFR-PERF-002, NFR-CMP-004 |

| FR-STU-016 | Promotion to next academic year |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system should support bulk promotion of students from classes in one academic year to classes in the next, based on a promotion decision (Promote, Repeat, Graduate, Leave) for each student. |
| Priority | Should |
| Actor | REGISTRAR; ACADADMIN |
| Preconditions | Next academic year and classes exist; promotion decisions recorded. |
| Expected Result | New enrolments created in the next year; previous enrolments marked Completed. |
| Acceptance Criteria | (1) Preview lists every student and the target class before confirmation. (2) Students marked Leave are not enrolled. (3) Operation is atomic per class. |
| Dependencies | FR-ACA-011, FR-EXM-017 |

| FR-STU-017 | Bulk import |
| --- | --- |
| Module | Student Admission and Registration |
| Description | The system should import students and guardians from a provided Excel template for initial data migration, with validation and a dry-run report. |
| Priority | Should |
| Actor | REGISTRAR; SYSADMIN |
| Preconditions | Import template completed. |
| Expected Result | Valid rows imported; invalid rows reported with reasons. |
| Acceptance Criteria | (1) Dry run makes no changes and lists all errors. (2) Import is atomic: either all valid rows are imported or none if the user selects all-or-nothing mode. (3) Import is audited with file name and row counts. |
| Dependencies | FR-STU-003, FR-STU-009 |

## 6.3 Academic Structure

The academic structure provides the framework that enrolment, timetables, attendance, assessments and fees reference. Labels (for example “Term”, “Semester”, “Grade”, “Year Level”) and the number of terms are configurable [Decision required OQ-04].

Requirements summary — Academic Structure

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-ACA-001 | Academic years | Must | ACADADMIN |
| FR-ACA-002 | Terms | Must | ACADADMIN |
| FR-ACA-003 | Grade levels | Must | ACADADMIN |
| FR-ACA-004 | Classes and sections | Must | ACADADMIN |
| FR-ACA-005 | Subjects | Must | ACADADMIN |
| FR-ACA-006 | Subject assignment to classes | Must | ACADADMIN |
| FR-ACA-007 | Academic calendar | Should | ACADADMIN |
| FR-ACA-008 | Enrolment limits | Must | System |
| FR-ACA-009 | Configurable academic structure | Must | ACADADMIN; SYSADMIN |
| FR-ACA-010 | Historical academic records | Must | System |
| FR-ACA-011 | Copy structure from previous year | Should | ACADADMIN |

| FR-ACA-001 | Academic years |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall manage academic years with name, start date, end date and status (Planned, Open, Closed), and designate exactly one year as current. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | User holds academic.configure. |
| Expected Result | Academic year created or updated. |
| Acceptance Criteria | (1) Date ranges of academic years do not overlap (BR-ACA-001). (2) Only one year can be current. (3) Closing a year requires that results are published and makes its records read-only (FR-ACA-010). |
| Dependencies | FR-ACA-010, BR-ACA-001 |

| FR-ACA-002 | Terms |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall manage terms within an academic year with name, sequence, start and end dates. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Academic year exists and is not Closed. |
| Expected Result | Terms defined for the year. |
| Acceptance Criteria | (1) Term dates fall within the academic year and do not overlap. (2) The number of terms per year is configurable (one or more). |
| Dependencies | FR-ACA-001 |

| FR-ACA-003 | Grade levels |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall manage grade levels with code, names (English/Khmer), sequence and, optionally, an education stage (for example primary, lower secondary). |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | None. |
| Expected Result | Grade levels available for classes, subjects and fee structures. |
| Acceptance Criteria | (1) Grade level codes are unique. (2) A grade level referenced by records can be deactivated but not deleted. |
| Dependencies | — |

| FR-ACA-004 | Classes and sections |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall manage classes for an academic year and grade level, with name, capacity, default classroom and homeroom teacher. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Academic year and grade level exist. |
| Expected Result | Class available for enrolment. |
| Acceptance Criteria | (1) Class name is unique within the academic year. (2) Capacity is a positive integer or empty (no limit). (3) Homeroom teacher must be an active staff member. |
| Dependencies | FR-ACA-001, FR-ACA-003, FR-STF-006 |

| FR-ACA-005 | Subjects |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall maintain a subject catalogue with code, names (English/Khmer), subject type (core, elective, other) and active flag. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | None. |
| Expected Result | Subjects available for assignment. |
| Acceptance Criteria | (1) Subject codes are unique. (2) Subjects used in historical results cannot be deleted, only deactivated. |
| Dependencies | — |

| FR-ACA-006 | Subject assignment to classes |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall define which subjects are taught to each class in an academic year (class_subjects), optionally created from a grade-level curriculum template, including weekly periods and whether the subject counts toward the overall average. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Class and subjects exist. |
| Expected Result | Class subjects defined; teachers can be assigned (FR-STF-005). |
| Acceptance Criteria | (1) A subject can be assigned to a class only once per academic year. (2) Removing a class subject with recorded attendance or scores is blocked; it can only be deactivated. |
| Dependencies | FR-ACA-004, FR-ACA-005 |

| FR-ACA-007 | Academic calendar |
| --- | --- |
| Module | Academic Structure |
| Description | The system should maintain calendar events for each academic year: holidays, non-school days, examination periods, and events, with option to mark days as non-attendance days. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Academic year exists. |
| Expected Result | Calendar available to attendance, timetable and portals. |
| Acceptance Criteria | (1) Attendance cannot be required on non-school days. (2) Calendar is visible to staff and portals according to visibility setting. |
| Dependencies | FR-ATT-001, FR-PRT-004 |

| FR-ACA-008 | Enrolment limits |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall enforce class capacity during enrolment and transfers according to configuration: block when full, or warn and allow override by users holding enrollment.override_capacity. |
| Priority | Must |
| Actor | System |
| Preconditions | Class capacity defined. |
| Expected Result | Over-capacity enrolments are blocked or recorded with an override reason. |
| Acceptance Criteria | (1) Concurrent enrolments cannot exceed capacity in block mode (row locking on the class). (2) Overrides are audited. |
| Dependencies | FR-STU-011, BR-ACA-004 |

| FR-ACA-009 | Configurable academic structure |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall allow labels for periods and levels, number of terms, attendance mode and assessment structure to be configured per academic year without code changes. |
| Priority | Must |
| Actor | ACADADMIN; SYSADMIN |
| Preconditions | User holds settings.manage or academic.configure. |
| Expected Result | Configuration applies to the selected academic year. |
| Acceptance Criteria | (1) Changing configuration for a new year does not alter records of closed years. |
| Dependencies | FR-CFG-002 |

| FR-ACA-010 | Historical academic records |
| --- | --- |
| Module | Academic Structure |
| Description | The system shall preserve classes, enrolments, assessments, scores and results of closed academic years as read-only records, reflecting the names and structure in force at that time. |
| Priority | Must |
| Actor | System |
| Preconditions | Academic year Closed. |
| Expected Result | Historical data unchanged by subsequent configuration changes. |
| Acceptance Criteria | (1) Edits to closed-year records are rejected except through the grade correction workflow (FR-EXM-016) by authorised users. (2) Renaming a subject or class in a later year does not change historical reports. |
| Dependencies | BR-ACA-006, BR-DAT-002 |

| FR-ACA-011 | Copy structure from previous year |
| --- | --- |
| Module | Academic Structure |
| Description | The system should copy grade levels, classes, class subjects, assessment structures and fee structures from a previous year into a new year as a draft for editing. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Target year Planned. |
| Expected Result | Draft structure created. |
| Acceptance Criteria | (1) A preview shows the items to be copied. (2) Copied items are independent of the source and editable. |
| Dependencies | FR-ACA-001, FR-FIN-002 |

## 6.4 Teacher and Staff Management

Staff records hold employment information; they are separate from user accounts so that staff without system access can be recorded, and accounts can be deactivated without losing staff history.

Requirements summary — Teacher and Staff Management

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-STF-001 | Staff profiles | Must | HR |
| FR-STF-002 | Employment information | Must | HR |
| FR-STF-003 | Employment status | Must | HR |
| FR-STF-004 | Link staff to user account | Must | SYSADMIN |
| FR-STF-005 | Teacher assignments | Must | ACADADMIN |
| FR-STF-006 | Homeroom (class teacher) assignment | Must | ACADADMIN |
| FR-STF-007 | Assignment history | Should | ACADADMIN; HR |
| FR-STF-008 | Staff documents | Should | HR |
| FR-STF-009 | Leave requests (optional) | Could | Staff; HR; DIRECTOR |
| FR-STF-010 | Staff attendance (optional) | Could | HR |

| FR-STF-001 | Staff profiles |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system shall maintain staff profiles with staff number, names (English/Khmer), gender, date of birth, contact details, qualifications and photograph. |
| Priority | Must |
| Actor | HR |
| Preconditions | User holds staff.manage. |
| Expected Result | Staff record created or updated. |
| Acceptance Criteria | (1) Staff number is unique. (2) Profile changes are audited. |
| Dependencies | FR-CFG-006 |

| FR-STF-002 | Employment information |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system shall record position, department, employment type (full-time, part-time, contract), start date, end date and teaching eligibility. |
| Priority | Must |
| Actor | HR |
| Preconditions | Staff record exists. |
| Expected Result | Employment information available for assignments and reports. |
| Acceptance Criteria | (1) Only staff marked teaching-eligible can be assigned to class subjects. |
| Dependencies | FR-STF-005 |

| FR-STF-003 | Employment status |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system shall record employment status changes (Active, On Leave, Suspended, Resigned, Terminated, Retired) with effective date and reason, and keep the history. |
| Priority | Must |
| Actor | HR |
| Preconditions | Staff record exists. |
| Expected Result | Status updated; history retained. |
| Acceptance Criteria | (1) Staff with a non-active status cannot receive new assignments. (2) Existing future assignments are flagged for reassignment when status becomes non-active. (3) HR may request deactivation of the linked user account; the request is notified to SYSADMIN. |
| Dependencies | FR-STF-005, FR-AUTH-004 |

| FR-STF-004 | Link staff to user account |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system shall link a staff record to at most one user account. |
| Priority | Must |
| Actor | SYSADMIN |
| Preconditions | Staff and user exist. |
| Expected Result | User’s self scope and teacher scope resolved through the staff record. |
| Acceptance Criteria | (1) A user account can be linked to only one staff record and vice versa. |
| Dependencies | FR-AUTH-004 |

| FR-STF-005 | Teacher assignments |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system shall assign teachers to class subjects for an academic year and optionally a term, with role (main teacher, assistant) and effective dates. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Class subject exists; teacher is active and teaching-eligible. |
| Expected Result | Assignment created; teacher gains ASSIGNED_CLASSES scope for that class subject. |
| Acceptance Criteria | (1) A class subject has at most one main teacher at a time (BR-ACA-005). (2) Ending an assignment removes scope from the end date while preserving historical authorship. (3) Assignments are audited. |
| Dependencies | FR-ACA-006, FR-AUTH-006 |

| FR-STF-006 | Homeroom (class teacher) assignment |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system shall assign one homeroom teacher per class per academic year, granting scope over the whole class for daily attendance and class-level information. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Class exists. |
| Expected Result | Homeroom teacher recorded. |
| Acceptance Criteria | (1) Homeroom teacher can record daily attendance for the class (FR-ATT-002). |
| Dependencies | FR-ACA-004 |

| FR-STF-007 | Assignment history |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system should display a staff member’s current and past teaching assignments across academic years. |
| Priority | Should |
| Actor | ACADADMIN; HR |
| Preconditions | Staff record exists. |
| Expected Result | Assignment history listed. |
| Acceptance Criteria | (1) History includes closed years and ended assignments. |
| Dependencies | FR-STF-005 |

| FR-STF-008 | Staff documents |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system should store staff documents (contracts, certificates) with restricted access. |
| Priority | Should |
| Actor | HR |
| Preconditions | File limits configured. |
| Expected Result | Documents stored and accessible only to HR and DIRECTOR by default. |
| Acceptance Criteria | (1) Access to staff documents requires staff.documents.view. |
| Dependencies | NFR-SEC-012 |

| FR-STF-009 | Leave requests (optional) |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system could allow staff to submit leave requests with dates and type, and HR/Director to approve or reject them. |
| Priority | Could |
| Actor | Staff; HR; DIRECTOR |
| Preconditions | Optional leave module enabled. |
| Expected Result | Leave request recorded with status. |
| Acceptance Criteria | (1) Approved leave appears on the staff calendar and flags affected timetable slots. |
| Dependencies | FR-TTB-006 |

| FR-STF-010 | Staff attendance (optional) |
| --- | --- |
| Module | Teacher and Staff Management |
| Description | The system could record daily staff attendance through manual entry. |
| Priority | Could |
| Actor | HR |
| Preconditions | Optional module enabled. |
| Expected Result | Staff attendance recorded. |
| Acceptance Criteria | (1) Staff attendance is separate from student attendance data. |
| Dependencies | — |

## 6.5 Timetable Management

Timetables define recurring weekly lessons. A timetable entry links a class subject, teacher, classroom, day of week and time slot for an effective date range. Automated timetable generation (solving) is not in scope; the system supports manual creation with conflict detection.

Requirements summary — Timetable Management

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-TTB-001 | Time slot definitions | Should | ACADADMIN |
| FR-TTB-002 | Classrooms | Should | ACADADMIN |
| FR-TTB-003 | Create timetable entries | Should | ACADADMIN |
| FR-TTB-004 | Conflict detection | Should | System |
| FR-TTB-005 | Timetable versions and publication | Should | ACADADMIN |
| FR-TTB-006 | Timetable updates | Should | ACADADMIN |
| FR-TTB-007 | Student and teacher timetable views | Should | All staff; STUDENT; GUARDIAN |
| FR-TTB-008 | Generate attendance sessions | Should | System |
| FR-TTB-009 | Timetable export | Could | ACADADMIN; TEACHER |

| FR-TTB-001 | Time slot definitions |
| --- | --- |
| Module | Timetable Management |
| Description | The system should define periods (time slots) per academic year with day pattern, start time, end time and type (lesson, break). |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Academic year exists. |
| Expected Result | Time slots available for timetable entries. |
| Acceptance Criteria | (1) Time slots on the same day do not overlap. |
| Dependencies | FR-ACA-001 |

| FR-TTB-002 | Classrooms |
| --- | --- |
| Module | Timetable Management |
| Description | The system should maintain classrooms and other rooms with code, name, capacity and type. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | None. |
| Expected Result | Rooms available for timetable entries. |
| Acceptance Criteria | (1) Room codes are unique; rooms in use are deactivated, not deleted. |
| Dependencies | — |

| FR-TTB-003 | Create timetable entries |
| --- | --- |
| Module | Timetable Management |
| Description | The system should allow timetable entries to be created for a class by selecting class subject, day, time slot, teacher (defaulting to the assigned teacher) and room. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Class subjects, teacher assignments, rooms and time slots exist. |
| Expected Result | Entry saved in a draft timetable version. |
| Acceptance Criteria | (1) The teacher must be assigned to the class subject (warning if not, overridable by timetable.override). (2) Weekly periods are compared with the class subject’s planned periods and differences are displayed. |
| Dependencies | FR-STF-005, FR-TTB-004 |

| FR-TTB-004 | Conflict detection |
| --- | --- |
| Module | Timetable Management |
| Description | The system should prevent saving entries that create a conflict: the same teacher, room or class in two entries overlapping in day, time and effective dates. |
| Priority | Should |
| Actor | System |
| Preconditions | None. |
| Expected Result | Conflicts are blocked with a message identifying the conflicting entry. |
| Acceptance Criteria | (1) Teacher, room and class double-bookings are each detected (TST-030). (2) Conflict checks are enforced by the backend, and a database exclusion constraint protects against concurrent conflicting inserts. |
| Dependencies | BR-TTB-001 |

| FR-TTB-005 | Timetable versions and publication |
| --- | --- |
| Module | Timetable Management |
| Description | The system should manage timetable versions with effective-from dates; a version is Draft until published, after which it is visible to teachers, students and guardians. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Draft version exists and contains no conflicts. |
| Expected Result | Version published; previous version end-dated. |
| Acceptance Criteria | (1) Only published versions are visible in portals. (2) Historical versions remain available for reference. |
| Dependencies | FR-PRT-004 |

| FR-TTB-006 | Timetable updates |
| --- | --- |
| Module | Timetable Management |
| Description | The system should allow changes to a published timetable by creating a new version or a dated change (for example, a substitute teacher for a date), and notify affected users. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Published timetable exists. |
| Expected Result | Change effective from the specified date; notifications sent. |
| Acceptance Criteria | (1) Affected teachers and classes receive in-app notifications (FR-NOT-004). |
| Dependencies | FR-NOT-004 |

| FR-TTB-007 | Student and teacher timetable views |
| --- | --- |
| Module | Timetable Management |
| Description | The system should display weekly timetables per class, teacher and room, and the personal timetable for teachers, students and linked children. |
| Priority | Should |
| Actor | All staff; STUDENT; GUARDIAN |
| Preconditions | Published timetable exists. |
| Expected Result | Timetable displayed in a weekly grid and list view on mobile. |
| Acceptance Criteria | (1) Views respect record scope. |
| Dependencies | FR-AUTH-006 |

| FR-TTB-008 | Generate attendance sessions |
| --- | --- |
| Module | Timetable Management |
| Description | Where session attendance is enabled, the system should create expected attendance sessions from the published timetable and academic calendar. |
| Priority | Should |
| Actor | System |
| Preconditions | Attendance mode SESSION or BOTH (FR-ATT-001). |
| Expected Result | Attendance sessions available to teachers for each lesson. |
| Acceptance Criteria | (1) No sessions are created on non-school days (FR-ACA-007). |
| Dependencies | FR-ATT-003, FR-ACA-007 |

| FR-TTB-009 | Timetable export |
| --- | --- |
| Module | Timetable Management |
| Description | The system could export timetables to PDF and Excel. |
| Priority | Could |
| Actor | ACADADMIN; TEACHER |
| Preconditions | Published timetable exists. |
| Expected Result | File generated. |
| Acceptance Criteria | (1) Khmer text renders correctly in PDF output. |
| Dependencies | FR-RPT-003, FR-RPT-004 |

## 6.6 Attendance Management

Attendance mode is a configurable policy [Decision required OQ-06]. The system supports three modes per academic year:

| Mode | Description | Typical use |
| --- | --- | --- |
| DAILY | One attendance session per class per school day, usually recorded by the homeroom teacher | Primary schools |
| SESSION | One attendance session per timetabled lesson, recorded by the subject teacher | Secondary schools |
| BOTH | Daily attendance plus per-lesson attendance | Schools needing both views |

The default proposed for initial design is DAILY [Assumption A-06]. Attendance statuses are configurable; the defaults are Present (P), Absent (A), Late (L) and Excused (E). Each status is configured with two flags: counts as attended and counts as eligible (Section 14.3).

Requirements summary — Attendance Management

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-ATT-001 | Attendance policy configuration | Must | ACADADMIN |
| FR-ATT-002 | Daily attendance entry | Must | TEACHER (homeroom); ACADADMIN |
| FR-ATT-003 | Session (lesson) attendance entry | Must | TEACHER (subject) |
| FR-ATT-004 | Attendance statuses | Must | System |
| FR-ATT-005 | Quick entry | Should | TEACHER |
| FR-ATT-006 | Edit window and locking | Must | System |
| FR-ATT-007 | Attendance correction | Must | TEACHER (request); ACADADMIN (approve) |
| FR-ATT-008 | Attendance percentage | Must | System |
| FR-ATT-009 | Attendance history | Must | Staff with scope; STUDENT; GUARDIAN |
| FR-ATT-010 | Absence alerts | Should | System |
| FR-ATT-011 | Missing attendance monitoring | Should | ACADADMIN |
| FR-ATT-012 | Excuse documentation | Could | REGISTRAR; ACADADMIN |
| FR-ATT-013 | Attendance audit | Must | System |

| FR-ATT-001 | Attendance policy configuration |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall allow the attendance mode, statuses, status flags, edit window, late threshold and alert thresholds to be configured per academic year. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | User holds attendance.configure. |
| Expected Result | Policy stored and applied to attendance entry and calculations. |
| Acceptance Criteria | (1) Changing the policy mid-year applies from the effective date and does not recalculate locked historical sessions unless explicitly requested and audited. |
| Dependencies | FR-CFG-002, BR-ATT-001 |

| FR-ATT-002 | Daily attendance entry |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall present the active class list for a date and allow a status and optional remark to be recorded for each student. |
| Priority | Must |
| Actor | TEACHER (homeroom); ACADADMIN |
| Preconditions | Mode DAILY or BOTH; date is a school day; user has scope over the class. |
| Expected Result | Attendance session saved with one record per enrolled student. |
| Acceptance Criteria | (1) Only students actively enrolled on that date are listed. (2) The session cannot be submitted with students missing a status unless “unmarked” is permitted by configuration. (3) A second submission for the same class and date updates the existing session (no duplicate sessions, BR-ATT-002). |
| Dependencies | FR-STF-006, BR-ATT-002 |

| FR-ATT-003 | Session (lesson) attendance entry |
| --- | --- |
| Module | Attendance Management |
| Description | Where session mode is enabled, the system shall allow subject teachers to record attendance for each timetabled lesson of assigned class subjects. |
| Priority | Must |
| Actor | TEACHER (subject) |
| Preconditions | Mode SESSION or BOTH; teacher assigned to the class subject. |
| Expected Result | Session saved. |
| Acceptance Criteria | (1) Teachers cannot record sessions for unassigned class subjects. (2) Sessions may also be created manually for unscheduled lessons with a reason. |
| Dependencies | FR-TTB-008, FR-STF-005 |

| FR-ATT-004 | Attendance statuses |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall support configurable statuses with code, labels (English/Khmer), colour, counts-as-attended flag, counts-as-eligible flag and whether a reason is required. |
| Priority | Must |
| Actor | System |
| Preconditions | Attendance policy configured. |
| Expected Result | Statuses available for entry and calculation. |
| Acceptance Criteria | (1) Default statuses P, A, L, E exist on installation. (2) Statuses used by records cannot be deleted, only deactivated. |
| Dependencies | BR-ATT-003, RPT-04 |

| FR-ATT-005 | Quick entry |
| --- | --- |
| Module | Attendance Management |
| Description | The system should allow “mark all present” followed by individual exceptions to reduce entry time. |
| Priority | Should |
| Actor | TEACHER |
| Preconditions | Attendance entry screen open. |
| Expected Result | All students set to Present, exceptions edited. |
| Acceptance Criteria | (1) Marking all present does not save until the user submits. |
| Dependencies | FR-ATT-002 |

| FR-ATT-006 | Edit window and locking |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall allow the recording user to edit a session until the end of a configurable edit window (proposed default: end of the next school day), after which the session is locked. |
| Priority | Must |
| Actor | System |
| Preconditions | Session exists. |
| Expected Result | Locked sessions can only be changed through a correction (FR-ATT-007). |
| Acceptance Criteria | (1) Edits after the window are rejected with code ATTENDANCE_LOCKED. |
| Dependencies | BR-ATT-004 |

| FR-ATT-007 | Attendance correction |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall allow a correction request for a locked attendance record with new status and reason, and apply it only after approval by a user holding attendance.correct.approve. |
| Priority | Must |
| Actor | TEACHER (request); ACADADMIN (approve) |
| Preconditions | Session locked. |
| Expected Result | Record updated; original value retained in history. |
| Acceptance Criteria | (1) Correction requests show the original and proposed values. (2) Approval and rejection are audited. (3) Attendance rates are recalculated after approval. |
| Dependencies | FR-AUD-001, BR-ATT-004 |

| FR-ATT-008 | Attendance percentage |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall calculate attendance rate per student, class and period using the formula in Section 14.3. |
| Priority | Must |
| Actor | System |
| Preconditions | Attendance records exist. |
| Expected Result | Rates displayed in profiles, dashboards and reports. |
| Acceptance Criteria | (1) Calculated values match the worked example in Section 14.3 (TST-040). (2) Cancelled sessions and non-school days are excluded. |
| Dependencies | RPT-04, BR-ATT-003 |

| FR-ATT-009 | Attendance history |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall display a student’s attendance by date and session with status and remarks, filterable by period. |
| Priority | Must |
| Actor | Staff with scope; STUDENT; GUARDIAN |
| Preconditions | Student in scope. |
| Expected Result | History displayed. |
| Acceptance Criteria | (1) Portal users see only their own or linked students’ history. |
| Dependencies | FR-PRT-005, RPT-05 |

| FR-ATT-010 | Absence alerts |
| --- | --- |
| Module | Attendance Management |
| Description | The system should notify configured recipients (homeroom teacher, academic administrator, guardians) when a student is absent, or reaches a configurable threshold of consecutive absences or attendance-rate drop. |
| Priority | Should |
| Actor | System |
| Preconditions | Notification rules configured. |
| Expected Result | Notifications created (FR-NOT-004). |
| Acceptance Criteria | (1) Proposed default: notify guardian on each unexcused absence once the session is submitted (configurable, may be disabled). (2) Duplicate alerts for the same absence are not sent. |
| Dependencies | FR-NOT-004 |

| FR-ATT-011 | Missing attendance monitoring |
| --- | --- |
| Module | Attendance Management |
| Description | The system should list expected sessions not yet recorded by a configurable time and remind responsible teachers. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Expected sessions defined. |
| Expected Result | Outstanding sessions listed; reminders sent. |
| Acceptance Criteria | (1) Dashboard shows count of unrecorded sessions for the day. |
| Dependencies | FR-RPT-007 |

| FR-ATT-012 | Excuse documentation |
| --- | --- |
| Module | Attendance Management |
| Description | The system could allow a supporting document to be attached to an excused absence. |
| Priority | Could |
| Actor | REGISTRAR; ACADADMIN |
| Preconditions | Absence recorded. |
| Expected Result | Document linked to the attendance record. |
| Acceptance Criteria | (1) Attached documents are visible only to users with student.sensitive.view if marked sensitive. |
| Dependencies | FR-STU-006 |

| FR-ATT-013 | Attendance audit |
| --- | --- |
| Module | Attendance Management |
| Description | The system shall audit creation, edits within the window, and corrections of attendance records with before/after values. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Audit entries available. |
| Acceptance Criteria | (1) Each change creates an audit entry identifying user, time, record and values. |
| Dependencies | FR-AUD-001 |

## 6.7 Examination and Grade Management

Assessment policies differ between schools and grade levels [Decision required OQ-05]. The system therefore separates four configurable concepts:

- Assessment components — weighted parts of a subject’s term result (for example Coursework, Midterm, Final) defined per academic year, grade level and term (optionally overridden per subject). Weights must total 100 %.

- Assessments — individual evaluated activities (for example Quiz 1, Midterm Examination) belonging to a component, with a maximum mark.

- Grading scales — versioned mappings from a percentage to a grade label (for example A–F, or a 0–10 scale) with optional grade points and pass/fail flag.

- Calculation rules — how assessments within a component are combined (average of percentages or sum of marks), rounding method and precision, and treatment of absent/exempt.

Result workflow: Draft (teacher entering) → Submitted (teacher locks) → Reviewed (Academic Administrator) → Approved (Director, if configured) → Published (visible in portals) → Corrected (via correction workflow, new version).

Illustrative grade calculation. The figures below are an example only and are not a confirmed school policy.

| Component | Weight | Assessments (score / maximum) | Component percentage | Weighted contribution |
| --- | --- | --- | --- | --- |
| Coursework | 20 % | Quiz 1: 8/10; Quiz 2: 16/20 | Sum method: (8 + 16) / (10 + 20) = 80.00 % | 80.00 × 0.20 = 16.00 |
| Midterm | 30 % | Midterm: 42/60 | 70.00 % | 70.00 × 0.30 = 21.00 |
| Final | 50 % | Final: 75/100 | 75.00 % | 75.00 × 0.50 = 37.50 |
| Subject term result | 100 % |  |  | 74.50 % |

Using an illustrative scale (A: 85–100, B: 70–84.99, C: 55–69.99, D: 40–54.99, F: below 40, pass mark 40), the result 74.50 % maps to B (Pass). If the rule “round half up to the nearest whole number before grading” were configured, the displayed result would be 75 %, still grade B. Boundaries are inclusive at the lower bound.

Illustrative absence handling. If the student was absent without excuse from Quiz 2, the score is treated as 0 (configurable). If exempt, Quiz 2 is excluded and Coursework = 8/10 = 80.00 %. If an entire component is exempt, the remaining weights are re-scaled proportionally (configurable; alternatively the result is marked Incomplete).

Requirements summary — Examination and Grade Management

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-EXM-001 | Grading scale configuration | Must | ACADADMIN |
| FR-EXM-002 | Assessment components and weights | Must | ACADADMIN |
| FR-EXM-003 | Create examinations and assessments | Must | ACADADMIN; TEACHER (if permitted) |
| FR-EXM-004 | Weighting validation | Must | System |
| FR-EXM-005 | Score entry | Must | TEACHER |
| FR-EXM-006 | Score validation | Must | System |
| FR-EXM-007 | Result calculation | Must | System |
| FR-EXM-008 | Rounding rules | Must | ACADADMIN |
| FR-EXM-009 | Overall averages and ranking | Should | System |
| FR-EXM-010 | Score submission and locking | Must | TEACHER |
| FR-EXM-011 | Results review and approval | Must | ACADADMIN; DIRECTOR |
| FR-EXM-012 | Results publication | Must | ACADADMIN |
| FR-EXM-013 | Report cards | Must | ACADADMIN; REGISTRAR |
| FR-EXM-014 | Transcripts | Should | REGISTRAR |
| FR-EXM-015 | Historical results | Must | System |
| FR-EXM-016 | Grade correction | Must | TEACHER / ACADADMIN (request); DIRECTOR (approve) |
| FR-EXM-017 | Year-end result and promotion support | Could | ACADADMIN |
| FR-EXM-018 | Score import | Should | TEACHER |

| FR-EXM-001 | Grading scale configuration |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall manage versioned grading scales with ordered boundaries (minimum percentage, maximum percentage, grade label in English/Khmer, optional grade point, pass flag), assignable per academic year and grade level. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | User holds grading.configure. |
| Expected Result | Scale available for result calculation. |
| Acceptance Criteria | (1) Boundaries cover 0–100 % without gaps or overlaps (BR-GRD-003). (2) A scale used by published results cannot be edited; changes create a new version. |
| Dependencies | BR-GRD-003 |

| FR-EXM-002 | Assessment components and weights |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall define assessment components with name, weight and calculation method per academic year, term and grade level, with optional override for a specific subject. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Academic year and term exist. |
| Expected Result | Component structure available for assessments. |
| Acceptance Criteria | (1) Weights for a subject and term total exactly 100 % before scores can be submitted (FR-EXM-004). (2) Components cannot be changed after scores are submitted, except by a user holding grading.configure with reason (audited). |
| Dependencies | FR-EXM-004, BR-GRD-001 |

| FR-EXM-003 | Create examinations and assessments |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall create assessments for class subjects (single or bulk for a grade level) with name, component, date, maximum mark and description. |
| Priority | Must |
| Actor | ACADADMIN; TEACHER (if permitted) |
| Preconditions | Class subject and components exist. |
| Expected Result | Assessment available for score entry. |
| Acceptance Criteria | (1) Maximum mark is a positive number with up to two decimals. (2) Teachers can create assessments only for assigned class subjects if assessment.create.own is granted. |
| Dependencies | FR-EXM-002, FR-ACA-006 |

| FR-EXM-004 | Weighting validation |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall validate that component weights total 100 % and that every component with a non-zero weight has at least one assessment before results are calculated. |
| Priority | Must |
| Actor | System |
| Preconditions | Components defined. |
| Expected Result | Invalid structures are reported and block submission. |
| Acceptance Criteria | (1) Submission is blocked with a list of structural errors. |
| Dependencies | FR-EXM-002 |

| FR-EXM-005 | Score entry |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall provide a grid for entering scores for all students enrolled in the class subject for an assessment, with autosave of drafts. |
| Priority | Must |
| Actor | TEACHER |
| Preconditions | Assessment exists; teacher assigned; result status Draft. |
| Expected Result | Scores saved as Draft. |
| Acceptance Criteria | (1) Students enrolled after the assessment date are flagged. (2) Drafts are visible only to the teacher, Academic Administrator and Director. |
| Dependencies | FR-STF-005, FR-EXM-006 |

| FR-EXM-006 | Score validation |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall reject scores below 0 or above the assessment maximum and accept special codes: ABS (absent), EXC (exempt), INC (incomplete), with configured treatment. |
| Priority | Must |
| Actor | System |
| Preconditions | Score entry in progress. |
| Expected Result | Only valid scores are stored. |
| Acceptance Criteria | (1) A score of 101 on a 100-mark assessment is rejected with a field-level error (TST-050). (2) Decimal precision follows configuration (proposed two decimals). |
| Dependencies | BR-GRD-002 |

| FR-EXM-007 | Result calculation |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall calculate component percentages, subject term results, grade labels and pass status according to the configured components, calculation method, grading scale and special-code treatment. |
| Priority | Must |
| Actor | System |
| Preconditions | Scores entered; structure valid. |
| Expected Result | Calculated results stored with the rule versions used. |
| Acceptance Criteria | (1) The illustrative example in Section 6.7 produces 74.50 % and grade B (TST-051). (2) Calculations use exact decimal arithmetic (no binary floating point). (3) Results record the grading scale version and component structure used. |
| Dependencies | FR-EXM-001, FR-EXM-002, FR-EXM-008, BR-GRD-004 |

| FR-EXM-008 | Rounding rules |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall apply configurable rounding (method: half-up, half-even, truncate; precision: 0–2 decimals; stage: component, subject result, or both). |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Grading rules configured. |
| Expected Result | Rounding applied consistently in screens and documents. |
| Acceptance Criteria | (1) The same input always produces the same displayed result across screen, PDF and Excel outputs. |
| Dependencies | BR-GRD-004 |

| FR-EXM-009 | Overall averages and ranking |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system should calculate a student’s overall term average across subjects marked as counting toward the average (simple or weighted by subject coefficients) and optionally a class rank. Ranking is disabled by default [Decision required OQ-05]. |
| Priority | Should |
| Actor | System |
| Preconditions | Subject results calculated. |
| Expected Result | Averages (and ranks if enabled) available for report cards. |
| Acceptance Criteria | (1) Subjects not counting toward the average are excluded. (2) Ties share the same rank when ranking is enabled. |
| Dependencies | FR-EXM-007 |

| FR-EXM-010 | Score submission and locking |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall allow a teacher to submit all scores for a class subject and term, after which the teacher can no longer edit them. |
| Priority | Must |
| Actor | TEACHER |
| Preconditions | All required scores entered or coded. |
| Expected Result | Status Submitted; scores locked for the teacher. |
| Acceptance Criteria | (1) Submission is blocked while any student has no score or code for a required assessment. (2) Academic Administrator can return a submission to Draft with reason (audited). |
| Dependencies | FR-EXM-011 |

| FR-EXM-011 | Results review and approval |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall support review of submitted results by the Academic Administrator and, if configured, approval by the Director, at class or grade level. |
| Priority | Must |
| Actor | ACADADMIN; DIRECTOR |
| Preconditions | Results Submitted. |
| Expected Result | Status Reviewed or Approved. |
| Acceptance Criteria | (1) Approval is blocked until all class subjects for the class and term are submitted, unless partial approval is permitted by configuration. (2) The approver cannot be the same user who entered the scores (BR-GRD-006). |
| Dependencies | FR-EXM-012, BR-GRD-006 |

| FR-EXM-012 | Results publication |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall publish approved results for a class and term, making them visible in student and guardian portals and enabling report cards. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Results Approved. |
| Expected Result | Status Published; snapshot of results stored; notifications sent. |
| Acceptance Criteria | (1) Unpublished results are never returned by portal endpoints (TST-053). (2) Publication creates an immutable result snapshot (FR-EXM-015). (3) Guardians and students are notified (FR-NOT-004). |
| Dependencies | FR-EXM-015, FR-PRT-006, FR-NOT-004 |

| FR-EXM-013 | Report cards |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall generate report cards for a student or class in PDF using a configurable template, including subject results, grades, averages, attendance summary, teacher remarks and signatures. |
| Priority | Must |
| Actor | ACADADMIN; REGISTRAR |
| Preconditions | Results Published (or Approved for preview watermark). |
| Expected Result | PDF generated. |
| Acceptance Criteria | (1) Previews of unpublished results carry a “DRAFT – NOT FOR DISTRIBUTION” watermark. (2) Khmer text renders correctly (NFR-CMP-005). (3) Bulk generation for a class produces one file per student or a combined file. |
| Dependencies | FR-DOC-002, RPT-08 |

| FR-EXM-014 | Transcripts |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system should generate an academic transcript showing published results for all academic years of a student. |
| Priority | Should |
| Actor | REGISTRAR |
| Preconditions | Student has published results. |
| Expected Result | Transcript PDF issued and registered (FR-DOC-006). |
| Acceptance Criteria | (1) Transcript uses historical snapshot values, not recalculated values. |
| Dependencies | FR-DOC-004, FR-EXM-015 |

| FR-EXM-015 | Historical results |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall store a versioned snapshot of each published result (scores, calculated values, grade labels and rule versions) that is not altered by later configuration changes. |
| Priority | Must |
| Actor | System |
| Preconditions | Results Published. |
| Expected Result | Snapshot retained for the retention period. |
| Acceptance Criteria | (1) Changing a grading scale after publication does not change published results (TST-054). |
| Dependencies | BR-GRD-005, BR-DAT-002 |

| FR-EXM-016 | Grade correction |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system shall allow correction of a submitted or published score through a request stating the new value and reason, requiring approval; on approval, results are recalculated and a new published version is created with the previous version retained. |
| Priority | Must |
| Actor | TEACHER / ACADADMIN (request); DIRECTOR (approve) |
| Preconditions | Results Submitted or Published. |
| Expected Result | Corrected result version published; affected users notified. |
| Acceptance Criteria | (1) The original value remains visible in the result history. (2) Previously issued report cards are flagged as superseded in the document register. (3) Requests and decisions are audited (TST-055). |
| Dependencies | FR-AUD-001, FR-DOC-006, BR-GRD-005 |

| FR-EXM-017 | Year-end result and promotion support |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system could calculate an annual result from term results using configured term weights and propose a promotion decision based on configurable criteria for review. |
| Priority | Could |
| Actor | ACADADMIN |
| Preconditions | All terms published. |
| Expected Result | Proposed decisions available for confirmation (FR-STU-016). |
| Acceptance Criteria | (1) Decisions are proposals only and require confirmation by an authorised user. |
| Dependencies | FR-STU-016 |

| FR-EXM-018 | Score import |
| --- | --- |
| Module | Examination and Grade Management |
| Description | The system should allow scores to be imported from a generated Excel template for an assessment, applying the same validation as manual entry. |
| Priority | Should |
| Actor | TEACHER |
| Preconditions | Assessment in Draft. |
| Expected Result | Valid scores imported; errors reported. |
| Acceptance Criteria | (1) The template includes student IDs and rejects rows for students not enrolled in the class subject. |
| Dependencies | FR-EXM-005, FR-EXM-006 |

## 6.8 Fee and Payment Management

This module manages student fees and receivables. It is not a general accounting system: it does not maintain a general ledger, supplier payables, payroll or tax records (Section 4.4). Financial data can be exported for use in the school’s accounting system.

Relationship between invoices, payments and balances

- An invoice belongs to one student (billed to a financially responsible guardian) and contains invoice items derived from fee items or student-specific charges. Invoice total = Σ item amounts − Σ item-level concessions.

- A payment records money received. A payment is applied to invoices through payment allocations; one payment may settle several invoices and one invoice may be settled by several payments. Unallocated payment amounts form a student credit.

- Financial adjustments (credit notes or debit notes) change the amount due on an invoice after issue, with approval.

- A refund returns money to the payer from a student credit (or from a reversed allocation) and is recorded as a separate transaction.

- A reversal cancels a payment recorded in error. It creates a linked reversing entry; the original payment is never edited or deleted.

Balance formulas (all amounts in the invoice currency):

- Invoice amount due = Invoice total + Σ approved debit adjustments − Σ approved credit adjustments

- Invoice amount paid = Σ active allocations to the invoice

- Invoice outstanding = Invoice amount due − Invoice amount paid

- Student credit = Σ posted payments − Σ reversed payments − Σ active allocations − Σ completed refunds

- Student outstanding = Σ invoice outstanding (issued, non-void invoices) − Student credit (presented separately as “credit available” if the school prefers not to net them)

Invoice statuses: Draft → Issued → Partially Paid → Paid; Issued/Partially Paid → Overdue (derived when outstanding > 0 and due date passed); Draft/Issued (no allocations) → Void.

Payment statuses: Posted → Reversed (via approved reversal). Reversal and refund requests: Requested → Approved / Rejected → Completed.

Requirements summary — Fee and Payment Management

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-FIN-001 | Fee categories | Must | ACCOUNTANT |
| FR-FIN-002 | Fee structures | Must | ACCOUNTANT; DIRECTOR (approve if configured) |
| FR-FIN-003 | Student-specific charges | Must | ACCOUNTANT |
| FR-FIN-004 | Concession definitions | Must | ACCOUNTANT; DIRECTOR |
| FR-FIN-005 | Assign concessions to students | Must | ACCOUNTANT (request); DIRECTOR (approve) |
| FR-FIN-006 | Invoice generation | Must | ACCOUNTANT |
| FR-FIN-007 | Invoice lifecycle | Must | ACCOUNTANT |
| FR-FIN-008 | Invoice numbering | Must | System |
| FR-FIN-009 | Payment recording | Must | ACCOUNTANT |
| FR-FIN-010 | Payment allocation | Must | ACCOUNTANT; System |
| FR-FIN-011 | Partial payments and credit | Must | ACCOUNTANT |
| FR-FIN-012 | Duplicate payment prevention | Must | System |
| FR-FIN-013 | Receipts | Must | ACCOUNTANT |
| FR-FIN-014 | Payment reversal | Must | ACCOUNTANT (request); DIRECTOR (approve) |
| FR-FIN-015 | Refunds | Must | ACCOUNTANT (request); DIRECTOR (approve) |
| FR-FIN-016 | Financial adjustments | Must | ACCOUNTANT (request); DIRECTOR (approve above limit) |
| FR-FIN-017 | Void invoice | Must | ACCOUNTANT |
| FR-FIN-018 | Outstanding balances and statements | Must | ACCOUNTANT; GUARDIAN |
| FR-FIN-019 | Overdue tracking and reminders | Should | System; ACCOUNTANT |
| FR-FIN-020 | Daily collection summary | Should | ACCOUNTANT |
| FR-FIN-021 | Export to accounting | Should | ACCOUNTANT |
| FR-FIN-022 | Currency handling | Must | System |

| FR-FIN-001 | Fee categories |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall maintain fee categories (for example tuition, registration, books, uniform, transport) with code, names and active flag. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | User holds fee.configure. |
| Expected Result | Categories available for fee items. |
| Acceptance Criteria | (1) Category codes are unique; used categories can be deactivated, not deleted. |
| Dependencies | — |

| FR-FIN-002 | Fee structures |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall define fee structures per academic year and grade level (optionally per class or programme) containing fee items with category, amount, currency, billing frequency (one-off, per term, monthly, annual) and due-date rules, including instalment schedules. |
| Priority | Must |
| Actor | ACCOUNTANT; DIRECTOR (approve if configured) |
| Preconditions | Academic year and grade levels exist. |
| Expected Result | Fee structure Active after approval (if configured). |
| Acceptance Criteria | (1) An active fee structure used by issued invoices cannot be edited; changes require a new version. (2) Amounts are non-negative decimals with currency-specific precision (BR-FIN-012). |
| Dependencies | FR-FIN-001, BR-FIN-001 |

| FR-FIN-003 | Student-specific charges |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall allow one-off charges to be added to an individual student (for example, a replacement ID card) with category, amount, description and due date. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | Student exists. |
| Expected Result | Charge available for invoicing. |
| Acceptance Criteria | (1) Charges are audited and require a description. |
| Dependencies | FR-FIN-006 |

| FR-FIN-004 | Concession definitions |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall define concessions — discounts, scholarships and waivers — as percentage or fixed amount, applicable to specified fee categories, with eligibility notes and validity period. |
| Priority | Must |
| Actor | ACCOUNTANT; DIRECTOR |
| Preconditions | User holds concession.configure. |
| Expected Result | Concession types available. |
| Acceptance Criteria | (1) A percentage concession is between 0 and 100 %. (2) Stacking rules (whether multiple concessions combine, and in what order) are configurable (BR-FIN-005). |
| Dependencies | BR-FIN-005 |

| FR-FIN-005 | Assign concessions to students |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall assign concessions to students for an academic year or term, requiring approval above configurable limits. |
| Priority | Must |
| Actor | ACCOUNTANT (request); DIRECTOR (approve) |
| Preconditions | Concession type exists. |
| Expected Result | Approved concession applied to subsequently generated invoices. |
| Acceptance Criteria | (1) Concessions on already issued invoices are applied only through a credit adjustment (FR-FIN-016). (2) Requests and approvals are audited. |
| Dependencies | FR-FIN-016, BR-FIN-009 |

| FR-FIN-006 | Invoice generation |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall generate invoices individually or in bulk (per academic year, term, grade level or class) from the applicable fee structure, student-specific charges and approved concessions. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | Active fee structure; students actively enrolled. |
| Expected Result | Draft invoices created with items; bulk run summary displayed. |
| Acceptance Criteria | (1) A bulk run does not create a second invoice for the same student, fee item and billing period (BR-FIN-002). (2) A preview shows the number of invoices and total amount before confirmation. (3) Bulk generation is processed as a background job with progress and is atomic per invoice. |
| Dependencies | FR-FIN-002, FR-FIN-005, BR-FIN-002 |

| FR-FIN-007 | Invoice lifecycle |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall manage invoice statuses as defined in Section 6.8. Draft invoices may be edited; issuing an invoice assigns its number, fixes its content and makes it visible in the guardian portal. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | Invoice exists. |
| Expected Result | Status updated according to rules. |
| Acceptance Criteria | (1) Issued invoices cannot be edited; changes are made by adjustments. (2) Overdue status is derived daily from due date and outstanding amount. |
| Dependencies | FR-FIN-008, FR-FIN-016 |

| FR-FIN-008 | Invoice numbering |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall assign sequential, gap-controlled invoice numbers on issue according to a configurable pattern (for example INV-{YYYY}-{SEQ:6}). |
| Priority | Must |
| Actor | System |
| Preconditions | Numbering configured. |
| Expected Result | Unique number assigned. |
| Acceptance Criteria | (1) Numbers are unique and never reused, including for voided invoices. |
| Dependencies | FR-CFG-006 |

| FR-FIN-009 | Payment recording |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall record payments with student, payer, amount, currency, payment date, method (cash, bank transfer, cheque, card, mobile payment — configurable list), external reference and notes. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | Student exists; user holds payment.record. |
| Expected Result | Payment Posted; allocation performed (FR-FIN-010); receipt issued (FR-FIN-013). |
| Acceptance Criteria | (1) Amount must be greater than zero. (2) Payment date cannot be in the future. (3) The request requires an idempotency key (FR-FIN-012). (4) Recording a payment, its allocations and the receipt number is a single database transaction. |
| Dependencies | FR-FIN-010, FR-FIN-012, FR-FIN-013 |

| FR-FIN-010 | Payment allocation |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall allocate payments to the student’s outstanding invoices automatically (oldest due date first, configurable) or manually as selected by the user. |
| Priority | Must |
| Actor | ACCOUNTANT; System |
| Preconditions | Payment being recorded. |
| Expected Result | Allocations recorded; invoice statuses updated. |
| Acceptance Criteria | (1) The sum of allocations never exceeds the payment amount. (2) The allocation to an invoice never exceeds its outstanding amount (BR-FIN-004). (3) Any remainder becomes student credit. |
| Dependencies | BR-FIN-004 |

| FR-FIN-011 | Partial payments and credit |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall accept partial payments and maintain student credit from overpayments, which can be allocated to later invoices or refunded. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | Payment recorded. |
| Expected Result | Invoice Partially Paid or credit available. |
| Acceptance Criteria | (1) Credit is shown on the student statement. (2) Allocating credit to an invoice creates an allocation record referencing the source payment. |
| Dependencies | FR-FIN-010, FR-FIN-015 |

| FR-FIN-012 | Duplicate payment prevention |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall prevent duplicate processing of the same payment request using idempotency keys, and warn when a payment with the same student, amount, method and external reference already exists. |
| Priority | Must |
| Actor | System |
| Preconditions | Payment request submitted. |
| Expected Result | Duplicate submissions return the original result; suspected duplicates require explicit confirmation. |
| Acceptance Criteria | (1) Submitting the same request twice with the same idempotency key creates one payment (TST-062). (2) A matching external reference for the same method displays a warning that must be confirmed with a reason (audited). |
| Dependencies | BR-FIN-007, NFR-AVL-004 |

| FR-FIN-013 | Receipts |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall issue a receipt for each posted payment with a unique receipt number, payment details, allocations and remaining balance, printable as PDF and visible in the guardian portal. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | Payment Posted. |
| Expected Result | Receipt available; reprints marked “COPY”. |
| Acceptance Criteria | (1) Receipt numbers are unique and sequential. (2) A reversed payment’s receipt is marked “CANCELLED” on reprint. (3) Receipts render Khmer text correctly. |
| Dependencies | RPT-12, FR-FIN-014 |

| FR-FIN-014 | Payment reversal |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall reverse an erroneous payment through a request with reason; on approval, the payment status becomes Reversed, its allocations are cancelled, a reversing entry is recorded and invoice balances are restored. |
| Priority | Must |
| Actor | ACCOUNTANT (request); DIRECTOR (approve) |
| Preconditions | Payment Posted. |
| Expected Result | Payment Reversed; balances restored; audit entries created. |
| Acceptance Criteria | (1) The original payment remains stored and visible (BR-FIN-006). (2) The requester cannot approve their own request (BR-FIN-009). (3) Reversal is a single transaction (TST-064). |
| Dependencies | BR-FIN-006, BR-FIN-009, FR-AUD-001 |

| FR-FIN-015 | Refunds |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall record refunds of student credit with amount, method, reference and reason, after approval. |
| Priority | Must |
| Actor | ACCOUNTANT (request); DIRECTOR (approve) |
| Preconditions | Student credit ≥ refund amount. |
| Expected Result | Refund Completed; student credit reduced. |
| Acceptance Criteria | (1) Refund amount cannot exceed available credit (BR-FIN-008). (2) Refunds appear in financial reports separately from payments. |
| Dependencies | BR-FIN-008, RPT-10 |

| FR-FIN-016 | Financial adjustments |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall record credit and debit adjustments to issued invoices (for example, late concession, correction of an incorrect charge, late fee) with reason and approval. |
| Priority | Must |
| Actor | ACCOUNTANT (request); DIRECTOR (approve above limit) |
| Preconditions | Invoice Issued, Partially Paid, Paid or Overdue. |
| Expected Result | Invoice amount due updated after approval. |
| Acceptance Criteria | (1) A credit adjustment cannot reduce amount due below the amount already paid unless the excess is converted to student credit. (2) Adjustments below a configurable limit may be auto-approved if the policy allows; all are audited. |
| Dependencies | BR-FIN-010 |

| FR-FIN-017 | Void invoice |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall void a Draft or Issued invoice that has no active allocations, with reason; voided invoices remain stored and numbered. |
| Priority | Must |
| Actor | ACCOUNTANT |
| Preconditions | No active allocations. |
| Expected Result | Invoice Void; excluded from balances. |
| Acceptance Criteria | (1) Invoices with allocations cannot be voided until the payments are reversed or reallocated. |
| Dependencies | BR-FIN-003 |

| FR-FIN-018 | Outstanding balances and statements |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall calculate outstanding balances per invoice and student using the formulas in Section 6.8 and produce a student account statement for a date range. |
| Priority | Must |
| Actor | ACCOUNTANT; GUARDIAN |
| Preconditions | Invoices exist. |
| Expected Result | Balances and statement displayed or exported. |
| Acceptance Criteria | (1) Balances are derived from transactions, not stored as editable values (BR-FIN-011). (2) Statement running balance reconciles to the current outstanding (TST-066). |
| Dependencies | RPT-11, BR-FIN-011 |

| FR-FIN-019 | Overdue tracking and reminders |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system should identify overdue invoices daily and optionally send reminders to financially responsible guardians according to a configurable schedule. |
| Priority | Should |
| Actor | System; ACCOUNTANT |
| Preconditions | Notification channel enabled. |
| Expected Result | Overdue list and reminders generated. |
| Acceptance Criteria | (1) Reminders are not sent for invoices fully paid or under dispute hold. |
| Dependencies | FR-NOT-004 |

| FR-FIN-020 | Daily collection summary |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system should produce a collection summary for a date and user, by payment method, to support cash reconciliation, and allow the day to be marked as reconciled. |
| Priority | Should |
| Actor | ACCOUNTANT |
| Preconditions | Payments recorded. |
| Expected Result | Summary produced; reconciliation recorded. |
| Acceptance Criteria | (1) Payments dated on a reconciled day can be reversed only through the approved reversal process. |
| Dependencies | RPT-09 |

| FR-FIN-021 | Export to accounting |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system should export invoices, payments, refunds and adjustments for a period to Excel/CSV in an agreed format for import into the accounting system. |
| Priority | Should |
| Actor | ACCOUNTANT |
| Preconditions | Format agreed [Decision required OQ-08]. |
| Expected Result | Export file generated. |
| Acceptance Criteria | (1) Export totals equal the financial summary for the same period. |
| Dependencies | FR-RPT-004 |

| FR-FIN-022 | Currency handling |
| --- | --- |
| Module | Fee and Payment Management |
| Description | The system shall store currency with each monetary amount and use exact decimal types. Mixed-currency operation (for example USD and KHR) and any exchange-rate rules are subject to decision [Decision required OQ-08]. |
| Priority | Must |
| Actor | System |
| Preconditions | Currencies configured. |
| Expected Result | Amounts displayed with correct currency and precision. |
| Acceptance Criteria | (1) Allocations are allowed only between payment and invoice of the same currency unless exchange-rate conversion is approved and configured. |
| Dependencies | BR-FIN-012 |

## 6.9 Parent and Student Portals

Portals are role-specific views of the same web application, available to GUARDIAN and STUDENT accounts. Portals are read-only for school records. Portal access requires an active account and an active, portal-enabled relationship (guardians) or active student status (students). Whether students may see fee information, and from what age students receive accounts, are policy decisions [Decision required OQ-14].

Requirements summary — Parent and Student Portals

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-PRT-001 | Portal account provisioning | Should | REGISTRAR; SYSADMIN |
| FR-PRT-002 | Guardian home and child switcher | Should | GUARDIAN |
| FR-PRT-003 | Profile view | Should | GUARDIAN; STUDENT |
| FR-PRT-004 | Timetable and calendar view | Should | GUARDIAN; STUDENT |
| FR-PRT-005 | Attendance view | Should | GUARDIAN; STUDENT |
| FR-PRT-006 | Published results and report cards | Should | GUARDIAN; STUDENT |
| FR-PRT-007 | Fee statements and payment status | Should | GUARDIAN; STUDENT (if enabled) |
| FR-PRT-008 | Announcements | Should | GUARDIAN; STUDENT |
| FR-PRT-009 | Notification preferences | Should | GUARDIAN; STUDENT |
| FR-PRT-010 | Access revocation | Must | System; REGISTRAR |

| FR-PRT-001 | Portal account provisioning |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should create portal accounts for guardians (with portal flag) and students, and send activation invitations. |
| Priority | Should |
| Actor | REGISTRAR; SYSADMIN |
| Preconditions | Guardian has email or phone; relationship portal flag set. |
| Expected Result | Account Pending until activated. |
| Acceptance Criteria | (1) One guardian account gives access to all linked children. |
| Dependencies | FR-AUTH-004, FR-STU-008 |

| FR-PRT-002 | Guardian home and child switcher |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should show a summary per linked child (attendance this term, latest published results, outstanding balance, recent announcements) with the ability to switch between children. |
| Priority | Should |
| Actor | GUARDIAN |
| Preconditions | Account active; at least one portal-enabled link. |
| Expected Result | Summary displayed. |
| Acceptance Criteria | (1) Unlinked students are never shown. |
| Dependencies | FR-AUTH-006 |

| FR-PRT-003 | Profile view |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should show a limited student profile (name, ID, class, homeroom teacher, photo). |
| Priority | Should |
| Actor | GUARDIAN; STUDENT |
| Preconditions | Student in scope. |
| Expected Result | Profile displayed. |
| Acceptance Criteria | (1) Sensitive fields are not displayed. |
| Dependencies | FR-STU-005 |

| FR-PRT-004 | Timetable and calendar view |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should display the published timetable and academic calendar. |
| Priority | Should |
| Actor | GUARDIAN; STUDENT |
| Preconditions | Published timetable exists. |
| Expected Result | Timetable displayed. |
| Acceptance Criteria | (1) Only published versions are shown. |
| Dependencies | FR-TTB-007, FR-ACA-007 |

| FR-PRT-005 | Attendance view |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should display attendance history and current attendance rate. |
| Priority | Should |
| Actor | GUARDIAN; STUDENT |
| Preconditions | Student in scope. |
| Expected Result | Attendance displayed. |
| Acceptance Criteria | (1) Values match the staff view for the same period. |
| Dependencies | FR-ATT-009 |

| FR-PRT-006 | Published results and report cards |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should display published results and allow download of published report cards. |
| Priority | Should |
| Actor | GUARDIAN; STUDENT |
| Preconditions | Results published. |
| Expected Result | Results displayed. |
| Acceptance Criteria | (1) Unpublished results and draft report cards are never accessible (TST-053). |
| Dependencies | FR-EXM-012, FR-EXM-013 |

| FR-PRT-007 | Fee statements and payment status |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should display issued invoices, payments, receipts and outstanding balance, with downloadable statements and receipts. |
| Priority | Should |
| Actor | GUARDIAN; STUDENT (if enabled) |
| Preconditions | Invoices issued. |
| Expected Result | Financial information displayed. |
| Acceptance Criteria | (1) Draft and void invoices are hidden; reversed payments are shown as reversed. |
| Dependencies | FR-FIN-018 |

| FR-PRT-008 | Announcements |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should display announcements targeted to the user’s audience (school-wide, grade, class). |
| Priority | Should |
| Actor | GUARDIAN; STUDENT |
| Preconditions | Announcements published. |
| Expected Result | Announcements listed. |
| Acceptance Criteria | (1) Expired announcements are hidden. |
| Dependencies | FR-NOT-001 |

| FR-PRT-009 | Notification preferences |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system should allow users to set preferred language and opt in or out of optional notification categories and channels permitted by policy. |
| Priority | Should |
| Actor | GUARDIAN; STUDENT |
| Preconditions | Account active. |
| Expected Result | Preferences saved. |
| Acceptance Criteria | (1) Mandatory notification categories (as configured) cannot be disabled. |
| Dependencies | FR-NOT-008 |

| FR-PRT-010 | Access revocation |
| --- | --- |
| Module | Parent and Student Portals |
| Description | The system shall remove portal access to a student immediately when the guardian relationship ends, the portal flag is cleared, or a custody restriction is recorded. |
| Priority | Must |
| Actor | System; REGISTRAR |
| Preconditions | Relationship change saved. |
| Expected Result | Subsequent requests for that student return 404. |
| Acceptance Criteria | (1) Revocation takes effect on the next request without requiring logout (TST-085). |
| Dependencies | FR-STU-008, FR-AUTH-006 |

## 6.10 Notifications and Announcements

In-application notifications are mandatory. Email and SMS-gateway channels are optional integrations whose providers are not selected [Decision required OQ-11]. Notification sending is asynchronous: business transactions commit first, then notifications are queued (transactional outbox pattern, Section 9.5), so a delivery failure never rolls back a business record.

Requirements summary — Notifications and Announcements

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-NOT-001 | Announcements | Must | DIRECTOR; ACADADMIN; REGISTRAR; TEACHER (class-level) |
| FR-NOT-002 | Scheduling and expiry | Should | Announcement authors |
| FR-NOT-003 | In-application notifications | Must | System |
| FR-NOT-004 | Event notifications | Should | System |
| FR-NOT-005 | Notification templates | Should | SYSADMIN |
| FR-NOT-006 | Email channel (optional) | Could | System |
| FR-NOT-007 | SMS gateway channel (optional) | Could | System |
| FR-NOT-008 | Notification preferences | Should | All users |
| FR-NOT-009 | Delivery status and retry | Should | System; SYSADMIN |
| FR-NOT-010 | Read tracking | Could | Announcement authors |

| FR-NOT-001 | Announcements |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system shall allow announcements with title, body (English and/or Khmer), attachments, audience (all, staff, guardians, students, grade level, class, role) and priority. |
| Priority | Must |
| Actor | DIRECTOR; ACADADMIN; REGISTRAR; TEACHER (class-level) |
| Preconditions | User holds announcement.create; teachers limited to assigned classes. |
| Expected Result | Announcement saved as Draft or Published. |
| Acceptance Criteria | (1) Publishing requires announcement.publish for school-wide audiences. (2) Audience resolution respects record scope. |
| Dependencies | FR-AUTH-006 |

| FR-NOT-002 | Scheduling and expiry |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system should allow announcements to be scheduled for future publication and to expire automatically. |
| Priority | Should |
| Actor | Announcement authors |
| Preconditions | Announcement Draft. |
| Expected Result | Published and expired at configured times. |
| Acceptance Criteria | (1) Expired announcements remain in the archive for staff. |
| Dependencies | FR-NOT-001 |

| FR-NOT-003 | In-application notifications |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system shall deliver in-app notifications with unread count, list, mark as read and link to the related record. |
| Priority | Must |
| Actor | System |
| Preconditions | Notification created. |
| Expected Result | Notification visible to the recipient. |
| Acceptance Criteria | (1) Notification links open only records the recipient can access. |
| Dependencies | FR-AUTH-006 |

| FR-NOT-004 | Event notifications |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system should generate notifications for configured events: absence recorded, attendance threshold reached, results published, grade correction approved, invoice issued, payment received, invoice overdue, timetable changed, approval request pending. |
| Priority | Should |
| Actor | System |
| Preconditions | Event rule enabled. |
| Expected Result | Notifications queued for recipients. |
| Acceptance Criteria | (1) Each event creates at most one notification per recipient per channel (de-duplication key). |
| Dependencies | FR-ATT-010, FR-EXM-012, FR-FIN-013, FR-FIN-019 |

| FR-NOT-005 | Notification templates |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system should maintain notification templates per event, channel and language with placeholders. |
| Priority | Should |
| Actor | SYSADMIN |
| Preconditions | None. |
| Expected Result | Templates used for rendering. |
| Acceptance Criteria | (1) Templates support Khmer and English; missing translation falls back to the default language. |
| Dependencies | FR-CFG-007 |

| FR-NOT-006 | Email channel (optional) |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system could send notifications by email through a configured SMTP server or email service. |
| Priority | Could |
| Actor | System |
| Preconditions | Email provider configured. |
| Expected Result | Emails sent with delivery status recorded. |
| Acceptance Criteria | (1) Credentials stored as secrets; failures retried (FR-NOT-009). |
| Dependencies | FR-NOT-009, NFR-SEC-010 |

| FR-NOT-007 | SMS gateway channel (optional) |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system could send short text notifications through a configured SMS gateway provider. |
| Priority | Could |
| Actor | System |
| Preconditions | Provider selected and configured. |
| Expected Result | Messages sent; delivery status recorded where the provider supports it. |
| Acceptance Criteria | (1) Message length and Khmer (Unicode) encoding constraints of the provider are respected. (2) Sending volume limits and costs are configurable. |
| Dependencies | FR-NOT-009 |

| FR-NOT-008 | Notification preferences |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system should store per-user language and channel preferences per notification category, respecting categories marked mandatory. |
| Priority | Should |
| Actor | All users |
| Preconditions | None. |
| Expected Result | Preferences applied when sending. |
| Acceptance Criteria | (1) Users without a verified email or phone receive in-app notifications only. |
| Dependencies | FR-PRT-009 |

| FR-NOT-009 | Delivery status and retry |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system should record delivery status (Queued, Sent, Delivered, Failed) per channel, retry transient failures with exponential back-off up to a configured limit, and list failures for administrators. |
| Priority | Should |
| Actor | System; SYSADMIN |
| Preconditions | External channel enabled. |
| Expected Result | Status visible; failures retried or reported. |
| Acceptance Criteria | (1) Permanent failures stop retrying and appear in the failure list. |
| Dependencies | NFR-AVL-002 |

| FR-NOT-010 | Read tracking |
| --- | --- |
| Module | Notifications and Announcements |
| Description | The system could show read counts for announcements. |
| Priority | Could |
| Actor | Announcement authors |
| Preconditions | Announcement published. |
| Expected Result | Read statistics displayed. |
| Acceptance Criteria | (1) Read tracking records only user ID and time. |
| Dependencies | — |

## 6.11 Reports and Dashboards

Detailed report specifications are in Section 14. Dashboard indicators are defined in Section 14.4. This module defines the common reporting behaviour.

Requirements summary — Reports and Dashboards

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-RPT-001 | Report catalogue | Must | All staff roles |
| FR-RPT-002 | Filters, sorting and pagination | Must | All report users |
| FR-RPT-003 | PDF export | Must | Report users with report.export |
| FR-RPT-004 | Excel export | Must | Report users with report.export |
| FR-RPT-005 | Background generation for large reports | Should | System |
| FR-RPT-006 | Director dashboard | Must | DIRECTOR |
| FR-RPT-007 | Academic dashboard | Should | ACADADMIN |
| FR-RPT-008 | Finance dashboard | Must | ACCOUNTANT; DIRECTOR |
| FR-RPT-009 | Teacher dashboard | Should | TEACHER |
| FR-RPT-010 | Report metadata | Must | System |
| FR-RPT-011 | Export auditing | Must | System |

| FR-RPT-001 | Report catalogue |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall provide a report catalogue listing only the reports the user is permitted to run (Section 14.1). |
| Priority | Must |
| Actor | All staff roles |
| Preconditions | User signed in. |
| Expected Result | Permitted reports listed. |
| Acceptance Criteria | (1) Each report has a required permission and applies record scope. |
| Dependencies | FR-AUTH-005, FR-AUTH-006 |

| FR-RPT-002 | Filters, sorting and pagination |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall support the report’s required and optional filters, column sorting and pagination for on-screen views. |
| Priority | Must |
| Actor | All report users |
| Preconditions | Report selected. |
| Expected Result | Results displayed. |
| Acceptance Criteria | (1) Required filters (for example academic year) must be set before running. |
| Dependencies | NFR-USA-004 |

| FR-RPT-003 | PDF export |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall export reports and documents to PDF using WeasyPrint templates with school header, page numbers and correct Khmer rendering. |
| Priority | Must |
| Actor | Report users with report.export |
| Preconditions | Report generated. |
| Expected Result | PDF downloaded. |
| Acceptance Criteria | (1) Khmer text in PDF matches the source text with correct glyph shaping (TST-091). |
| Dependencies | NFR-CMP-005 |

| FR-RPT-004 | Excel export |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall export tabular reports to Excel (.xlsx) using openpyxl with typed numeric and date cells. |
| Priority | Must |
| Actor | Report users with report.export |
| Preconditions | Report generated. |
| Expected Result | Workbook downloaded. |
| Acceptance Criteria | (1) Numeric columns are numbers, not text; totals match the on-screen report. |
| Dependencies | — |

| FR-RPT-005 | Background generation for large reports |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system should generate large exports (above a configurable row or page threshold) as background jobs and notify the user when ready. |
| Priority | Should |
| Actor | System |
| Preconditions | Report exceeds threshold. |
| Expected Result | File available for download for a limited period. |
| Acceptance Criteria | (1) The user can leave the page while the job runs; generated files expire after a configurable period (proposed 7 days). |
| Dependencies | NFR-PERF-005 |

| FR-RPT-006 | Director dashboard |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall provide a dashboard with enrolment, attendance, academic and finance indicators defined in Section 14.4. |
| Priority | Must |
| Actor | DIRECTOR |
| Preconditions | Data available. |
| Expected Result | Indicators displayed for the selected academic year and term. |
| Acceptance Criteria | (1) Each indicator shows its definition on hover/tap and the data timestamp. |
| Dependencies | Section 14.4 |

| FR-RPT-007 | Academic dashboard |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system should provide indicators on unrecorded attendance, results submission status, and classes with low attendance or pass rates. |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | Data available. |
| Expected Result | Dashboard displayed. |
| Acceptance Criteria | (1) Counts link to the underlying lists. |
| Dependencies | FR-ATT-011 |

| FR-RPT-008 | Finance dashboard |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall display invoiced, collected, refunded and outstanding amounts and overdue counts for the selected period. |
| Priority | Must |
| Actor | ACCOUNTANT; DIRECTOR |
| Preconditions | Financial data exists. |
| Expected Result | Dashboard displayed. |
| Acceptance Criteria | (1) Dashboard totals equal the fee collection summary for the same filters (TST-092). |
| Dependencies | RPT-09, RPT-10 |

| FR-RPT-009 | Teacher dashboard |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system should show the teacher’s timetable for today, attendance sessions to record, and score entry tasks. |
| Priority | Should |
| Actor | TEACHER |
| Preconditions | Teacher has assignments. |
| Expected Result | Dashboard displayed. |
| Acceptance Criteria | (1) Only assigned classes appear. |
| Dependencies | FR-STF-005 |

| FR-RPT-010 | Report metadata |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall include on every generated report the report name, filters used, generation date and time, generating user and page numbering. |
| Priority | Must |
| Actor | System |
| Preconditions | Report generated. |
| Expected Result | Metadata printed. |
| Acceptance Criteria | (1) Metadata appears on PDF and in a header block in Excel. |
| Dependencies | — |

| FR-RPT-011 | Export auditing |
| --- | --- |
| Module | Reports and Dashboards |
| Description | The system shall record an audit entry for each export of personal or financial data, with report name, filters and row count. |
| Priority | Must |
| Actor | System |
| Preconditions | Export performed. |
| Expected Result | Audit entry created. |
| Acceptance Criteria | (1) Exports appear in the user activity report. |
| Dependencies | FR-AUD-001 |

## 6.12 Document and Certificate Management

Uploaded files (photos, scanned documents) and generated documents (certificates, transcripts, report cards, receipts) are stored in file storage (local volume or object storage, Section 9.4) with metadata in the database.

Requirements summary — Document and Certificate Management

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-DOC-001 | Student document storage | Must | REGISTRAR |
| FR-DOC-002 | Template management | Should | REGISTRAR; SYSADMIN |
| FR-DOC-003 | Enrolment certificate | Should | REGISTRAR |
| FR-DOC-004 | Academic transcript | Should | REGISTRAR |
| FR-DOC-005 | Completion and leaving certificates | Should | REGISTRAR |
| FR-DOC-006 | Issued document register | Should | System |
| FR-DOC-007 | Document access permissions | Must | System |
| FR-DOC-008 | Uploaded document versioning | Could | REGISTRAR |
| FR-DOC-009 | Khmer document rendering | Must | System |

| FR-DOC-001 | Student document storage |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system shall store uploaded documents with document type, description, upload date, uploader, sensitivity flag and file metadata (name, size, content type, checksum). |
| Priority | Must |
| Actor | REGISTRAR |
| Preconditions | Student exists. |
| Expected Result | Document stored and listed in the profile. |
| Acceptance Criteria | (1) Downloads require authorisation and are audited for sensitive documents. |
| Dependencies | FR-STU-006, NFR-SEC-012 |

| FR-DOC-002 | Template management |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system should manage versioned HTML/CSS templates for certificates, transcripts, report cards, receipts and statements, with placeholders, school logo, signature images and language variant. |
| Priority | Should |
| Actor | REGISTRAR; SYSADMIN |
| Preconditions | User holds template.manage. |
| Expected Result | Template version active. |
| Acceptance Criteria | (1) Templates cannot execute scripts; placeholders are escaped. (2) A preview with sample data is available before activation. |
| Dependencies | FR-RPT-003 |

| FR-DOC-003 | Enrolment certificate |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system should generate an enrolment certificate for an actively enrolled student. |
| Priority | Should |
| Actor | REGISTRAR |
| Preconditions | Active enrolment. |
| Expected Result | Certificate PDF issued. |
| Acceptance Criteria | (1) Certificate is recorded in the issued document register (FR-DOC-006). |
| Dependencies | FR-DOC-006 |

| FR-DOC-004 | Academic transcript |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system should generate transcripts from published result snapshots (FR-EXM-014). |
| Priority | Should |
| Actor | REGISTRAR |
| Preconditions | Published results exist. |
| Expected Result | Transcript PDF issued. |
| Acceptance Criteria | (1) Transcript includes only published results. |
| Dependencies | FR-EXM-014 |

| FR-DOC-005 | Completion and leaving certificates |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system should generate completion, graduation and leaving certificates. |
| Priority | Should |
| Actor | REGISTRAR |
| Preconditions | Student Graduated, Completed, Withdrawn or Transferred Out. |
| Expected Result | Certificate PDF issued. |
| Acceptance Criteria | (1) Issuance may require Director approval if configured. |
| Dependencies | FR-STU-013, FR-STU-014 |

| FR-DOC-006 | Issued document register |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system should register every issued official document with serial number, type, student, template version, issuer, issue date, status (Valid, Superseded, Revoked) and verification code. |
| Priority | Should |
| Actor | System |
| Preconditions | Document issued. |
| Expected Result | Register entry created. |
| Acceptance Criteria | (1) Serial numbers are unique; revoked documents remain in the register. |
| Dependencies | FR-EXM-016 |

| FR-DOC-007 | Document access permissions |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system shall enforce permissions and record scope for viewing and downloading documents; sensitive documents require student.sensitive.view. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Unauthorised access denied. |
| Acceptance Criteria | (1) Direct file URLs without authorisation are not accessible. |
| Dependencies | FR-AUTH-006 |

| FR-DOC-008 | Uploaded document versioning |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system could retain previous versions when a document of the same type is replaced. |
| Priority | Could |
| Actor | REGISTRAR |
| Preconditions | Document exists. |
| Expected Result | New version stored; previous versions accessible to authorised users. |
| Acceptance Criteria | (1) Replacement does not delete the previous file until the retention policy allows. |
| Dependencies | NFR-PRV-004 |

| FR-DOC-009 | Khmer document rendering |
| --- | --- |
| Module | Document and Certificate Management |
| Description | The system shall generate PDFs with embedded Unicode fonts supporting Khmer (for example Noto Sans Khmer, Noto Serif Khmer or Khmer OS fonts, subject to licence confirmation) and correct complex-script shaping. |
| Priority | Must |
| Actor | System |
| Preconditions | Fonts installed in the backend image. |
| Expected Result | Khmer text renders correctly in all generated PDFs. |
| Acceptance Criteria | (1) A validation set of Khmer words with subscript consonants and vowel signs renders identically to a reference image (TST-091). |
| Dependencies | NFR-CMP-005, RISK-06 |

## 6.13 System Configuration

Configuration holds school-specific rules so that policies are not hard-coded. Configuration values are typed, validated, versioned with effective dates where they affect calculations, and every change is audited.

Requirements summary — System Configuration

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-CFG-001 | School profile | Must | SYSADMIN; DIRECTOR |
| FR-CFG-002 | Academic year settings | Must | ACADADMIN |
| FR-CFG-003 | Calendar settings | Should | ACADADMIN |
| FR-CFG-004 | Grading rules | Must | ACADADMIN |
| FR-CFG-005 | Fee rules | Must | ACCOUNTANT; DIRECTOR |
| FR-CFG-006 | Numbering conventions | Must | SYSADMIN |
| FR-CFG-007 | Language settings | Must | SYSADMIN |
| FR-CFG-008 | Notification settings | Should | SYSADMIN |
| FR-CFG-009 | User permissions | Must | SYSADMIN |
| FR-CFG-010 | System preferences | Must | SYSADMIN |
| FR-CFG-011 | Configuration audit and versioning | Must | System |

| FR-CFG-001 | School profile |
| --- | --- |
| Module | System Configuration |
| Description | The system shall store school name (English/Khmer), address, contact details, logo, official signatory names and titles used on documents. |
| Priority | Must |
| Actor | SYSADMIN; DIRECTOR |
| Preconditions | User holds settings.manage. |
| Expected Result | Profile used in documents and the interface. |
| Acceptance Criteria | (1) Logo upload limited to PNG/SVG and size limit. |
| Dependencies | FR-DOC-002 |

| FR-CFG-002 | Academic year settings |
| --- | --- |
| Module | System Configuration |
| Description | The system shall store per-year settings: current year, term labels, attendance mode, grading scale assignment and promotion rules. |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | Academic year exists. |
| Expected Result | Settings applied for that year. |
| Acceptance Criteria | (1) Settings of closed years are read-only. |
| Dependencies | FR-ACA-009 |

| FR-CFG-003 | Calendar settings |
| --- | --- |
| Module | System Configuration |
| Description | The system should configure school week days, default daily schedule and time zone (proposed default Asia/Phnom_Penh [Assumption A-04]). |
| Priority | Should |
| Actor | ACADADMIN |
| Preconditions | None. |
| Expected Result | Settings applied. |
| Acceptance Criteria | (1) All timestamps stored in UTC and displayed in the configured time zone. |
| Dependencies | NFR-CMP-006 |

| FR-CFG-004 | Grading rules |
| --- | --- |
| Module | System Configuration |
| Description | The system shall provide configuration screens for grading scales, components, calculation methods, rounding and special codes (FR-EXM-001, 002, 006, 008). |
| Priority | Must |
| Actor | ACADADMIN |
| Preconditions | User holds grading.configure. |
| Expected Result | Rules versioned and applied. |
| Acceptance Criteria | (1) Changes after publication create new versions. |
| Dependencies | FR-EXM-001 |

| FR-CFG-005 | Fee rules |
| --- | --- |
| Module | System Configuration |
| Description | The system shall configure allocation order, overdue grace days, late-fee rules (if any), approval thresholds for adjustments, refunds and concessions, payment methods and currencies. |
| Priority | Must |
| Actor | ACCOUNTANT; DIRECTOR |
| Preconditions | User holds fee.configure; thresholds require DIRECTOR. |
| Expected Result | Rules applied. |
| Acceptance Criteria | (1) Approval thresholds can be changed only by users holding finance.policy.manage. |
| Dependencies | FR-FIN-010, FR-FIN-016 |

| FR-CFG-006 | Numbering conventions |
| --- | --- |
| Module | System Configuration |
| Description | The system shall configure patterns for student IDs, staff numbers, application, invoice, receipt and certificate numbers using tokens ({YYYY}, {YY}, {SEQ:n}, fixed text), with sequences per year where specified. |
| Priority | Must |
| Actor | SYSADMIN |
| Preconditions | None. |
| Expected Result | Numbers generated accordingly. |
| Acceptance Criteria | (1) Changing a pattern affects only numbers generated afterwards; uniqueness is always preserved. |
| Dependencies | FR-STU-004, FR-FIN-008 |

| FR-CFG-007 | Language settings |
| --- | --- |
| Module | System Configuration |
| Description | The system shall configure enabled interface languages (English, Khmer), default language, name display order, and which documents are produced in which language [Decision required OQ-09]. |
| Priority | Must |
| Actor | SYSADMIN |
| Preconditions | None. |
| Expected Result | Interface and documents use configured languages. |
| Acceptance Criteria | (1) Users can switch interface language; all interface strings are externalised. |
| Dependencies | NFR-CMP-004 |

| FR-CFG-008 | Notification settings |
| --- | --- |
| Module | System Configuration |
| Description | The system should enable channels, configure provider connections (credentials via secrets), event rules and mandatory categories. |
| Priority | Should |
| Actor | SYSADMIN |
| Preconditions | None. |
| Expected Result | Notification behaviour configured. |
| Acceptance Criteria | (1) A test message function verifies provider configuration. |
| Dependencies | FR-NOT-004 |

| FR-CFG-009 | User permissions |
| --- | --- |
| Module | System Configuration |
| Description | The system shall provide the role and permission management functions defined in FR-AUTH-007. |
| Priority | Must |
| Actor | SYSADMIN |
| Preconditions | None. |
| Expected Result | Permissions configured. |
| Acceptance Criteria | (1) See FR-AUTH-007. |
| Dependencies | FR-AUTH-007 |

| FR-CFG-010 | System preferences |
| --- | --- |
| Module | System Configuration |
| Description | The system shall configure date format, number format, default currency, session timeouts, password policy, file upload limits and data retention periods. |
| Priority | Must |
| Actor | SYSADMIN |
| Preconditions | None. |
| Expected Result | Preferences applied. |
| Acceptance Criteria | (1) Invalid values (for example negative timeouts) are rejected. |
| Dependencies | FR-AUTH-008, NFR-PRV-004 |

| FR-CFG-011 | Configuration audit and versioning |
| --- | --- |
| Module | System Configuration |
| Description | The system shall audit all configuration changes and version settings that affect calculations with effective dates. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | History of configuration available. |
| Acceptance Criteria | (1) The configuration in force on any past date can be determined. |
| Dependencies | FR-AUD-001 |

## 6.14 Audit Logs

Audit logs are distinct from application (technical) logs: audit logs record business events for accountability and are stored in the database in an append-only table; application logs record technical events for troubleshooting (Section 16.8).

Events that must be audited

| Category | Events |
| --- | --- |
| Authentication | Login success/failure, logout, lockout, password change/reset, MFA changes, session revocation |
| User and access | User create/activate/deactivate, role assignment, permission changes, sensitive-permission grants |
| Student records | Create, update (field-level before/after), status changes, guardian link changes, document upload/download (sensitive), duplicate override, imports |
| Enrolment | Enrol, transfer, withdrawal, graduation, capacity override, promotion |
| Attendance | Session submission, edits within window, correction requests and decisions |
| Grades | Assessment structure changes after submission, submission, return to draft, approval, publication, correction requests and decisions |
| Finance | Fee structure activation, invoice issue/void, payment record, duplicate-warning override, allocation, reversal request/decision, refund request/decision, adjustment request/decision, concession approval, reconciliation |
| Administration | Configuration changes, template activation, data exports, backup/restore operations (recorded by operations procedure) |

Required content of each audit entry: unique ID; timestamp (UTC); actor user ID and display name at the time; actor roles; action code; entity type and entity ID; before and after values (changed fields only, with sensitive values masked where required); reason (where required); request ID (correlation); source IP address; user agent; outcome (success/denied/failed).

Requirements summary — Audit Logs

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-AUD-001 | Audit event capture | Must | System |
| FR-AUD-002 | Audit content | Must | System |
| FR-AUD-003 | Immutability | Must | System |
| FR-AUD-004 | Audit search | Must | SYSADMIN; DIRECTOR; ACADADMIN and ACCOUNTANT (own domains) |
| FR-AUD-005 | Audit retention | Must | System |
| FR-AUD-006 | Audit export | Should | SYSADMIN; DIRECTOR |
| FR-AUD-007 | Sensitive event alerts | Should | System |
| FR-AUD-008 | Record history view | Should | Users with record and audit access |

| FR-AUD-001 | Audit event capture |
| --- | --- |
| Module | Audit Logs |
| Description | The system shall create an audit entry for each event listed in Section 6.14 within the same database transaction as the business change. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Audit entry exists whenever the business change is committed. |
| Acceptance Criteria | (1) If the business transaction rolls back, no audit entry is committed; if the audit insert fails, the business transaction fails. (2) Denied attempts on sensitive operations are also recorded. |
| Dependencies | NFR-AUD-001 |

| FR-AUD-002 | Audit content |
| --- | --- |
| Module | Audit Logs |
| Description | The system shall populate all required fields listed in Section 6.14. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Complete audit entries. |
| Acceptance Criteria | (1) Automated tests verify the presence of each field for sample events. |
| Dependencies | — |

| FR-AUD-003 | Immutability |
| --- | --- |
| Module | Audit Logs |
| Description | The system shall prevent update and deletion of audit entries through the application, and the application database role shall have INSERT and SELECT rights only on the audit table. |
| Priority | Must |
| Actor | System |
| Preconditions | None. |
| Expected Result | Audit entries cannot be altered through the application. |
| Acceptance Criteria | (1) An UPDATE or DELETE by the application role on audit_logs fails (TST-095). (2) Optional hash chaining of entries can be enabled to detect tampering. |
| Dependencies | NFR-AUD-002 |

| FR-AUD-004 | Audit search |
| --- | --- |
| Module | Audit Logs |
| Description | The system shall provide audit search by date range, actor, action, entity type and entity ID, limited by the user’s audit domains. |
| Priority | Must |
| Actor | SYSADMIN; DIRECTOR; ACADADMIN and ACCOUNTANT (own domains) |
| Preconditions | User holds audit.view (domain-scoped). |
| Expected Result | Matching entries listed. |
| Acceptance Criteria | (1) Academic users cannot see finance audit entries and vice versa unless granted. |
| Dependencies | FR-AUTH-006 |

| FR-AUD-005 | Audit retention |
| --- | --- |
| Module | Audit Logs |
| Description | The system shall retain audit entries for a configurable period (proposed minimum 7 years for financial and academic events [Decision required OQ-13]) and archive older entries rather than delete them, unless the retention policy requires deletion. |
| Priority | Must |
| Actor | System |
| Preconditions | Retention configured. |
| Expected Result | Entries retained or archived per policy. |
| Acceptance Criteria | (1) Archival is recorded as an operational event. |
| Dependencies | NFR-PRV-004 |

| FR-AUD-006 | Audit export |
| --- | --- |
| Module | Audit Logs |
| Description | The system should export filtered audit entries to Excel/CSV. |
| Priority | Should |
| Actor | SYSADMIN; DIRECTOR |
| Preconditions | User holds audit.export. |
| Expected Result | File generated; export audited. |
| Acceptance Criteria | (1) Exports include filter criteria and generation metadata. |
| Dependencies | FR-RPT-011 |

| FR-AUD-007 | Sensitive event alerts |
| --- | --- |
| Module | Audit Logs |
| Description | The system should notify the Director and System Administrator of configured sensitive events (sensitive permission granted, repeated lockouts, reversal approvals above a threshold). |
| Priority | Should |
| Actor | System |
| Preconditions | Alert rules configured. |
| Expected Result | In-app (and optional email) alerts sent. |
| Acceptance Criteria | (1) Alerts are de-duplicated within a configurable window. |
| Dependencies | FR-NOT-004 |

| FR-AUD-008 | Record history view |
| --- | --- |
| Module | Audit Logs |
| Description | The system should display a change timeline on student, enrolment, result and invoice records. |
| Priority | Should |
| Actor | Users with record and audit access |
| Preconditions | User may view the record and its audit domain. |
| Expected Result | Timeline displayed. |
| Acceptance Criteria | (1) Masked fields remain masked in the timeline. |
| Dependencies | FR-AUD-004 |

## 6.15 Optional Future Modules

The following are future enhancements (Won’t — this release). They are specified briefly so that the architecture does not preclude them. Each requires separate requirements analysis and approval.

Requirements summary — Optional Future Modules

| ID | Title | Priority | Actor |
| --- | --- | --- | --- |
| FR-FUT-001 | Library management | Won’t | Librarian (future role) |
| FR-FUT-002 | Inventory and asset management | Won’t | Admin officer (future role) |
| FR-FUT-003 | Staff leave and payroll | Won’t | HR; payroll officer |
| FR-FUT-004 | Advanced academic analytics | Won’t | DIRECTOR; ACADADMIN |
| FR-FUT-005 | External integrations | Won’t | System |
| FR-FUT-006 | Multi-school management | Won’t | Group administrator (future role) |

| FR-FUT-001 | Library management |
| --- | --- |
| Module | Optional Future Modules |
| Description | Catalogue of library items, borrowing and returns by students and staff, overdue tracking and fines linked to student-specific charges (FR-FIN-003). |
| Priority | Won’t |
| Actor | Librarian (future role) |
| Preconditions | Module approved. |
| Expected Result | Library loans managed. |
| Acceptance Criteria | (1) To be defined during future analysis. |
| Dependencies | FR-FIN-003 |

| FR-FUT-002 | Inventory and asset management |
| --- | --- |
| Module | Optional Future Modules |
| Description | Register of school assets and consumables, assignment to rooms or staff, stock movements and condition tracking. |
| Priority | Won’t |
| Actor | Admin officer (future role) |
| Preconditions | Module approved. |
| Expected Result | Assets tracked. |
| Acceptance Criteria | (1) To be defined. |
| Dependencies | FR-TTB-002 |

| FR-FUT-003 | Staff leave and payroll |
| --- | --- |
| Module | Optional Future Modules |
| Description | Full leave entitlement management and payroll calculation. Payroll is out of scope unless explicitly approved (Section 4.4). |
| Priority | Won’t |
| Actor | HR; payroll officer |
| Preconditions | Module approved; statutory rules defined. |
| Expected Result | Leave and payroll processed. |
| Acceptance Criteria | (1) To be defined. |
| Dependencies | FR-STF-009 |

| FR-FUT-004 | Advanced academic analytics |
| --- | --- |
| Module | Optional Future Modules |
| Description | Trend analysis across years, cohort comparisons and early-warning indicators combining attendance and results. |
| Priority | Won’t |
| Actor | DIRECTOR; ACADADMIN |
| Preconditions | Sufficient historical data. |
| Expected Result | Analytical dashboards. |
| Acceptance Criteria | (1) Any predictive indicator is validated before use and explained to users. |
| Dependencies | FR-RPT-006 |

| FR-FUT-005 | External integrations |
| --- | --- |
| Module | Optional Future Modules |
| Description | Payment gateway or bank integration with automated reconciliation; external identity provider (single sign-on); data exchange with ministry systems in specified formats. |
| Priority | Won’t |
| Actor | System |
| Preconditions | Providers selected; interfaces specified. |
| Expected Result | Integrated services. |
| Acceptance Criteria | (1) Integrations use the adapter pattern and idempotent callbacks. |
| Dependencies | FR-FIN-012 |

| FR-FUT-006 | Multi-school management |
| --- | --- |
| Module | Optional Future Modules |
| Description | Management of several schools in one deployment with school-scoped data, users with access to multiple schools and consolidated reporting (design considerations in Section 10.12). |
| Priority | Won’t |
| Actor | Group administrator (future role) |
| Preconditions | Architecture provisions implemented. |
| Expected Result | Several schools served. |
| Acceptance Criteria | (1) Data of one school is never visible to users of another school without explicit cross-school permission. |
| Dependencies | Section 10.12 |

# 7. Business Rules

Business rules state constraints and policies independent of how they are implemented. They are classified as:

- Baseline integrity rules (B) — rules that protect data integrity, security or traceability. They are recommended as fixed system behaviour and are part of the proposed baseline; they still require approval of this SRS but are not expected to vary by school.

- School policy rules (P) — rules whose content depends on school policy. The system implements them as configurable rules, and the specific values require school approval before go-live (tracked as SD-01 in Section 18.5).

No rule in this document has yet been confirmed by the school.

## 7.1 Student Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-STU-001 | Each student has exactly one student ID, unique across the school and never reused, even after withdrawal or graduation. | B – Baseline | FR-STU-004 |
| BR-STU-002 | A student record cannot be physically deleted once it has enrolments, attendance, results, invoices or payments; it may only change status. Records created in error with no dependent data may be deleted by SYSADMIN with reason (audited). | B – Baseline | FR-STU-003, NFR-INT-006, Section 10.7 |
| BR-STU-003 | A student may have multiple enrolment records across academic years; enrolment history is never overwritten. | B – Baseline | FR-STU-010 |
| BR-STU-004 | A student may hold at most one Active enrolment per academic year. Every enrolment references an existing student and a class belonging to an Open academic year. | B – Baseline | FR-STU-011 |
| BR-STU-005 | Every Enrolled student has at least one active guardian relationship marked as primary contact. (Exception for adult students to be confirmed — OQ-14.) | P – Requires school approval | FR-STU-008 |
| BR-STU-006 | Transfers and withdrawals take effect from an effective date; records dated before that date remain associated with the original class. | B – Baseline | FR-STU-012, FR-STU-013 |
| BR-STU-007 | The list of mandatory admission and registration fields (for example birth certificate number, previous school) is configurable. | P – Requires school approval | FR-STU-001 |
| BR-STU-008 | Minimum and maximum age for admission to each grade level, and the reference date for age calculation, are configurable and produce a warning, not a block, unless configured otherwise. | P – Requires school approval | FR-STU-001 |

## 7.2 Academic Structure Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-ACA-001 | Academic years do not overlap; terms fall within their academic year and do not overlap each other. | B – Baseline | FR-ACA-001, FR-ACA-002 |
| BR-ACA-002 | Exactly one academic year is marked Current at any time. | B – Baseline | FR-ACA-001 |
| BR-ACA-003 | A class belongs to exactly one academic year and one grade level. | B – Baseline | FR-ACA-004 |
| BR-ACA-004 | Class assignments follow configured enrolment rules: capacity is enforced as either a hard limit or a warning with authorised override (policy choice). | P – Requires school approval | FR-ACA-008 |
| BR-ACA-005 | A class subject has at most one main teacher at any point in time; assistant teachers are unlimited. | B – Baseline | FR-STF-005 |
| BR-ACA-006 | Records of a Closed academic year are read-only, except grade corrections through the approved correction workflow. | B – Baseline | FR-ACA-010, FR-EXM-016 |

## 7.3 Timetable Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-TTB-001 | Timetables must respect teacher, classroom and class availability: no teacher, room or class may be scheduled in two overlapping slots within overlapping effective dates; approved leave flags affected slots. | B – Baseline | FR-TTB-004 |
| BR-TTB-002 | Only teachers assigned to the class subject may be timetabled for it, unless an authorised override is recorded. | B – Baseline | FR-TTB-003 |

## 7.4 Attendance Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-ATT-001 | Attendance records follow the attendance mode configured for the academic year (DAILY, SESSION or BOTH). | P – Requires school approval | FR-ATT-001 |
| BR-ATT-002 | There is at most one attendance session per class per date (daily mode) or per timetable entry per date (session mode), and at most one attendance record per student per session. | B – Baseline | FR-ATT-002, FR-ATT-003 |
| BR-ATT-003 | Attendance rate calculation follows the status flags configured for each status (counts as attended, counts as eligible); excused-absence treatment is a school policy. | P – Requires school approval | FR-ATT-008, RPT-04 |
| BR-ATT-004 | Attendance may be edited by the recording teacher only within the configured edit window; afterwards, changes require an approved correction with reason. | P – Requires school approval | FR-ATT-006, FR-ATT-007 |
| BR-ATT-005 | Attendance can be recorded only for students actively enrolled in the class on the session date and only on school days. | B – Baseline | FR-ATT-002 |

## 7.5 Grading Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-GRD-001 | Assessment component weights for a subject and term total exactly 100 %. | B – Baseline | FR-EXM-002, FR-EXM-004 |
| BR-GRD-002 | Scores lie between 0 and the assessment maximum inclusive, or carry a configured special code (ABS, EXC, INC). | B – Baseline | FR-EXM-006 |
| BR-GRD-003 | Grading scale boundaries cover 0–100 % with no gaps or overlaps; lower bounds are inclusive. | B – Baseline | FR-EXM-001 |
| BR-GRD-004 | Grade calculations follow the approved grading rules in force for the academic year (components, method, rounding, special-code treatment); the specific rules are a school policy. | P – Requires school approval | FR-EXM-007, FR-EXM-008 |
| BR-GRD-005 | Published grades cannot be changed except through an approved grade correction; previous versions are retained. | B – Baseline | FR-EXM-015, FR-EXM-016 |
| BR-GRD-006 | The user who approves results or a grade correction cannot be the user who entered or requested the change (segregation of duties). | P – Requires school approval | FR-EXM-011, FR-EXM-016 |
| BR-GRD-007 | Whether class ranks are calculated and shown is a school policy (default: not shown). | P – Requires school approval | FR-EXM-009 |

## 7.6 Financial Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-FIN-001 | Fee structures in use by issued invoices are immutable; changes create a new version that applies only to invoices generated afterwards. | B – Baseline | FR-FIN-002 |
| BR-FIN-002 | A student is not invoiced twice for the same fee item and billing period, except through an explicitly authorised supplementary invoice. | B – Baseline | FR-FIN-006 |
| BR-FIN-003 | Issued invoices are not edited or deleted; corrections are made by approved adjustments, or by voiding invoices that have no active allocations. | B – Baseline | FR-FIN-007, FR-FIN-017 |
| BR-FIN-004 | Allocations never exceed the payment amount in total, nor the invoice outstanding amount for any invoice; allocations occur only between the same currency unless conversion is configured. | B – Baseline | FR-FIN-010 |
| BR-FIN-005 | Concession stacking, maximum combined concession and eligibility criteria are school policies. | P – Requires school approval | FR-FIN-004 |
| BR-FIN-006 | Financial transactions (payments, allocations, refunds, adjustments) are never physically deleted or edited after posting; errors are corrected by reversing entries that reference the original. | B – Baseline | FR-FIN-014 |
| BR-FIN-007 | Each payment request is processed at most once (idempotency key); potential duplicates by reference require explicit confirmation with reason. | B – Baseline | FR-FIN-012 |
| BR-FIN-008 | A refund cannot exceed the student credit available at the time of approval. | B – Baseline | FR-FIN-015 |
| BR-FIN-009 | Reversals, refunds, adjustments above threshold and concessions above threshold require approval by a different user holding the approval permission; thresholds are school policy. | P – Requires school approval | FR-FIN-005, FR-FIN-014, FR-FIN-015, FR-FIN-016 |
| BR-FIN-010 | Every financial adjustment states a reason and references the invoice it affects. | B – Baseline | FR-FIN-016 |
| BR-FIN-011 | Balances are always derived from transactions (invoices, adjustments, allocations, payments, reversals, refunds) and are never stored as independently editable values. Any cached totals must be recomputable and reconciled. | B – Baseline | FR-FIN-018 |
| BR-FIN-012 | Monetary values use exact decimal types with currency-specific precision; every amount is associated with a currency. | B – Baseline | FR-FIN-022 |
| BR-FIN-013 | Late fees, if adopted, are applied by an explicit, auditable process according to configured rules; none are applied by default. | P – Requires school approval | FR-CFG-005 |

## 7.7 Access Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-SEC-001 | Users must not access records outside their permissions and record scope; the backend enforces this for every request. | B – Baseline | FR-AUTH-005, FR-AUTH-006 |
| BR-SEC-002 | Guardians access only students linked to them with portal access enabled; students access only their own records; teachers access only assigned classes. | B – Baseline | FR-AUTH-006 |
| BR-SEC-003 | Users cannot grant roles or permissions to themselves; at least one active System Administrator must always exist. | B – Baseline | FR-AUTH-007 |

## 7.8 Data Retention and History Rules

| Rule ID | Business Rule | Type | Related Requirements |
| --- | --- | --- | --- |
| BR-DAT-001 | Records referenced by other records are deactivated rather than deleted (soft deletion). | B – Baseline | Section 10.7 |
| BR-DAT-002 | Historical academic records remain available and unchanged for the retention period defined by policy; the retention durations are a school/legal policy. | P – Requires school approval | FR-ACA-010, FR-EXM-015, NFR-PRV-004 |
| BR-DAT-003 | Personal data is exported only by authorised users and every export is audited. | B – Baseline | FR-RPT-011 |

## 7.9 Rules Requiring School Approval

The following policy rules must be confirmed, with their parameter values, before the related modules are configured for production.

| Rule ID | Decision Needed | Configured in |
| --- | --- | --- |
| BR-STU-005 | Every Enrolled student has at least one active guardian relationship marked as primary contact | System Configuration — Student settings |
| BR-STU-007 | The list of mandatory admission and registration fields (for example birth certificate number, previous school) is configurable | System Configuration — Student settings |
| BR-STU-008 | Minimum and maximum age for admission to each grade level, and the reference date for age calculation, are configurable and produce a warning, not a block, unless configured otherwise | System Configuration — Student settings |
| BR-ACA-004 | Class assignments follow configured enrolment rules: capacity is enforced as either a hard limit or a warning with authorised override (policy choice) | Academic settings |
| BR-ATT-001 | Attendance records follow the attendance mode configured for the academic year (DAILY, SESSION or BOTH) | Attendance policy |
| BR-ATT-003 | Attendance rate calculation follows the status flags configured for each status (counts as attended, counts as eligible) | Attendance policy |
| BR-ATT-004 | Attendance may be edited by the recording teacher only within the configured edit window | Attendance policy |
| BR-GRD-004 | Grade calculations follow the approved grading rules in force for the academic year (components, method, rounding, special-code treatment) | Grading rules |
| BR-GRD-006 | The user who approves results or a grade correction cannot be the user who entered or requested the change (segregation of duties) | Grading rules |
| BR-GRD-007 | Whether class ranks are calculated and shown is a school policy (default: not shown) | Grading rules |
| BR-FIN-005 | Concession stacking, maximum combined concession and eligibility criteria are school policies | Fee rules |
| BR-FIN-009 | Reversals, refunds, adjustments above threshold and concessions above threshold require approval by a different user holding the approval permission | Fee rules |
| BR-FIN-013 | Late fees, if adopted, are applied by an explicit, auditable process according to configured rules | Fee rules |
| BR-DAT-002 | Historical academic records remain available and unchanged for the retention period defined by policy | Retention settings |

# 8. Non-Functional Requirements

Non-functional requirements define measurable quality attributes. Each requirement uses the format: Requirement ID, Category, Requirement, Measurement, Acceptance Criteria, Priority and Assumptions. Targets are proposed until agreed; none has been measured.

## 8.1 Performance

All performance figures are proposed targets, not measured results. They are to be validated in an agreed test environment with a representative dataset.

Reference load-test conditions (proposed): dataset of 5 academic years with 3,000 students per year, 40 classes per year, 15 subjects per class, daily attendance for 190 school days per year, 8 assessments per subject per term and corresponding invoices and payments [Assumption A-03]; 200 concurrent active users performing a mixed workload (60 % read, 30 % search/list, 10 % write); production-equivalent server resources to be specified; measurement taken at the API after a 5-minute warm-up over a 30-minute steady period, excluding client network latency.

Operations that may legitimately take longer: bulk invoice generation, bulk report card generation, large Excel/PDF exports (over 5,000 rows or 50 pages), data imports, year-end promotion and backup/restore. These run as background jobs (FR-RPT-005) with progress indicators.

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-PERF-001 | Standard API requests (single-record reads, form saves) shall complete within 500 ms at the 95th percentile. | Load test (k6, Locust or equivalent) under reference conditions | p95 ≤ 500 ms; error rate < 1 % | Must | A-03 reference dataset; server sizing agreed |
| NFR-PERF-002 | Student search (ID, partial Latin or Khmer name, guardian phone) shall return the first page within 1 second at the 95th percentile. | Load test with search mix including Khmer queries | p95 ≤ 1.0 s | Must | Trigram/full-text indexes in place (Section 10.11) |
| NFR-PERF-003 | Standard dashboard requests shall complete within 2 seconds at the 95th percentile. | Load test on dashboard endpoints | p95 ≤ 2.0 s | Should | Aggregates may use cached or materialised summaries refreshed at defined intervals |
| NFR-PERF-004 | Standard reports (up to 1,000 rows or 20 PDF pages) shall be generated within 5 seconds at the 95th percentile. | Timed generation of RPT-01 to RPT-13 on reference data | p95 ≤ 5.0 s | Should | Excludes bulk and background exports |
| NFR-PERF-005 | Background jobs shall report progress and complete bulk report-card generation for one class (40 students) within 2 minutes. | Timed background job | ≤ 120 s per class of 40 | Should | One worker process; template complexity as per approved design |
| NFR-PERF-006 | The system shall support 200 concurrent active users under the reference workload without exceeding the targets of NFR-PERF-001 to 004. | Load test ramping to 200 virtual users | All targets met at 200 users | Must | Concurrency figure provisional (OQ-03) |
| NFR-PERF-007 | No single database query executed by a standard request shall exceed 200 ms on the reference dataset; slow queries above 500 ms shall be logged. | PostgreSQL slow-query log and query plans for top 20 endpoints | No standard-request query > 200 ms; slow-query logging active | Should | Indexes per Section 10.11 |
| NFR-PERF-008 | List endpoints shall paginate results with a default page size of 25 and maximum of 100. | API tests | Requests for more than 100 items are capped | Must | — |

## 8.2 Security

Security requirements reference the OWASP Top 10 and OWASP ASVS 4.x Level 2 as guidance. Reference to these documents does not constitute a claim of compliance; compliance would require independent verification.

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-SEC-001 | Authentication shall follow FR-AUTH-001 to 013, with MFA available for privileged roles. | Security test cases; configuration review | All authentication tests pass; MFA enforceable | Must | — |
| NFR-SEC-002 | Authorisation shall be enforced server-side on every endpoint using permission and record scope, with deny-by-default. | Automated authorisation test matrix (Section 15.4) covering each role against each endpoint group | 100 % of matrix cases return expected 200/403/404 | Must | — |
| NFR-SEC-003 | Passwords shall be hashed with Argon2id (preferred) or bcrypt with a work factor reviewed annually; plaintext passwords are never stored or logged. | Code review; database inspection | No reversible password storage | Must | — |
| NFR-SEC-004 | Session cookies shall be HttpOnly, Secure and SameSite=Lax (or Strict); tokens are signed, short-lived and revocable. | Inspection of response headers; token tests | Flags present; revoked tokens rejected | Must | — |
| NFR-SEC-005 | All traffic shall use HTTPS (TLS 1.2 or higher) with HSTS; HTTP requests redirect to HTTPS. | TLS scan (for example SSL Labs or testssl.sh) | No TLS < 1.2; HSTS present | Must | Certificate provisioning depends on hosting (OQ-10) |
| NFR-SEC-006 | All input shall be validated server-side by Pydantic schemas (type, length, format, range); unknown fields are rejected. | API negative tests | Invalid input returns 422 with field errors | Must | — |
| NFR-SEC-007 | Database access shall use parameterised queries via SQLAlchemy; no string-concatenated SQL with user input. | Static analysis (Bandit, Semgrep) and code review; DAST | No SQL injection findings | Must | — |
| NFR-SEC-008 | Output shall be encoded to prevent cross-site scripting: React escaping by default, no unsanitised HTML rendering, a Content Security Policy, and sanitisation of rich text in announcements and templates. | DAST (OWASP ZAP); CSP header check | No high or medium XSS findings | Must | — |
| NFR-SEC-009 | Rate limiting shall apply to authentication endpoints (proposed 10 requests/minute/IP for login) and to general API usage (proposed 300 requests/minute/user). | Automated test exceeding limits | Excess requests receive HTTP 429 | Must | Limits configurable |
| NFR-SEC-010 | Secrets (database passwords, signing keys, provider credentials) shall be supplied through environment variables or a secret store, never committed to Git or stored unencrypted in the database. | Secret scanning in CI (for example gitleaks); configuration review | No secrets in repository history | Must | — |
| NFR-SEC-011 | Cookie-authenticated state-changing requests shall be protected against CSRF using SameSite cookies plus a CSRF token or custom header verified by the backend. | CSRF test from foreign origin | Cross-origin state-changing requests rejected | Must | Applies because sessions use cookies |
| NFR-SEC-012 | File uploads shall be restricted by type allow-list and size, validated by content sniffing, renamed to random identifiers, stored outside the web root, served with Content-Disposition and scanned for malware where a scanner is available. | Upload tests with disallowed and disguised files | Disallowed files rejected | Must | Malware scanning optional (requires additional component; OQ-10) |
| NFR-SEC-013 | Security-relevant events shall be audited (FR-AUD-001) and application logs shall exclude passwords, tokens and sensitive personal data. | Log review | No sensitive values in logs | Must | — |
| NFR-SEC-014 | Personal data shall be protected in transit (TLS) and at rest (encrypted disk or database storage and encrypted backups). | Infrastructure review | Encryption at rest enabled for database volume and backups | Should | Depends on hosting (OQ-10) |
| NFR-SEC-015 | Dependencies shall be scanned for known vulnerabilities in CI (pip-audit, npm audit or equivalent); critical findings block release; high findings are remediated within 30 days. | CI reports | No unresolved critical vulnerabilities at release | Must | — |
| NFR-SEC-016 | Security headers shall be set: Content-Security-Policy, X-Content-Type-Options, Referrer-Policy, frame-ancestors restriction. | Header inspection | Headers present | Must | — |
| NFR-SEC-017 | A penetration test or independent security review should be performed before production launch. | Test report | No unresolved critical or high findings | Should | Budget and provider to be confirmed |

## 8.3 Availability and Reliability

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-AVL-001 | Proposed monthly availability of 99.5 % during agreed service hours, excluding announced maintenance windows. | Uptime monitoring of health endpoint at 1-minute intervals | ≥ 99.5 % per calendar month | Should | Achievability depends on hosting and support arrangements (OQ-10); proposed target only |
| NFR-AVL-002 | Errors shall be handled gracefully: users see a clear message with a reference ID; unhandled exceptions are logged with stack trace and request ID; external service failures do not corrupt core data. | Fault-injection tests | No raw stack traces shown to users; reference ID present | Must | — |
| NFR-AVL-003 | Multi-step business operations (registration, enrolment, payment with allocation, reversal, result publication) shall execute in single ACID database transactions. | Integration tests with forced failure mid-operation | No partial records after failure | Must | — |
| NFR-AVL-004 | Sensitive create operations (payments, refunds, invoice generation, publication) shall support idempotency keys so that retries do not duplicate effects. | Repeat-request tests | Repeated requests produce one effect | Must | — |
| NFR-AVL-005 | After a server restart the service shall recover automatically within 5 minutes without manual intervention, and background jobs interrupted mid-run shall resume or be marked failed for retry. | Restart test | Service healthy ≤ 5 min; no orphaned running jobs | Should | Container restart policy configured |
| NFR-AVL-006 | Planned maintenance shall be scheduled outside school hours where possible, announced at least 48 hours in advance, and display a maintenance page. | Operational procedure review | Procedure documented and followed | Should | — |

## 8.4 Scalability

The school size is unknown [Decision required OQ-02, OQ-03]. The following provisional figures are used for design and test sizing only [Assumption A-03].

| Dimension | Provisional design figure | Notes |
| --- | --- | --- |
| Active students | Up to 3,000 | Design tested to 2× (6,000) |
| Staff | Up to 250 |  |
| Guardian accounts | Up to 5,000 |  |
| Concurrent active users | Up to 200 | Peaks at results publication and fee deadlines |
| Attendance records per year | ≈ 570,000 (3,000 × 190 days, daily mode); ≈ 4.5 million in session mode (8 sessions/day) |  |
| Score records per year | ≈ 720,000 |  |
| Retained history | At least 10 academic years online | Subject to retention policy (OQ-13) |

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-SCL-001 | The system shall meet performance targets with 10 academic years of history at the provisional scale. | Load test on a 10-year synthetic dataset | NFR-PERF targets met | Should | A-03 |
| NFR-SCL-002 | The backend shall be stateless so that additional API instances can be added behind a load balancer without code changes. | Run two API instances in test | Requests succeed across instances; no session affinity required | Should | — |
| NFR-SCL-003 | Large tables (attendance records, audit logs) shall be designed so that partitioning by academic year or date can be introduced without application changes. | Design review | Partition keys available on tables | Could | — |
| NFR-SCL-004 | Database and file storage capacity shall be monitored, with alerts at 75 % utilisation. | Monitoring configuration review | Alerts configured and tested | Should | — |

## 8.5 Usability

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-USA-001 | Navigation shall be consistent across modules: a role-based sidebar, breadcrumbs, and page titles matching menu labels. | Heuristic review; UAT | No navigation inconsistencies of severity “major” in UAT | Must | — |
| NFR-USA-002 | Layouts shall be responsive from 360 px to 1920 px width; portal and attendance/score entry screens shall be fully usable on mobile devices. | Testing on agreed device list | All key tasks completed on mobile and desktop | Must | — |
| NFR-USA-003 | Validation messages shall appear next to the field, explain how to correct the error, be available in English and Khmer, and preserve user input. | UI tests; UAT | All form errors meet the criteria | Must | — |
| NFR-USA-004 | All list screens shall provide search, filters, sorting and pagination consistent with the API conventions. | UI review | Implemented on all list screens | Must | — |
| NFR-USA-005 | A trained teacher shall be able to record daily attendance for a class of 40 students in under 2 minutes and enter scores for 40 students in under 5 minutes. | Timed UAT task with at least 5 teachers | Median time within target | Should | After a 1-hour training session |
| NFR-USA-006 | Each role shall land on a role-specific dashboard showing pending tasks. | UAT | Dashboards available for all roles | Should | — |
| NFR-USA-007 | Destructive or irreversible actions (void, reversal request, publication, deactivation) shall require confirmation summarising the consequence. | UI review | All such actions use confirmation dialogs | Must | — |

## 8.6 Maintainability

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-MNT-001 | The backend shall be organised into modules aligned with Section 6 (routers, schemas, services, repositories per module) with business logic in the service layer, not in route handlers. | Code review | Structure conforms to Section 9.3 | Must | — |
| NFR-MNT-002 | Code shall follow agreed conventions enforced in CI: Ruff and Black (Python), ESLint and Prettier (TypeScript). | CI lint stage | Zero lint errors on main branch | Must | — |
| NFR-MNT-003 | Static typing shall be enforced: mypy (strict for services) for Python and TypeScript strict mode for the frontend. | CI type-check stage | Zero type errors | Must | — |
| NFR-MNT-004 | Automated tests shall achieve at least 80 % line coverage for backend service and domain logic, and 100 % coverage of grade calculation and balance calculation functions. | Coverage report in CI | Thresholds met | Must | — |
| NFR-MNT-005 | All schema changes shall be applied through Alembic migrations that are reviewed, reversible where practicable, and tested against a copy of production-like data before release. | Release checklist | No manual schema changes in production | Must | — |
| NFR-MNT-006 | API documentation shall be generated from the FastAPI OpenAPI schema, with descriptions and examples for every endpoint, and published for each environment except production (or protected in production). | Review of OpenAPI document | All endpoints documented | Must | — |
| NFR-MNT-007 | Application logs shall be structured JSON with timestamp, level, request ID, user ID (where applicable), module and message. | Log inspection | Logs conform to format | Must | — |
| NFR-MNT-008 | Developer documentation shall include setup, architecture overview, module guide, coding conventions, migration procedure and release procedure. | Documentation review | Documents present and current at each release | Should | — |

## 8.7 Data Integrity

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-INT-001 | Business identifiers (student ID, staff number, invoice, receipt, certificate numbers) shall be protected by unique constraints; surrogate keys shall be UUIDs or bigint identities. | Schema review; tests | Constraints present | Must | — |
| NFR-INT-002 | All relationships shall be enforced by foreign keys with explicit ON DELETE behaviour (RESTRICT by default). | Schema review | No relationship without a foreign key, except documented polymorphic audit references | Must | — |
| NFR-INT-003 | Transaction boundaries shall follow Section 10.10; concurrent updates to balances, capacities and sequences shall use row-level locking or optimistic version checks. | Concurrency tests | No lost updates or over-allocation under concurrent load | Must | — |
| NFR-INT-004 | Validation rules shall be implemented at the API (Pydantic), service (business rules) and database (constraints) layers; the database is the final guard for structural rules. | Code and schema review | Structural rules present as constraints | Must | — |
| NFR-INT-005 | Historical records (closed years, published results, posted transactions) shall be preserved unchanged; corrections create new versions or reversing entries. | Tests TST-054, TST-064 | Original values retrievable | Must | — |
| NFR-INT-006 | Soft deletion shall be used for reference and master data (Section 10.7). | Schema review | Applicable tables have status or deleted_at fields | Must | — |
| NFR-INT-007 | A daily automated reconciliation job shall verify that, for every invoice, amount paid equals the sum of active allocations and that allocations do not exceed payment amounts; discrepancies raise an alert. | Job output review; injected discrepancy test | Discrepancies detected and alerted | Should | — |
| NFR-INT-008 | Grade calculations shall be deterministic and identical in screens, PDFs and exports, using a single calculation service. | Comparison tests | Identical values | Must | — |

## 8.8 Backup and Disaster Recovery

RPO and RTO values are proposed targets for discussion and are not commitments [Decision required OQ-15].

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-BKP-001 | Full logical or physical database backups shall run at least daily; continuous WAL archiving should be enabled to support point-in-time recovery. | Backup job logs | Daily backup success recorded; WAL archive continuous (if enabled) | Must | — |
| NFR-BKP-002 | Uploaded and generated files shall be backed up at least daily, consistent with the database backup. | Backup job logs | File backup success recorded | Must | — |
| NFR-BKP-003 | Backups shall be retained: daily for 30 days, weekly for 12 weeks, monthly for 12 months, and year-end backups per retention policy. | Backup inventory review | Retention schedule met | Should | Subject to OQ-13 |
| NFR-BKP-004 | Backups shall be encrypted at rest and in transit, with keys stored separately from the backups. | Configuration review | Encryption enabled | Must | — |
| NFR-BKP-005 | At least one backup copy shall be stored off-site or in an independent location (for example, separate cloud account or offline media) not accessible with production credentials. | Configuration review | Independent copy exists | Must | — |
| NFR-BKP-006 | Proposed Recovery Point Objective: 24 hours with daily backups only; 15 minutes if WAL archiving is enabled. | Restoration test measuring data loss | Data loss within RPO | Must | Proposed target |
| NFR-BKP-007 | Proposed Recovery Time Objective: 8 business hours for full service restoration. | Timed restoration exercise | Service restored within RTO | Must | Proposed target; depends on hosting |
| NFR-BKP-008 | Restoration shall be tested at least quarterly into an isolated environment, verifying data integrity checks and application start-up; results are documented. | Restoration test report | Quarterly test passed and recorded | Must | — |

## 8.9 Compatibility

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-CMP-001 | The web application shall support the current and previous major versions of Chrome, Edge, Firefox and Safari (desktop), and Chrome (Android) and Safari (iOS). | Cross-browser test run | Key workflows pass on all listed browsers | Must | Device list to be confirmed in UAT planning |
| NFR-CMP-002 | PDF exports shall open correctly in common PDF readers and print on A4 paper with correct margins. | Print tests | No clipping; correct page breaks | Must | Paper size A4 assumed (A-05) |
| NFR-CMP-003 | Excel exports shall open in Microsoft Excel 2016 or later and LibreOffice Calc. | Open tests | Files open without repair prompts | Must | — |
| NFR-CMP-004 | All text shall be stored as UTF-8 (PostgreSQL UTF8 encoding); Khmer text shall be stored in Unicode NFC normalised form, searchable with partial matching, and displayed with a Khmer-capable web font. | Round-trip tests with Khmer samples; search tests | Text identical after round trip; search matches | Must | Khmer support required (A-02) |
| NFR-CMP-005 | Generated PDFs shall embed fonts supporting Khmer complex-script shaping (HarfBuzz via WeasyPrint). | Visual comparison test TST-091 | Rendering matches reference | Must | Font licences confirmed |
| NFR-CMP-006 | Dates and times shall be stored in UTC (timestamptz) and displayed in the configured time zone; date-only values (birth dates, attendance dates) shall use date types. | Tests across time zones | No date shifts | Must | — |

## 8.10 Privacy and Compliance

Applicable legal, regulatory and contractual requirements have not been identified [Decision required OQ-12]. This SRS does not claim compliance with any law or standard. The requirements below are good-practice privacy controls to be reviewed against the requirements identified.

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-PRV-001 | Data minimisation: only fields with an approved purpose shall be collected; optional sensitive fields shall be disabled by default and enabled by configuration. | Data inventory review | Every field mapped to a purpose | Must | — |
| NFR-PRV-002 | Purpose limitation: personal data shall be used only for school administration, education and communication purposes stated in the school’s privacy notice. | Policy review | Privacy notice approved and displayed at first login | Should | Notice text by school |
| NFR-PRV-003 | Access restriction per Section 5 and field-level restrictions per Section 5.5. | Authorisation tests | All pass | Must | — |
| NFR-PRV-004 | Retention periods shall be configurable per data category; records past retention shall be anonymised or deleted by an approved, audited process. | Retention job test | Records processed per policy | Should | Periods per OQ-13 |
| NFR-PRV-005 | Exports of personal data shall be limited to authorised roles, audited, and marked with classification and generating user. | Export tests | Exports audited and marked | Must | — |
| NFR-PRV-006 | Secure disposal: deleted files shall be removed from storage and, after backup expiry, from backups; decommissioned media shall be wiped. | Procedure review | Procedure documented | Should | — |
| NFR-PRV-007 | The system shall support responding to a request from a data subject or guardian for a copy of their data through an authorised export. | Functional test | Export of a student’s data produced | Could | Legal basis to be confirmed |

## 8.11 Auditability

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-AUD-001 | All events listed in Section 6.14 shall be audited with the required content. | Audit test suite | All listed events produce entries | Must | — |
| NFR-AUD-002 | Audit entries shall be append-only for the application database role. | TST-095 | Update/delete denied | Must | — |
| NFR-AUD-003 | Audit search for a single entity over one year shall return within 3 seconds. | Performance test on 10 million audit rows | p95 ≤ 3 s | Should | — |
| NFR-AUD-004 | Clock synchronisation (NTP) shall be configured on all servers so that audit timestamps are accurate within 1 second. | Configuration review | NTP active | Must | — |

## 8.12 Accessibility

WCAG 2.2 Level AA is a proposed accessibility target, subject to confirmation [Decision required SD-06].

| ID | Requirement | Measurement | Acceptance Criteria | Priority | Assumptions |
| --- | --- | --- | --- | --- | --- |
| NFR-ACC-001 | All functions shall be operable by keyboard, with visible focus indicators and logical focus order. | Manual keyboard testing of key workflows | All key workflows completed by keyboard only | Should | — |
| NFR-ACC-002 | Form fields shall have programmatic labels; icons and buttons shall have accessible names; images shall have text alternatives. | Automated scan (axe-core) and manual review | No critical axe violations | Should | — |
| NFR-ACC-003 | Text contrast shall be at least 4.5:1 (3:1 for large text and UI components); status shall not be conveyed by colour alone. | Contrast checks | All checks pass | Should | — |
| NFR-ACC-004 | Error messages shall identify the field, describe the problem in text, and be announced to screen readers. | Screen reader testing (NVDA or VoiceOver) | Errors announced | Should | — |
| NFR-ACC-005 | Pages shall declare language (lang attribute), including for Khmer content. | Markup inspection | Correct lang attributes | Should | — |

# 9. System Architecture

## 9.1 Architectural Principles

- Separation of tiers. The Next.js frontend, FastAPI backend and PostgreSQL database are logically and physically separable. The frontend never connects to PostgreSQL; all data access passes through the documented REST API.

- Backend is the authority. All business rules, validation, calculations and authorisation are enforced in the backend. Frontend checks exist only to improve usability.

- Configuration over code. School policies (grading, attendance, fees, numbering, languages) are data, not code (Section 6.13).

- Immutable history. Posted financial transactions, published results and audit entries are never overwritten; corrections create new records.

- Fail safe with external services. Optional integrations cannot block or corrupt core transactions (Section 4.5).

- Modular monolith. A single deployable backend organised into well-bounded modules is proposed for the first release. It is simpler to operate for a single school than microservices, while module boundaries allow later extraction if required.

## 9.2 Evaluation of the Proposed Technology Stack

| Component | Responsibility in the SMS | Evaluation | Notes and Conditions |
| --- | --- | --- | --- |
| Next.js | Routing, page rendering, layout, server-side rendering of authenticated pages where useful, internationalisation of the interface | Suitable | Use the App Router. Server components may call the backend API server-to-server with the user’s session; they must not access the database. |
| React | Component model for screens and reusable UI | Suitable | — |
| TypeScript | Static typing of frontend code and API contracts | Suitable | API client types should be generated from the backend OpenAPI schema to keep frontend and backend aligned. |
| Tailwind CSS | Utility-first styling, responsive layouts, design tokens | Suitable | Define a Khmer-capable font stack (for example Noto Sans Khmer) and line-height adjustments for Khmer script. |
| shadcn/ui | Accessible, customisable UI primitives (dialogs, tables, forms) built on Radix UI | Suitable | Components are copied into the codebase and owned by the project, so updates are manual. Data tables typically use TanStack Table; forms typically use React Hook Form with Zod — these libraries are part of the common shadcn/ui pattern and are noted here for transparency. |
| Python | Backend language | Suitable | Mature libraries for PDF, Excel and data processing. |
| FastAPI | REST API framework, dependency injection for authentication and authorisation, automatic OpenAPI documentation | Suitable | Use dependency-based permission checks on every route. |
| Pydantic | Request/response validation and serialisation | Suitable | Use strict models; forbid extra fields; separate input and output schemas. |
| SQLAlchemy 2.x | ORM and query building; transactions | Suitable | Use the repository/service pattern; explicit transaction boundaries; avoid lazy loading in API responses. |
| Alembic | Schema migrations and seed data (permission catalogue) | Suitable | Migrations are versioned in Git and run as a deployment step. |
| PostgreSQL | System of record; constraints; full-text and trigram search | Suitable | Recommended extensions: pg_trgm (partial-name search including Khmer), btree_gist (timetable overlap exclusion constraints), citext (case-insensitive usernames/emails). Version 15 or later proposed. |
| WeasyPrint | HTML/CSS-to-PDF for report cards, certificates, receipts, statements | Suitable; preferred over ReportLab for Khmer | WeasyPrint uses HarfBuzz/Pango text shaping, which supports Khmer complex script when appropriate fonts are installed. ReportLab’s default text engine does not perform full complex-script shaping; Khmer output with ReportLab would require additional work. Final choice is subject to the Khmer rendering proof of concept (RISK-06). |
| openpyxl | Excel (.xlsx) exports and import templates | Suitable | Use write-only mode for large exports. |
| Git | Version control | Suitable | Trunk-based or short-lived feature branches with pull-request review. |
| Docker | Reproducible packaging of frontend, backend and worker; local development with PostgreSQL | Suitable | Docker Compose sufficient for a single-school deployment; orchestration platforms not required initially. |
| Automated testing | pytest (backend), Vitest/Jest and React Testing Library (frontend), Playwright (end-to-end) | Suitable | Tool choices are proposals. |
| Structured logging | JSON logs from backend and frontend server | Suitable | Python structlog or the standard logging module with a JSON formatter. |
| Automated backups | PostgreSQL backups and file backups | Suitable | pg_dump daily plus optional WAL archiving (for example pgBackRest or WAL-G) for point-in-time recovery. |

Additional components and justification. The following are not part of the proposed stack but are needed to meet the requirements. Each is a minimal choice:

| Component | Why it is necessary | Minimal option |
| --- | --- | --- |
| Background job execution | Bulk invoices, report cards, large exports and notification delivery must not block API requests (FR-RPT-005, NFR-PERF-005) | A worker process using a PostgreSQL-backed job queue table (no additional service). A dedicated broker such as Redis is not required initially. |
| Reverse proxy / TLS termination | HTTPS, HSTS and routing of frontend and API (NFR-SEC-005) | Nginx or Caddy container, or the cloud provider’s load balancer |
| File storage | Uploaded documents and generated PDFs (FR-DOC-001) | Local persistent volume (local server) or S3-compatible object storage (cloud), accessed through one storage interface |
| Email/SMS provider | Optional notifications (FR-NOT-006, 007) | Any SMTP service or SMS gateway, selected by stakeholders (OQ-11) |
| Monitoring | Availability and error alerting (NFR-AVL-001) | Uptime check on /health plus log-based alerting; a full observability platform is optional |

## 9.3 Layered Architecture and Responsibilities

| Layer | Location | Responsibilities | Must Not |
| --- | --- | --- | --- |
| Presentation | Next.js (browser and Next.js server) | Rendering, navigation, form handling, client-side validation for usability, displaying permission-appropriate controls, language switching | Access PostgreSQL; make authorisation decisions; perform authoritative calculations |
| API | FastAPI routers | HTTP endpoints, request parsing, Pydantic validation, authentication dependency, permission dependency, response serialisation, error mapping | Contain business logic |
| Authentication and authorisation | FastAPI dependencies and security module | Token/cookie verification, session state, permission evaluation, record-scope filters | Be bypassed by any route |
| Business logic (services) | Python service modules per domain | Business rules (Section 7), workflows, calculations (grades, balances, attendance), transaction boundaries, audit event creation, outbox events | Depend on HTTP specifics |
| Data access (repositories) | SQLAlchemy repositories | Queries with scope filters, persistence, locking | Contain business decisions |
| Database | PostgreSQL | Durable storage, constraints, indexes, sequences | Be accessed by any client other than the backend and administrative tools |
| Reporting | Backend reporting module and worker | Data assembly via services, HTML template rendering, WeasyPrint PDF, openpyxl Excel | Use separate calculation logic from the services |
| File storage | Storage adapter | Store/retrieve files by key, checksums | Expose public URLs |
| Notifications | Notification module and worker | Render templates, deliver via channels, record status, retry | Run inside business transactions |
| Logging and monitoring | All tiers | Structured logs, health endpoints, metrics, alerts | Log secrets or sensitive personal data |
| Backup and recovery | Operations tooling | Scheduled backups, encryption, off-site copies, restore tests | Depend on application availability |

## 9.4 Diagram 1 — System Context

Figure 1. System Context

## 9.5 Diagram 2 — Frontend, Backend and Database Architecture

Figure 2. Frontend, Backend and Database Architecture

Transactional outbox. When a service commits a business change that requires a notification or background job, it inserts a row in a jobs (outbox) table in the same transaction. The worker processes committed rows. This guarantees that notifications are sent only for committed changes and that delivery failures do not affect the business record.

## 9.6 Diagram 3 — Authentication and Authorisation Flow

Figure 3. Authentication and Authorisation Flow

## 9.7 Diagram 4 — Student Registration Workflow

Figure 4. Student Registration Workflow

## 9.8 Diagram 5 — Attendance Recording Workflow

Figure 5. Attendance Recording Workflow

## 9.9 Diagram 6 — Examination Result Workflow

Figure 6. Examination Result Workflow

## 9.10 Diagram 7 — Fee Invoicing and Payment Workflow

Figure 7. Fee Invoicing and Payment Workflow

## 9.11 Diagram 8 — Report Generation Workflow

Figure 8. Report Generation Workflow

## 9.12 Cross-Cutting Concerns

| Concern | Approach |
| --- | --- |
| Internationalisation | Interface strings in message catalogues (English, Khmer); stored data bilingual where needed (name_en, name_km); API returns both and the frontend selects |
| Time | UTC storage; configured school time zone for display and for determining “school date” |
| Correlation | Each request receives an X-Request-ID propagated to logs and audit entries |
| Configuration | Environment variables for infrastructure; database settings for school policy |
| Health | /health/live and /health/ready (database connectivity) endpoints |

# 10. Database Design

## 10.1 Design Approach

The database is designed in PostgreSQL as the single system of record. The design below is a proposed logical schema, not a final physical schema. It will be refined during detailed design, and every change will be implemented through Alembic migrations.

Common conventions

| Convention | Rule |
| --- | --- |
| Primary keys | id UUID generated by the application (UUID version 7 recommended for index locality). Business numbers (student ID, invoice number) are separate unique columns. |
| Audit columns | All mutable tables include created_at timestamptz NOT NULL, created_by UUID NULL → users.id, updated_at timestamptz NOT NULL, updated_by UUID NULL → users.id. |
| Optimistic locking | Mutable tables include row_version integer NOT NULL DEFAULT 1, incremented on update; updates with a stale version fail with HTTP 409. |
| Soft deletion | Master and reference data use status or is_active; see Section 10.9. |
| Multi-school readiness | Top-level tables include school_id UUID NOT NULL → schools.id (Section 10.12). Child tables inherit school through their parent. |
| Text | text or varchar(n) in UTF-8; bilingual names use name_en and name_km. |
| Money | numeric(14,2) with a currency char(3) column (ISO 4217). KHR may require 0 decimal places in presentation (OQ-08). |
| Dates | date for calendar dates; timestamptz for events. |
| Enumerations | PostgreSQL text with CHECK constraints (easier to migrate than native enum types). |

## 10.2 Review of the Proposed Entity List

The entity list in the project brief was reviewed. The following changes are proposed to remove redundancy and to support history, approvals and integrity.

| Proposed in brief | Decision | Rationale |
| --- | --- | --- |
| documents and student_documents | Replaced by stored_files (file metadata), student_documents (link and type) and issued_documents (generated official documents) | Separates the physical file from its business meaning; avoids two tables holding the same file metadata |
| staff_assignments and teacher_assignments | Keep teacher_assignments only; homeroom teacher held on classes.homeroom_staff_id; staff department/position held on staff | Both tables would record the same staff-to-class relationship |
| timetable_slots | Split into time_slots (period definitions), timetable_versions and timetable_entries | Separates reusable period definitions from scheduled lessons and supports versioning |
| assessments and assessment_components | Kept; assessment_components defines weights, assessments are individual tests | Required for weighted calculations |
| student_scores | Kept for raw scores | — |
| (new) result_batches, student_subject_results | Added | Track workflow status per class subject and term, and store versioned published snapshots (FR-EXM-015) |
| (new) grade_correction_requests, attendance_corrections | Added | Approval workflows with history |
| (new) attendance_statuses | Added | Configurable statuses (FR-ATT-004) |
| (new) fee_categories, concessions, student_concessions, student_charges | Added | Required by FR-FIN-001, 003, 004, 005 |
| refunds, financial_adjustments | Kept | — |
| (new) payment_reversals | Added | Reversal requests and approvals (FR-FIN-014) |
| (new) schools, settings, numbering_sequences | Added | School profile, typed configuration, safe number generation |
| (new) auth_sessions, password_reset_tokens | Added | Session revocation and password reset |
| (new) calendar_events | Added | Academic calendar (FR-ACA-007) |
| (new) announcement_audiences, notification_deliveries | Added | Audience targeting and per-channel delivery status |
| (new) jobs, idempotency_keys | Added | Outbox/background jobs and duplicate-request prevention |
| leave_requests | Kept as optional | Optional module (FR-STF-009) |

## 10.3 Entity Catalogue

### 10.3.1 Authentication and Authorisation

users — user accounts for all roles.

| Column | Type | Null | Constraints / Notes |
| --- | --- | --- | --- |
| id | uuid | No | PK |
| school_id | uuid | No | FK → schools.id |
| username | citext | No | UNIQUE (school_id, username) |
| email | citext | Yes | UNIQUE (school_id, email) where not null |
| phone | varchar(30) | Yes |  |
| display_name | varchar(200) | No |  |
| password_hash | text | No | Argon2id |
| status | text | No | CHECK in (PENDING, ACTIVE, INACTIVE, LOCKED) |
| must_change_password | boolean | No | default false |
| failed_login_count | integer | No | default 0 |
| locked_until | timestamptz | Yes |  |
| mfa_secret_encrypted | bytea | Yes | encrypted TOTP secret |
| preferred_language | text | No | CHECK in (en, km); default from settings |
| staff_id | uuid | Yes | FK → staff.id, UNIQUE |
| guardian_id | uuid | Yes | FK → guardians.id, UNIQUE |
| student_id | uuid | Yes | FK → students.id, UNIQUE |
| last_login_at | timestamptz | Yes |  |

Constraint: at most one of staff_id, guardian_id, student_id is set (CHECK). Indexes: (school_id, status).

roles — id PK; school_id FK; code varchar(50) UNIQUE per school; name_en, name_km; is_system boolean (built-in templates); is_active boolean; default_scope text CHECK in (ALL, ASSIGNED_CLASSES, LINKED_STUDENTS, SELF).

permissions — system catalogue seeded by migrations. id PK; code varchar(100) UNIQUE (for example payment.reverse.approve); module text; description; is_sensitive boolean.

user_roles — many-to-many users ↔ roles. PK (user_id, role_id); FKs; assigned_by FK users; assigned_at; reason text. Index on role_id.

role_permissions — many-to-many roles ↔ permissions. PK (role_id, permission_id); scope_override text NULL (narrower scope for a specific permission).

auth_sessions — id PK; user_id FK; refresh_token_hash text UNIQUE; family_id uuid; created_at; last_seen_at; expires_at; revoked_at NULL; ip_address inet; user_agent text. Index (user_id, revoked_at).

password_reset_tokens — id PK; user_id FK; token_hash UNIQUE; expires_at; used_at NULL.

### 10.3.2 School and Configuration

schools — id PK; code UNIQUE; name_en; name_km; address; phone; email; logo_file_id FK → stored_files; timezone (default Asia/Phnom_Penh, A-04); default_currency char(3).

settings — typed key-value configuration with effective dating. id PK; school_id FK; key varchar(100); value jsonb; academic_year_id FK NULL (year-specific settings); effective_from date; updated_by. UNIQUE (school_id, key, academic_year_id, effective_from). Values validated by Pydantic schemas per key.

numbering_sequences — id PK; school_id; sequence_key (for example INVOICE); period_key (for example 2027); next_value bigint; pattern text. UNIQUE (school_id, sequence_key, period_key). Updated with SELECT … FOR UPDATE inside the issuing transaction to guarantee uniqueness without gaps caused by rolled-back transactions.

### 10.3.3 Student Management

students

| Column | Type | Null | Constraints / Notes |
| --- | --- | --- | --- |
| id | uuid | No | PK |
| school_id | uuid | No | FK → schools.id |
| student_number | varchar(30) | No | UNIQUE (school_id, student_number); immutable (BR-STU-001) |
| first_name_en, last_name_en | varchar(100) | No / No | Latin script |
| first_name_km, last_name_km | varchar(100) | Yes | Khmer script, NFC normalised |
| date_of_birth | date | No |  |
| gender | text | No | values configurable |
| nationality | varchar(60) | Yes |  |
| address | text | Yes |  |
| photo_file_id | uuid | Yes | FK → stored_files.id |
| status | text | No | CHECK in (REGISTERED, ENROLLED, WITHDRAWN, TRANSFERRED_OUT, GRADUATED, COMPLETED) |
| admission_id | uuid | Yes | FK → admissions.id, UNIQUE |
| medical_notes | text | Yes | sensitive (field-level permission) |
| special_needs_notes | text | Yes | sensitive |
| custody_notes | text | Yes | sensitive |
| status_changed_at | date | Yes |  |

Indexes: (school_id, status); GIN trigram on first_name_en || ' ' || last_name_en and first_name_km || ' ' || last_name_km; (date_of_birth).

guardians — id PK; school_id; full_name_en; full_name_km; phone_primary varchar(30) NOT NULL; phone_secondary; email citext; address; occupation; preferred_language; is_active. Indexes: (school_id, phone_primary), trigram on names.

student_guardians — many-to-many students ↔ guardians with attributes. id PK; student_id FK; guardian_id FK; relationship text CHECK (MOTHER, FATHER, LEGAL_GUARDIAN, GRANDPARENT, OTHER); is_primary_contact, is_emergency_contact, is_financially_responsible, portal_access, pickup_authorised booleans; valid_from date; valid_to date NULL. UNIQUE (student_id, guardian_id, valid_from). Partial index on (guardian_id) WHERE valid_to IS NULL AND portal_access — used for guardian scope filtering.

admissions — id PK; school_id; application_number UNIQUE per school; academic_year_id FK; grade_level_id FK; applicant name and DOB fields; guardian_details jsonb (captured before guardian records exist); previous_school; status CHECK (DRAFT, SUBMITTED, UNDER_REVIEW, ACCEPTED, WAITLISTED, REJECTED, WITHDRAWN, CONVERTED); decision_reason; decided_by FK users; decided_at.

stored_files — id PK; school_id; storage_key text UNIQUE (random); original_name; content_type; size_bytes bigint; sha256 char(64); uploaded_by; uploaded_at; deleted_at NULL.

student_documents — id PK; student_id FK; file_id FK → stored_files UNIQUE; document_type text (configurable list); description; is_sensitive; version_no integer; replaces_id FK self NULL.

### 10.3.4 Academic Management

academic_years — id PK; school_id; name UNIQUE per school; start_date; end_date; status CHECK (PLANNED, OPEN, CLOSED); is_current boolean. Exclusion constraint (school_id WITH =, daterange(start_date, end_date, ‘[]’) WITH &&) prevents overlap (BR-ACA-001). Partial unique index on (school_id) WHERE is_current (BR-ACA-002).

terms — id PK; academic_year_id FK; name_en, name_km; sequence smallint; start_date; end_date. UNIQUE (academic_year_id, sequence); exclusion constraint against overlap within the year.

grade_levels — id PK; school_id; code UNIQUE per school; name_en; name_km; sequence; stage; is_active.

classes — id PK; academic_year_id FK; grade_level_id FK; name UNIQUE (academic_year_id, name); capacity integer NULL CHECK > 0; homeroom_staff_id FK → staff NULL; default_classroom_id FK NULL; is_active.

subjects — id PK; school_id; code UNIQUE per school; name_en; name_km; subject_type; is_active.

class_subjects — id PK; class_id FK; subject_id FK; weekly_periods smallint; counts_toward_average boolean; coefficient numeric(5,2) default 1; is_active. UNIQUE (class_id, subject_id).

enrollments

| Column | Type | Null | Constraints / Notes |
| --- | --- | --- | --- |
| id | uuid | No | PK |
| student_id | uuid | No | FK → students.id |
| class_id | uuid | No | FK → classes.id |
| academic_year_id | uuid | No | FK → academic_years.id (denormalised from class for the uniqueness rule; consistency enforced by a composite FK to classes (id, academic_year_id)) |
| start_date | date | No |  |
| end_date | date | Yes |  |
| status | text | No | CHECK in (ACTIVE, TRANSFERRED, WITHDRAWN, COMPLETED) |
| change_reason | text | Yes |  |
| previous_enrollment_id | uuid | Yes | FK self (transfer chain) |
| capacity_override_reason | text | Yes |  |

Partial unique index (student_id, academic_year_id) WHERE status = ‘ACTIVE’ (BR-STU-004). Indexes: (class_id, status), (student_id).

teacher_assignments — id PK; class_subject_id FK; staff_id FK; term_id FK NULL (NULL = whole year); role CHECK (MAIN, ASSISTANT); start_date; end_date NULL. Exclusion constraint preventing two overlapping MAIN assignments for the same class subject (BR-ACA-005). Index (staff_id, end_date) used for teacher scope filtering.

classrooms — id PK; school_id; code UNIQUE per school; name; capacity; room_type; is_active.

time_slots — id PK; academic_year_id FK; label; day_of_week smallint (1–7); start_time time; end_time time; slot_type CHECK (LESSON, BREAK). CHECK end_time > start_time.

timetable_versions — id PK; academic_year_id FK; name; effective_from date; effective_to date NULL; status CHECK (DRAFT, PUBLISHED, SUPERSEDED); published_by; published_at.

timetable_entries — id PK; timetable_version_id FK; class_subject_id FK; staff_id FK; classroom_id FK NULL; time_slot_id FK; denormalised day_of_week, start_time, end_time for constraint use. Exclusion constraints (using btree_gist) within a version on (staff_id, day_of_week, timerange) , (classroom_id, day_of_week, timerange) and (class_id, day_of_week, timerange) (BR-TTB-001).

calendar_events — id PK; academic_year_id FK; title_en, title_km; start_date; end_date; event_type CHECK (HOLIDAY, NON_SCHOOL_DAY, EXAM_PERIOD, EVENT); affects_attendance boolean; visibility CHECK (STAFF, ALL).

### 10.3.5 Attendance

attendance_statuses — id PK; school_id; code UNIQUE per school; label_en; label_km; counts_as_attended boolean; counts_as_eligible boolean; requires_reason boolean; colour; is_active.

attendance_sessions — id PK; class_id FK; session_date date; session_type CHECK (DAILY, LESSON); timetable_entry_id FK NULL (LESSON); class_subject_id FK NULL; status CHECK (OPEN, SUBMITTED, LOCKED, CANCELLED); recorded_by FK users; submitted_at; locked_at. Unique indexes: (class_id, session_date) WHERE session_type=‘DAILY’; (timetable_entry_id, session_date) WHERE session_type=‘LESSON’ (BR-ATT-002).

attendance_records — id PK; attendance_session_id FK; student_id FK; enrollment_id FK; status_id FK → attendance_statuses; remark; minutes_late smallint NULL; excuse_file_id FK NULL. UNIQUE (attendance_session_id, student_id). Index (student_id, attendance_session_id). Candidate for partitioning by academic year.

attendance_corrections — id PK; attendance_record_id FK; old_status_id; new_status_id; reason NOT NULL; requested_by; requested_at; status CHECK (REQUESTED, APPROVED, REJECTED); decided_by; decided_at; decision_note. CHECK decided_by <> requested_by.

### 10.3.6 Examinations and Grades

grading_scales — id PK; school_id; name; version_no; status CHECK (DRAFT, ACTIVE, RETIRED); pass_mark numeric(5,2). UNIQUE (school_id, name, version_no).

grade_boundaries — id PK; grading_scale_id FK; min_percent numeric(5,2); max_percent numeric(5,2); grade_label_en; grade_label_km; grade_point numeric(4,2) NULL; is_pass boolean; sort_order. Exclusion constraint on numrange per scale prevents overlap; completeness (0–100 coverage) validated by the service on activation (BR-GRD-003).

grading_scale_assignments — id PK; academic_year_id FK; grade_level_id FK; grading_scale_id FK. UNIQUE (academic_year_id, grade_level_id). (Small linking table; avoids duplicating scales per grade.)

assessment_components — id PK; academic_year_id FK; term_id FK; grade_level_id FK; subject_id FK NULL (NULL = applies to all subjects of the grade); name_en; name_km; weight_percent numeric(5,2) CHECK (0 < weight ≤ 100); calculation_method CHECK (SUM_OF_MARKS, AVERAGE_OF_PERCENT); sort_order.

assessments — id PK; class_subject_id FK; term_id FK; assessment_component_id FK; name; assessment_date; max_score numeric(7,2) CHECK > 0; status CHECK (ACTIVE, CANCELLED).

student_scores — id PK; assessment_id FK; student_id FK; enrollment_id FK; score numeric(7,2) NULL; special_code CHECK (ABS, EXC, INC) NULL; entered_by; entered_at. UNIQUE (assessment_id, student_id). CHECK (score IS NOT NULL) <> (special_code IS NOT NULL) — exactly one. Range check against max_score enforced by service and by a trigger (BR-GRD-002).

result_batches — workflow unit for one class subject and term. id PK; class_subject_id FK; term_id FK; status CHECK (DRAFT, SUBMITTED, REVIEWED, APPROVED, PUBLISHED); submitted_by/at; reviewed_by/at; approved_by/at; published_by/at; current_version integer. UNIQUE (class_subject_id, term_id).

student_subject_results — versioned calculated results. id PK; result_batch_id FK; student_id FK; version_no integer; component_breakdown jsonb (each component percent and contribution); final_percent numeric(6,2); grade_label_en, grade_label_km; grade_point; is_pass; grading_scale_id FK (version used); rule_snapshot jsonb (weights, method, rounding); is_current boolean; created_at. UNIQUE (result_batch_id, student_id, version_no); partial unique (result_batch_id, student_id) WHERE is_current. Rows are inserted, never updated except is_current flag (FR-EXM-015).

grade_correction_requests — id PK; student_score_id FK NULL; result_batch_id FK; student_id FK; old_value; new_value; reason NOT NULL; requested_by/at; status CHECK (REQUESTED, APPROVED, REJECTED); decided_by/at; CHECK decided_by <> requested_by.

### 10.3.7 Finance

fee_categories — id PK; school_id; code UNIQUE per school; name_en; name_km; is_active.

fee_structures — id PK; academic_year_id FK; grade_level_id FK NULL; class_id FK NULL; name; version_no; status CHECK (DRAFT, PENDING_APPROVAL, ACTIVE, RETIRED); approved_by/at. UNIQUE (academic_year_id, grade_level_id, class_id, name, version_no).

fee_items — id PK; fee_structure_id FK; fee_category_id FK; description; amount numeric(14,2) CHECK ≥ 0; currency char(3); billing_frequency CHECK (ONE_OFF, TERM, MONTHLY, ANNUAL); term_id FK NULL; due_date date NULL; due_rule jsonb NULL; is_mandatory boolean.

concessions — id PK; school_id; code UNIQUE; name; concession_type CHECK (DISCOUNT, SCHOLARSHIP, WAIVER); calculation CHECK (PERCENT, FIXED); value numeric(14,2); currency NULL; applicable_categories uuid[] (or a link table); valid_from; valid_to; is_active.

student_concessions — id PK; student_id FK; concession_id FK; academic_year_id FK; term_id NULL; status CHECK (REQUESTED, APPROVED, REJECTED, ENDED); requested_by; approved_by; reason.

student_charges — id PK; student_id FK; fee_category_id FK; description; amount; currency; due_date; invoice_item_id FK NULL (set when invoiced); status CHECK (PENDING, INVOICED, CANCELLED).

invoices

| Column | Type | Null | Constraints / Notes |
| --- | --- | --- | --- |
| id | uuid | No | PK |
| school_id | uuid | No | FK |
| invoice_number | varchar(40) | Yes | UNIQUE (school_id, invoice_number); assigned on issue |
| student_id | uuid | No | FK → students.id |
| bill_to_guardian_id | uuid | Yes | FK → guardians.id |
| academic_year_id | uuid | No | FK |
| term_id | uuid | Yes | FK |
| issue_date | date | Yes |  |
| due_date | date | No |  |
| currency | char(3) | No |  |
| total_amount | numeric(14,2) | No | Σ items after item concessions; fixed on issue |
| status | text | No | CHECK in (DRAFT, ISSUED, PARTIALLY_PAID, PAID, VOID) — Overdue is derived |
| void_reason | text | Yes | required when VOID |
| generation_run_id | uuid | Yes | FK → jobs.id (bulk run) |

Indexes: (student_id, status), (due_date) WHERE status IN (‘ISSUED’,‘PARTIALLY_PAID’).

invoice_items — id PK; invoice_id FK; fee_item_id FK NULL; student_charge_id FK NULL; fee_category_id FK; description; billing_period_key varchar(20) (for example 2027-T1); quantity numeric(8,2) default 1; unit_amount; concession_amount numeric(14,2) default 0; line_total (stored generated column = quantity × unit_amount − concession_amount). Partial unique index (student via invoice, fee_item_id, billing_period_key) for non-void invoices — implemented through a billing_keys unique index on (student_id, fee_item_id, billing_period_key) maintained in the same transaction (BR-FIN-002).

payments — id PK; school_id; receipt_number UNIQUE per school; student_id FK; payer_name; payer_guardian_id FK NULL; amount numeric(14,2) CHECK > 0; currency; payment_date date; method text (configurable); external_reference; notes; status CHECK (POSTED, REVERSED); recorded_by; idempotency_key uuid UNIQUE; reconciliation_date date NULL. Index (student_id), (method, external_reference).

payment_allocations — id PK; payment_id FK; invoice_id FK; amount numeric(14,2) CHECK > 0; status CHECK (ACTIVE, CANCELLED); allocated_by; allocated_at; cancelled_by_reversal_id FK NULL. Index (invoice_id) WHERE status=‘ACTIVE’. Over-allocation prevented by service-level checks under row locks on the payment and invoice, and by the daily reconciliation job (NFR-INT-007).

payment_reversals — id PK; payment_id FK UNIQUE (a payment is reversed at most once); reason NOT NULL; requested_by/at; status CHECK (REQUESTED, APPROVED, REJECTED); decided_by/at; CHECK decided_by <> requested_by.

refunds — id PK; school_id; refund_number UNIQUE; student_id FK; amount CHECK > 0; currency; method; reference; reason NOT NULL; status CHECK (REQUESTED, APPROVED, REJECTED, COMPLETED); requested_by/at; approved_by/at; completed_at.

financial_adjustments — id PK; invoice_id FK; adjustment_type CHECK (CREDIT, DEBIT); amount CHECK > 0; reason NOT NULL; status CHECK (REQUESTED, APPROVED, REJECTED); requested_by/at; approved_by/at; source CHECK (MANUAL, CONCESSION, LATE_FEE).

### 10.3.8 Staff

staff — id PK; school_id; staff_number UNIQUE per school; first_name_en, last_name_en, first_name_km, last_name_km; gender; date_of_birth; phone; email; position; department; employment_type; start_date; end_date NULL; is_teaching_eligible boolean; employment_status CHECK (ACTIVE, ON_LEAVE, SUSPENDED, RESIGNED, TERMINATED, RETIRED); photo_file_id.

staff_status_history — id PK; staff_id FK; status; effective_date; reason; recorded_by.

staff_documents — id PK; staff_id FK; file_id FK UNIQUE; document_type; description. (Mirrors student_documents; kept separate because access rules differ.)

leave_requests (optional) — id PK; staff_id FK; leave_type; start_date; end_date; reason; status CHECK (REQUESTED, APPROVED, REJECTED, CANCELLED); decided_by/at. CHECK end_date ≥ start_date.

### 10.3.9 Supporting Functionality

announcements — id PK; school_id; title_en, title_km; body_en, body_km (sanitised rich text); priority; status CHECK (DRAFT, SCHEDULED, PUBLISHED, EXPIRED); publish_at; expire_at; author_id.

announcement_audiences — id PK; announcement_id FK; audience_type CHECK (ALL, STAFF, GUARDIANS, STUDENTS, ROLE, GRADE_LEVEL, CLASS); audience_ref_id uuid NULL.

notifications — in-app notifications. id PK; recipient_user_id FK; event_type; title; body; link_path; dedupe_key varchar(200); created_at; read_at NULL. UNIQUE (recipient_user_id, dedupe_key). Index (recipient_user_id, read_at).

notification_deliveries — id PK; notification_id FK; channel CHECK (EMAIL, SMS); destination (masked in UI); status CHECK (QUEUED, SENT, DELIVERED, FAILED); attempts; last_error; provider_message_id; updated_at.

document_templates — id PK; school_id; template_type CHECK (REPORT_CARD, TRANSCRIPT, ENROLMENT_CERT, COMPLETION_CERT, LEAVING_CERT, RECEIPT, STATEMENT, INVOICE); language; version_no; html_content text; css_content text; status CHECK (DRAFT, ACTIVE, RETIRED); activated_by/at. UNIQUE (school_id, template_type, language, version_no).

issued_documents — id PK; school_id; serial_number UNIQUE per school; document_type; student_id FK; template_id FK; file_id FK; source_ref jsonb (for example result batch versions); verification_code varchar(32) UNIQUE; status CHECK (VALID, SUPERSEDED, REVOKED); issued_by/at; revocation_reason.

jobs — outbox and background jobs. id PK; job_type; payload jsonb; status CHECK (QUEUED, RUNNING, SUCCEEDED, FAILED, CANCELLED); attempts; run_after timestamptz; locked_by; locked_at; result_file_id FK NULL; error; created_by; created_at; completed_at. Index (status, run_after). Workers claim jobs using SELECT … FOR UPDATE SKIP LOCKED.

idempotency_keys — key uuid; user_id FK; endpoint varchar(200); request_hash char(64); response_status; response_body jsonb; created_at; expires_at. PK (user_id, key). A repeated key with a different request hash returns HTTP 422.

audit_logs — append-only. id bigint identity PK; occurred_at timestamptz; school_id; actor_user_id NULL; actor_name; actor_roles text[]; action varchar(100); entity_type varchar(60); entity_id uuid NULL; changes jsonb (before/after for changed fields, masked where required); reason; request_id; ip_address inet; user_agent; outcome CHECK (SUCCESS, DENIED, FAILED); prev_hash / entry_hash (optional tamper evidence). Indexes: (entity_type, entity_id, occurred_at), (actor_user_id, occurred_at), (action, occurred_at). Partitioned by month or year when volume requires. The application role has INSERT and SELECT only (FR-AUD-003).

## 10.4 Entity-Relationship Diagrams

The ERD is split into eight views for readability. Only relationships are shown; columns are listed in Section 10.3.

### 10.4.1 Identity and Access

Figure 9. Identity and Access

### 10.4.2 People and Documents

Figure 10. People and Documents

### 10.4.3 Academic Structure and Enrolment

Figure 11. Academic Structure and Enrolment

### 10.4.4 Timetable and Calendar

Figure 12. Timetable and Calendar

### 10.4.5 Attendance

Figure 13. Attendance

### 10.4.6 Examinations and Results

Figure 14. Examinations and Results

### 10.4.7 Fees and Invoicing

Figure 15. Fees and Invoicing

### 10.4.8 Payments and Corrections

Figure 16. Payments and Corrections

## 10.5 Relationship Types

| Type | Examples | Implementation |
| --- | --- | --- |
| One-to-one | users ↔ staff / guardians / students (optional); payments ↔ payment_reversals; stored_files ↔ student_documents | Foreign key with UNIQUE constraint |
| One-to-many | academic_years → terms, classes; classes → enrollments; invoices → invoice_items; assessments → student_scores; attendance_sessions → attendance_records | Foreign key on the “many” side, ON DELETE RESTRICT |
| Many-to-many | users ↔ roles (user_roles); roles ↔ permissions (role_permissions); students ↔ guardians (student_guardians); payments ↔ invoices (payment_allocations); classes ↔ subjects (class_subjects); staff ↔ class_subjects (teacher_assignments) | Associative table with its own attributes and history where relevant |

## 10.6 Historical Data Management

- Effective dating. Relationships that change over time (enrollments, student_guardians, teacher_assignments, timetable_versions, settings) carry start/end or effective dates rather than being overwritten.

- Versioning. Grading scales, fee structures, document templates and published results are versioned; records reference the version used.

- Snapshots. Published results store calculated values and the rule snapshot so that later configuration changes do not alter history.

- Names at the time. Historical documents use the class and subject names stored with the academic year’s records; renaming applies only to new years.

- Closed years. Records of a closed academic year are read-only (BR-ACA-006).

## 10.7 Soft Deletion versus Permanent Deletion

| Category | Policy | Examples |
| --- | --- | --- |
| Master/reference data referenced by other records | Soft deletion only (is_active = false or status) | subjects, grade levels, classrooms, fee categories, roles, users |
| Person records with dependent history | Status change only; physical deletion prohibited (BR-STU-002) | students, staff, guardians |
| Financial transactions | Never deleted or edited after posting; reversal or adjustment entries | payments, allocations, refunds, adjustments, issued invoices |
| Academic results | Never deleted; new versions | student_subject_results |
| Audit logs | Never deleted by the application; archived per retention | audit_logs |
| Records created in error with no dependents | Physical deletion by authorised user with reason, audited | draft admission, draft invoice (prefer void) |
| Expired technical data | Physical deletion by scheduled job | password reset tokens, expired idempotency keys, expired generated export files |
| Data past retention | Anonymisation or deletion through approved retention process (NFR-PRV-004) | per OQ-13 |

## 10.8 Data Validation Layers

| Layer | Validates |
| --- | --- |
| Frontend | Required fields, formats, immediate feedback (usability only) |
| API (Pydantic) | Types, lengths, formats, ranges, enumerations, unknown fields |
| Service | Business rules (Section 7): capacity, workflow status, segregation of duties, cross-record consistency |
| Database | NOT NULL, CHECK, UNIQUE, FOREIGN KEY, EXCLUSION constraints, triggers for score range |

## 10.9 Financial Data Consistency

- Monetary values use numeric; arithmetic in Python uses Decimal with explicit rounding (ROUND_HALF_UP to currency precision unless configured).

- A payment, its allocations and its receipt number are written in one transaction; the student’s open invoices are locked (SELECT … FOR UPDATE) in a consistent order (by invoice ID) to avoid deadlocks and over-allocation.

- Invoice status (PARTIALLY_PAID, PAID) is recalculated within the same transaction as the allocation change.

- Balances are computed from transactions (BR-FIN-011). If performance requires, a derived invoice_balances materialised view or cached columns may be added, refreshed transactionally and verified by the daily reconciliation job.

- Reversals cancel allocations by setting status and linking to the reversal, then mark the payment REVERSED — all in one transaction.

- Numbering sequences are incremented under row lock within the issuing transaction.

## 10.10 Transaction Boundaries

| Operation | Single transaction includes |
| --- | --- |
| Student registration | student, guardians (new), student_guardians, admission status update, student number sequence, audit entries |
| Enrolment / transfer | lock class row (capacity), end previous enrolment, create new enrolment, student status, audit |
| Attendance submission | session status, all attendance records, audit, outbox event for alerts |
| Attendance correction approval | correction status, attendance record update, audit |
| Score submission | result batch status, calculated draft results, audit |
| Results publication | result batch status, new student_subject_results version rows, is_current flags, audit, outbox notifications |
| Grade correction approval | request status, score update, recalculation, new result version, issued document status update, audit |
| Invoice issue | invoice status, invoice number sequence, billing keys, audit, outbox notification |
| Bulk invoice generation | one transaction per invoice (so one failure does not roll back the whole run); run summary in jobs |
| Payment recording | idempotency key, payment, receipt number, allocations, invoice statuses, audit, outbox |
| Payment reversal approval | reversal status, allocation cancellations, payment status, invoice statuses, audit |
| Refund approval/completion | refund status, credit check under lock, audit |
| Role/permission change | role_permissions or user_roles, session revocation if permissions reduced, audit |

## 10.11 Indexing Strategy

| Purpose | Index |
| --- | --- |
| Uniqueness of business identifiers | Unique indexes on student_number, staff_number, invoice_number, receipt_number, serial_number, username |
| Partial-name search (Latin and Khmer) | GIN pg_trgm indexes on concatenated name columns of students, guardians and staff |
| Scope filtering | enrollments (class_id, status), teacher_assignments (staff_id, end_date), student_guardians (guardian_id) WHERE active and portal_access |
| Time-range queries | attendance_sessions (class_id, session_date), payments (payment_date), audit_logs (occurred_at) |
| Workflow queues | jobs (status, run_after), invoices (due_date) WHERE open |
| Foreign keys | Index every foreign key column used in joins or cascading checks |
| Overlap prevention | GiST exclusion constraints for academic years, terms, timetable entries, teacher MAIN assignments |

Index usage will be reviewed against query plans during performance testing (NFR-PERF-007); unused indexes will be removed.

## 10.12 Multi-School Considerations

The first release serves one school (A-01). To allow future multi-school deployment (FR-FUT-006) without redesign:

- school_id is present on all top-level tables from the start, and all repository queries filter by the current school context.

- Unique constraints on business identifiers include school_id.

- Configuration, numbering, templates and roles are school-scoped.

- A future option is PostgreSQL row-level security policies on school_id as defence in depth.

- Users who need access to several schools would require a user_school_memberships table (not created in release 1).

- Alternative deployment models — one database per school versus shared database — should be decided when multi-school support is approved (OQ-16).

# 11. API Requirements

## 11.1 General Conventions

| Topic | Convention |
| --- | --- |
| Base path and versioning | All endpoints are under /api/v1. Breaking changes require a new major version (/api/v2); additive changes (new optional fields, new endpoints) do not. A deprecated version is supported for at least one academic term after its replacement is released. |
| Format | JSON (UTF-8) for requests and responses; snake_case field names; ISO 8601 dates (2027-01-15) and timestamps with offset; monetary amounts as decimal strings ("125.50") with a currency field to avoid floating-point errors. |
| Authentication | Session cookies set by /auth/login (HttpOnly, Secure, SameSite). State-changing requests include header X-CSRF-Token matching the CSRF cookie (NFR-SEC-011). Server-to-server calls from Next.js forward the user’s cookies. |
| Authorisation | Every endpoint declares a required permission (listed below). Record scope is applied automatically. Responses: 401 not authenticated; 403 authenticated but lacking permission; 404 record not found or out of scope. |
| Identifiers | Resource IDs are UUIDs; business numbers (student number, invoice number) are attributes and may be used as search filters. |
| Pagination | Query parameters page (default 1) and page_size (default 25, maximum 100). Response envelope: {"items": [...], "page": 1, "page_size": 25, "total": 312}. Large or frequently changing collections (audit logs) use cursor pagination: cursor, limit, response next_cursor. |
| Filtering | Explicit query parameters per resource (for example ?academic_year_id=…&class_id=…&status=ENROLLED). Multiple values as repeated parameters. Date ranges as date_from, date_to. |
| Sorting | sort parameter with comma-separated fields; prefix - for descending (?sort=last_name_en,-date_of_birth). Only whitelisted fields are sortable. |
| Search | q parameter for free-text search on defined fields (student: number, Latin and Khmer names, guardian phone). Minimum 2 characters. |
| Concurrency | Mutable resources return row_version; updates must send it (If-Match header or body field). Stale versions return 409 Conflict. |
| Idempotency | Sensitive POST operations require header Idempotency-Key: <uuid> (payments, refunds, reversal requests, invoice issue, bulk generation, publication). Replays within 24 hours return the original response; a reused key with a different body returns 422 with code IDEMPOTENCY_KEY_REUSED. |
| Asynchronous operations | Long operations return 202 Accepted with {"job_id": "…"}; status at GET /api/v1/jobs/{job_id}. |
| Rate limiting | 429 Too Many Requests with Retry-After header. |
| Language | Accept-Language: en or km selects the language of messages; data contains both language fields where applicable. |
| Documentation | OpenAPI 3.1 generated by FastAPI, with examples; typed client generated for the frontend. |

## 11.2 Error Response Format

Errors follow RFC 9457 (Problem Details) with application-specific extensions:

{
  "type": "https://sms.example/errors/validation",
  "title": "Validation failed",
  "status": 422,
  "code": "VALIDATION_ERROR",
  "detail": "One or more fields are invalid.",
  "request_id": "01JC9F3K7Z8Q4M",
  "errors": [
    {"field": "scores[3].score", "code": "OUT_OF_RANGE",
     "message": "Score must be between 0 and 100."}
  ]
}

| HTTP | Typical code values | Meaning |
| --- | --- | --- |
| 400 | BAD_REQUEST | Malformed request |
| 401 | NOT_AUTHENTICATED, SESSION_EXPIRED | Login required |
| 403 | PERMISSION_DENIED, PASSWORD_CHANGE_REQUIRED, SELF_APPROVAL_NOT_ALLOWED | Not allowed |
| 404 | NOT_FOUND | Missing or out of scope |
| 409 | CONFLICT, STALE_VERSION, DUPLICATE, CAPACITY_EXCEEDED, TIMETABLE_CONFLICT, INVALID_STATE | Business conflict |
| 422 | VALIDATION_ERROR, BUSINESS_RULE_VIOLATION, IDEMPOTENCY_KEY_REUSED, ATTENDANCE_LOCKED, WEIGHTS_INVALID | Valid JSON but rule violated |
| 429 | RATE_LIMITED | Too many requests |
| 500 | INTERNAL_ERROR | Unexpected error (details logged, not returned) |

## 11.3 Endpoint Catalogue

The catalogue below lists representative endpoints. “Tx” indicates that the operation executes in a single database transaction as defined in Section 10.10. Permission keys are those of the permission catalogue (Section 5).

### 11.3.1 Authentication

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| POST /auth/login | Sign in | Public (rate-limited) | username, password, totp_code? | 200 user summary, roles, permissions; cookies set | 401 generic; 423-equivalent returned as 401 with ACCOUNT_LOCKED; 429 |
| POST /auth/logout | Sign out | Authenticated | — | 204 | — |
| POST /auth/refresh | Rotate tokens | Refresh cookie | — | 204; new cookies | 401 if reused/revoked token (family revoked) |
| GET /auth/me | Current user, effective permissions and scopes | Authenticated | — | 200 profile | — |
| POST /auth/password/change | Change own password | Authenticated | current_password, new_password | 204; other sessions revoked | 422 policy violations — Tx |
| POST /auth/password/reset-request | Request reset link | Public (rate-limited) | email | 202 always | — |
| POST /auth/password/reset | Complete reset | Token | token, new_password | 204 | 422 expired/used token |
| GET /auth/sessions · DELETE /auth/sessions/{id} | List / revoke own sessions | Authenticated | — | 200 list / 204 | 404 |
| POST /auth/mfa/enrol · /auth/mfa/verify | Enrol TOTP | Authenticated | totp_code | 200 recovery codes (once) | 422 invalid code |

### 11.3.2 Users, Roles and Permissions

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET /users | List users | user.view | q, status, role_id, paging | 200 page | — |
| POST /users | Create user (Pending) | user.manage | username, display_name, email?, phone?, staff_id? / guardian_id? / student_id?, role_ids[] | 201 user | 409 DUPLICATE username; sensitive role requires role.manage — Tx |
| PATCH /users/{id} | Update user | user.manage | changed fields, row_version | 200 | 409 stale |
| POST /users/{id}/activate · /deactivate | Change status | user.manage | reason | 200 | 422 last SYSADMIN; 403 self-deactivation — Tx (sessions revoked) |
| POST /users/{id}/reset-password | Admin reset | user.manage | — | 200 temporary password (shown once) | — |
| PUT /users/{id}/roles | Replace role assignments | user.manage (+role.manage for sensitive roles) | role_ids[], reason | 200 | 403 SELF_ASSIGNMENT — Tx |
| GET /roles · POST /roles · PATCH /roles/{id} | Manage roles | role.manage | code, names, default_scope | 200/201 | 409 duplicate code |
| PUT /roles/{id}/permissions | Set role permissions | role.manage | permissions[] {code, scope_override?}, reason | 200 | 422 unknown permission — Tx, audit, alert for sensitive |
| GET /permissions | Permission catalogue | role.manage | — | 200 list | — |

### 11.3.3 Students

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET /students | Search and list | student.view (scoped) | q, academic_year_id, grade_level_id, class_id, status, gender, sort, paging | 200 page of summaries | 422 q < 2 chars |
| POST /students | Register directly | student.create | profile fields, guardians[] (new or guardian_id), relationships, duplicate_override_reason? | 201 student with student_number | 409 POSSIBLE_DUPLICATE with matches unless override reason given — Tx |
| GET /students/{id} | Profile | student.view (scoped, field-filtered) | — | 200 profile | 404 out of scope |
| PATCH /students/{id} | Update profile | student.edit; sensitive fields need student.sensitive.edit | changed fields, row_version | 200 | 409 stale; 422 student_number immutable |
| GET /students/{id}/enrollments | Enrolment history | student.view | — | 200 list | — |
| POST /students/{id}/withdraw | Withdraw / transfer out | student.lifecycle | effective_date, reason, type, destination_school? | 200 | 422 no active enrolment — Tx |
| POST /students/{id}/graduate | Graduate | student.lifecycle | graduation_date | 200 | 422 results not approved (if required) — Tx |
| POST /students/{id}/photo | Upload photo | student.edit | multipart file | 201 file metadata | 415 type; 413 size |
| GET /students/{id}/documents · POST · GET /documents/{doc_id}/download | Documents | student.documents.view / .manage; sensitive requires student.sensitive.view | multipart, document_type, is_sensitive | 200/201/file stream | 403/404; download audited |
| POST /students/import | Bulk import (dry run or commit) | student.import | xlsx file, mode=dry_run\\|commit | 202 job | errors in job result |

### 11.3.4 Guardians

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET /guardians · POST /guardians · PATCH /guardians/{id} | Manage guardians | guardian.view / guardian.manage | names, phones, email, language | 200/201 | 422 phone format |
| POST /students/{id}/guardians | Link guardian | guardian.manage | guardian_id, relationship, flags, valid_from | 201 link | 422 primary contact rule (BR-STU-005) — Tx |
| PATCH /student-guardians/{link_id} | Update or end link | guardian.manage | flags, valid_to | 200 | portal access removed immediately — Tx |

### 11.3.5 Admissions

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET /admissions · POST /admissions · PATCH /admissions/{id} | Manage applications | admission.view / admission.manage | applicant, guardian details, year, grade | 200/201 | 422 required fields per config |
| POST /admissions/{id}/decision | Record decision | admission.decide | decision, reason | 200 | 409 INVALID_STATE |
| POST /admissions/{id}/convert | Convert to student | student.create | duplicate_override_reason? | 201 student | 409 not Accepted — Tx |

### 11.3.6 Academic Years, Terms, Grade Levels, Classes, Subjects

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET/POST /academic-years, PATCH /academic-years/{id} | Manage years | academic.view / academic.configure | name, start_date, end_date | 200/201 | 409 overlapping dates |
| POST /academic-years/{id}/set-current · /close | Set current / close | academic.configure | — | 200 | 422 unpublished results block closing — Tx |
| POST /academic-years/{id}/copy-structure | Copy from previous year | academic.configure | source_year_id, include[] | 202 job | — |
| GET/POST /academic-years/{id}/terms, PATCH /terms/{id} | Terms | academic.configure | name, sequence, dates | 200/201 | 422 outside year; 409 overlap |
| GET/POST /grade-levels, PATCH /grade-levels/{id} | Grade levels | academic.configure | code, names, sequence | 200/201 | 409 duplicate code |
| GET/POST /classes, PATCH /classes/{id} | Classes | academic.view (scoped) / academic.configure | academic_year_id, grade_level_id, name, capacity, homeroom_staff_id | 200/201 | 409 duplicate name |
| GET /classes/{id}/students | Class list | student.view (scoped) | as_of_date | 200 list | — |
| GET/POST /subjects, PATCH /subjects/{id} | Subjects | academic.configure | code, names, type | 200/201 | 409 duplicate |
| GET/POST /classes/{id}/subjects, PATCH /class-subjects/{id} | Class subjects | academic.configure | subject_id, weekly_periods, counts_toward_average, coefficient | 200/201 | 409 already assigned |
| GET/POST /academic-years/{id}/calendar-events | Calendar | academic.view / academic.configure | dates, type | 200/201 | 422 outside year |

### 11.3.7 Enrolments

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| POST /enrollments | Enrol student | enrollment.manage | student_id, class_id, start_date, capacity_override_reason? | 201 | 409 CAPACITY_EXCEEDED; 409 active enrolment exists — Tx |
| POST /enrollments/{id}/transfer | Transfer class | enrollment.manage | target_class_id, effective_date, reason | 201 new enrolment | 409 capacity — Tx |
| POST /enrollments/promotions | Bulk promotion (preview/commit) | enrollment.promote | source_class_id, decisions[], mode | 200 preview / 202 job | Tx per class |

### 11.3.8 Teachers and Staff

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET/POST /staff, PATCH /staff/{id} | Staff profiles | staff.view / staff.manage | profile and employment fields | 200/201 | 409 duplicate staff number |
| POST /staff/{id}/status | Change employment status | staff.manage | status, effective_date, reason | 200 | — Tx |
| GET/POST /teacher-assignments, PATCH /teacher-assignments/{id} | Assign teachers | assignment.manage | class_subject_id, staff_id, role, term_id?, dates | 200/201 | 409 second MAIN teacher; 422 not teaching-eligible |
| GET /staff/{id}/assignments | Assignment history | staff.view or self | academic_year_id | 200 | — |
| GET/POST /leave-requests, POST /leave-requests/{id}/decision | Optional leave | leave.request / leave.approve | dates, type / decision | 200/201 | 403 self-approval |

### 11.3.9 Timetables

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET/POST /time-slots, /classrooms | Periods and rooms | timetable.manage | times / room data | 200/201 | 409 overlapping slot |
| GET/POST /timetable-versions | Versions | timetable.view / timetable.manage | academic_year_id, effective_from | 200/201 | — |
| POST /timetable-versions/{id}/entries · PATCH/DELETE /timetable-entries/{id} | Edit draft entries | timetable.manage | class_subject_id, staff_id, classroom_id, time_slot_id | 201/200/204 | 409 TIMETABLE_CONFLICT with conflicting entry; 409 version not Draft |
| POST /timetable-versions/{id}/publish | Publish | timetable.publish | — | 200 | 422 conflicts remain — Tx, outbox notifications |
| GET /timetables?class_id= / ?staff_id= / ?student_id= | Views | timetable.view (scoped) | date | 200 weekly grid | — |

### 11.3.10 Attendance

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET /attendance/sessions | Sessions for class/date range or teacher’s today | attendance.view (scoped) | class_id, date_from, date_to, mine=true | 200 | — |
| PUT /attendance/sessions | Create or update a session with records (upsert by class+date or entry+date) | attendance.record (scoped) | class_id, session_date, timetable_entry_id?, records[] {student_id, status_code, remark?}, submit: bool, row_version? | 200 session | 422 non-school day; 422 student not enrolled; 422 ATTENDANCE_LOCKED; 409 stale — Tx |
| POST /attendance/records/{id}/corrections | Request correction | attendance.correct.request (scoped) | new_status_code, reason | 201 | 422 session not locked |
| POST /attendance/corrections/{id}/decision | Approve/reject | attendance.correct.approve | decision, note? | 200 | 403 SELF_APPROVAL_NOT_ALLOWED — Tx |
| GET /students/{id}/attendance | History and rate | attendance.view (scoped) | date_from, date_to | 200 records + summary | — |
| GET/PUT /attendance/policy · /attendance/statuses | Policy and statuses | attendance.configure | mode, window, statuses | 200 | 422 invalid config |

### 11.3.11 Assessments and Grades

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET/POST /grading-scales, POST /grading-scales/{id}/activate | Scales | grading.configure | boundaries[] | 200/201 | 422 gaps/overlaps; 409 scale in use (new version required) |
| GET/PUT /assessment-components?academic_year_id&term_id&grade_level_id | Components and weights | grading.configure | components[] {name, weight, method} | 200 | 422 WEIGHTS_INVALID (≠ 100 %) |
| GET/POST /assessments, PATCH /assessments/{id} | Assessments | assessment.manage or assessment.create.own (scoped) | class_subject_id (or grade_level_id for bulk), term_id, component_id, name, max_score, date | 200/201 | 422 max_score ≤ 0 |
| GET /assessments/{id}/scores · PUT /assessments/{id}/scores | Score grid / save drafts | score.enter (scoped) | scores[] {student_id, score?, special_code?} | 200 | 422 OUT_OF_RANGE; 409 batch not Draft — Tx |
| GET /result-batches?class_id&term_id | Workflow status | result.view (scoped) | — | 200 | — |
| GET /result-batches/{id}/preview | Calculated results (draft) | result.view (scoped) | — | 200 per-student breakdown | — |
| POST /result-batches/{id}/submit | Teacher submits | score.submit (scoped) | — | 200 | 422 missing scores; 422 WEIGHTS_INVALID — Tx |
| POST /result-batches/{id}/return | Return to draft | result.review | reason | 200 | 409 state — Tx |
| POST /result-batches/review · /approve | Review / approve (class or batch list) | result.review / result.approve | batch_ids[] | 200 | 403 self-approval; 422 incomplete class — Tx |
| POST /result-batches/publish | Publish | result.publish | batch_ids[]; Idempotency-Key | 200 | 409 not Approved — Tx, snapshot, outbox |
| POST /grade-corrections · POST /grade-corrections/{id}/decision | Correction workflow | result.correct.request / result.correct.approve | student_score_id, new_value, reason / decision | 201/200 | 403 self-approval — Tx (new version) |
| GET /students/{id}/results | Results history | result.view (scoped); portal: published only | academic_year_id, term_id | 200 | — |
| POST /report-cards | Generate report cards | reportcard.generate | class_id or student_ids[], term_id, language | 200 file / 202 job | 422 not published (unless preview watermark) |

### 11.3.12 Invoices and Fees

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET/POST /fee-categories, /fee-structures, POST /fee-structures/{id}/approve | Fee set-up | fee.configure / fee.approve | items[] {category, amount, currency, frequency, due rule} | 200/201 | 409 structure in use (new version) |
| GET/POST /concessions, POST /students/{id}/concessions, POST /student-concessions/{id}/decision | Concessions | concession.configure / concession.request / concession.approve | type, value / decision | 201/200 | 403 self-approval |
| POST /students/{id}/charges | Student-specific charge | invoice.manage | category, amount, description | 201 | 422 amount ≤ 0 |
| POST /invoice-runs | Bulk generation (preview or commit) | invoice.manage | academic_year_id, term_id?, grade_level_id?, class_id?, mode=preview\\|commit; Idempotency-Key | 200 preview / 202 job | duplicate billing keys skipped and reported — Tx per invoice |
| GET /invoices | List | invoice.view (scoped) | student_id, status, overdue=true, due_from, due_to, paging | 200 | — |
| GET /invoices/{id} | Detail with items, allocations, adjustments, outstanding | invoice.view (scoped) | — | 200 | 404 |
| POST /invoices · PATCH /invoices/{id} | Create/edit draft | invoice.manage | items | 201/200 | 409 not Draft |
| POST /invoices/{id}/issue | Issue | invoice.issue | Idempotency-Key | 200 with number | 409 state — Tx |
| POST /invoices/{id}/void | Void | invoice.void | reason | 200 | 409 has active allocations — Tx |
| POST /invoices/{id}/adjustments · POST /adjustments/{id}/decision | Adjustments | adjustment.request / adjustment.approve | type, amount, reason | 201/200 | 403 self-approval; 422 below paid amount — Tx |
| GET /students/{id}/statement | Account statement | invoice.view (scoped) | date_from, date_to, format=json\\|pdf\\|xlsx | 200 | — |

### 11.3.13 Payments

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| POST /payments | Record payment | payment.record | Idempotency-Key; student_id, amount, currency, payment_date, method, external_reference?, payer_name, allocations[]? (manual) or auto_allocate: true, duplicate_confirmation_reason? | 201 payment with receipt_number, allocations, remaining credit | 422 amount ≤ 0; 422 future date; 409 POSSIBLE_DUPLICATE (same method + reference) unless confirmation reason; 422 allocation exceeds outstanding — Tx |
| GET /payments · GET /payments/{id} | List / detail | payment.view (scoped) | date_from, date_to, method, student_id, recorded_by | 200 | — |
| GET /payments/{id}/receipt | Receipt PDF (original or COPY) | payment.view (scoped) | language | 200 PDF | — |
| POST /payments/{id}/allocations | Allocate available credit | payment.record | allocations[] {invoice_id, amount} | 201 | 422 exceeds credit or outstanding — Tx |
| POST /payments/{id}/reversal-requests | Request reversal | payment.reverse.request | reason; Idempotency-Key | 201 | 409 already reversed/requested |
| POST /payment-reversals/{id}/decision | Approve/reject | payment.reverse.approve | decision, note? | 200 | 403 SELF_APPROVAL_NOT_ALLOWED — Tx |
| POST /refunds · POST /refunds/{id}/decision · POST /refunds/{id}/complete | Refund workflow | refund.request / refund.approve / refund.complete | student_id, amount, method, reason | 201/200 | 422 exceeds credit (re-checked under lock on approval) — Tx |
| GET /collections/daily · POST /collections/daily/{date}/reconcile | Daily summary and reconciliation | payment.reconcile | date, user_id? | 200 | 409 already reconciled |

### 11.3.14 Reports

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET /reports | Catalogue for the user | Authenticated | — | 200 list of permitted reports | — |
| POST /reports/{code}/runs | Run report (RPT-01 … RPT-13) | Report-specific (Section 14) + report.export for files | filters{}, format=json\\|pdf\\|xlsx, language | 200 data/file or 202 job | 422 missing required filters; export audited |
| GET /jobs/{id} · GET /jobs/{id}/file | Job status / download | Job owner | — | 200 / file | 404 expired |
| GET /dashboards/{name} | Dashboard indicators (director, academic, finance, teacher) | dashboard.<name>.view | academic_year_id, term_id, date | 200 indicators with as_of timestamp | — |

### 11.3.15 Notifications and Announcements

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET/POST /announcements, PATCH /announcements/{id}, POST /announcements/{id}/publish | Announcements | announcement.view / announcement.create / announcement.publish (scoped audiences) | titles, bodies, audiences[], publish_at, expire_at | 200/201 | 403 audience outside scope; HTML sanitised |
| GET /notifications · POST /notifications/{id}/read · POST /notifications/read-all | In-app notifications | Authenticated (own) | unread=true | 200 | — |
| GET/PUT /me/notification-preferences | Preferences | Authenticated (own) | categories × channels | 200 | 422 mandatory category |
| GET /notification-deliveries?status=FAILED · POST /notification-deliveries/{id}/retry | Monitor delivery | notification.admin | — | 200 | — |

### 11.3.16 Portal (Guardian and Student)

Portal users call the same resource endpoints, automatically limited by scope (LINKED_STUDENTS or SELF) and to published or issued data. Convenience endpoints:

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET /portal/children | Linked children with summary indicators | portal.view | — | 200 | — |
| GET /portal/students/{id}/overview | Attendance rate, latest published results, balance, announcements | portal.view (scoped) | term_id? | 200 | 404 unlinked |

### 11.3.17 Documents and Certificates

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| POST /issued-documents | Issue a certificate or transcript | document.issue | student_id, document_type, language, template_id? | 201 register entry + PDF | 422 student status not eligible; 403 if Director approval required and not granted — Tx (serial number) |
| GET /issued-documents · GET /issued-documents/{id}/file | Register and download | document.register.view (scoped; portal: own/linked, VALID only) | student_id, document_type, status | 200 / file | 404 |
| POST /issued-documents/{id}/revoke | Revoke | document.revoke | reason | 200 | 409 already revoked — audit |
| GET /verify/{verification_code} | Public verification of authenticity (optional, [Decision required SD-02]) | Public (rate-limited) | — | 200 minimal data (document type, issue date, status) | 404 |

### 11.3.18 System Settings and Audit

| Method and Path | Purpose | Permission | Request | Response | Validation and Errors |
| --- | --- | --- | --- | --- | --- |
| GET/PATCH /school-profile | School profile | settings.view / settings.manage | names, address, logo | 200 | — |
| GET /settings · PUT /settings/{key} | Typed settings | settings.view / settings.manage (finance thresholds: finance.policy.manage) | value, academic_year_id?, effective_from? | 200 | 422 schema validation per key — audit |
| GET/PUT /numbering/{sequence_key} | Numbering patterns | settings.manage | pattern | 200 | 422 invalid tokens |
| GET/POST /document-templates, POST /document-templates/{id}/activate, POST /document-templates/{id}/preview | Templates | template.manage | HTML/CSS, language | 200/201/PDF | 422 disallowed HTML (scripts) |
| GET /audit-logs · GET /audit-logs/export | Audit search/export | audit.view (domain-scoped) / audit.export | date_from, date_to, actor_id, action, entity_type, entity_id, cursor | 200 / file | export audited |
| GET /health/live · /health/ready | Health | Public (no data) | — | 200/503 | — |

## 11.4 Representative Payload Example — Record Payment

Request:

POST /api/v1/payments
Idempotency-Key: 6f1c2a8e-3b7d-4c55-9a51-0f2e8b1d7c44
X-CSRF-Token: …
Content-Type: application/json

{
  "student_id": "0192f0b4-…",
  "amount": "300.00",
  "currency": "USD",
  "payment_date": "2027-01-15",
  "method": "BANK_TRANSFER",
  "external_reference": "TRX-889120",
  "payer_name": "Sok Dara",
  "auto_allocate": true
}

Response 201 Created (illustrative values):

{
  "id": "0193a1c2-…",
  "receipt_number": "RCT-2027-000184",
  "status": "POSTED",
  "amount": "300.00",
  "currency": "USD",
  "allocations": [
    {"invoice_id": "…", "invoice_number": "INV-2027-000921", "amount": "250.00", "invoice_outstanding_after": "0.00"},
    {"invoice_id": "…", "invoice_number": "INV-2027-001140", "amount": "50.00", "invoice_outstanding_after": "200.00"}
  ],
  "unallocated_credit": "0.00",
  "row_version": 1
}

## 11.5 Operations Requiring Database Transactions

All write operations execute inside a transaction managed by the service layer (one transaction per request by default). The operations listed in Section 10.10 additionally require explicit locking or multi-table atomicity and are marked “Tx” above. Read-only report queries run in READ COMMITTED (or REPEATABLE READ for multi-query financial reports so totals are consistent within one report).

# 12. User Interface and Navigation

## 12.1 Design Principles

- Professional administrative dashboard built with Next.js, Tailwind CSS and shadcn/ui: left sidebar, top bar (school name, academic year selector, language switch, notifications, user menu), breadcrumbs and a content area.

- Role-aware: the sidebar shows only items the user can use (Section 12.3). Hiding is a usability measure; the backend still enforces access.

- Consistent patterns: every list uses the same data table; every form uses the same field, validation and save behaviour; every irreversible action uses the same confirmation dialog.

- Bilingual: all interface text in English and Khmer; Khmer uses a Khmer-capable font with increased line height.

- Responsive: desktop-first for administrative screens; mobile-first for attendance entry, score entry and portals (NFR-USA-002).

- Accessible: proposed WCAG 2.2 AA (Section 8.12).

- Academic year context: a global academic year selector (defaulting to the current year) filters academic, attendance, examination and finance screens.

## 12.2 Sidebar Structure

| Menu | Sub-items | Primary Requirements |
| --- | --- | --- |
| Dashboard | — (role-specific) | FR-RPT-006 to 009 |
| Students | Student List · Admission · Enrollment · Student Profile (opened from list) · Guardians | FR-STU-001 to 017 |
| Academics | Academic Years · Terms · Grade Levels · Classes · Subjects · Teacher Assignments · Academic Calendar | FR-ACA-001 to 011, FR-STF-005 |
| Timetable | Class Timetables · Teacher Timetables · Rooms and Time Slots | FR-TTB-001 to 009 |
| Attendance | Take Attendance · Attendance Register · Corrections · Attendance Settings | FR-ATT-001 to 013 |
| Examinations | Assessments · Score Entry · Results · Report Cards · Grade Corrections · Grading Settings | FR-EXM-001 to 018 |
| Finance | Fee Structures · Concessions · Invoices · Payments · Receipts · Outstanding Balances · Refunds and Reversals · Daily Collections | FR-FIN-001 to 022 |
| Teachers and Staff | Staff List · Staff Profile · Leave Requests (optional) | FR-STF-001 to 010 |
| Reports | Report Catalogue | FR-RPT-001 to 011, Section 14 |
| Announcements | Announcements · Notification Log | FR-NOT-001 to 010 |
| Documents | Issue Certificate · Issued Documents Register · Templates | FR-DOC-001 to 009 |
| User Management | Users · Roles and Permissions · Permission Review | FR-AUTH-004, 007 |
| System Settings | School Profile · Numbering · Languages · Notification Settings · Fee Rules · System Preferences | FR-CFG-001 to 011 |
| Audit Logs | Audit Search | FR-AUD-004 to 008 |
| Portal menu (guardian/student) | Home · Timetable · Attendance · Results · Fees · Announcements · My Account | FR-PRT-001 to 010 |

## 12.3 Navigation Visibility by Role

Legend: ● visible (full) · ◐ visible with limited items or scope · — hidden.

| Menu | SYSADMIN | DIRECTOR | ACADADMIN | REGISTRAR | TEACHER | ACCOUNTANT | HR | STUDENT | GUARDIAN |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Dashboard | ◐ technical | ● | ● | ● | ● | ● | ● | portal | portal |
| Students | — | ● (read) | ◐ (no admission edit) | ● | ◐ class lists, limited profile | ◐ search for billing | — | — | — |
| Academics | — | ● (read) | ● | ◐ read | ◐ own assignments | — | ◐ assignments (read) | — | — |
| Timetable | — | ● | ● | ◐ read | ◐ own | — | — | portal | portal |
| Attendance | — | ● (read) | ● | ◐ read | ◐ take attendance, own classes | — | — | portal | portal |
| Examinations | — | ◐ results, approvals | ● | ◐ report cards, results (read) | ◐ assessments and score entry for own classes | — | — | portal | portal |
| Finance | — | ◐ read, approvals | — | ◐ invoices (read) | — | ● | — | portal (if enabled) | portal |
| Teachers and Staff | ◐ link accounts | ● (read) | ◐ read | — | ◐ own profile | — | ● | — | — |
| Reports | ◐ user activity | ● | ◐ academic | ◐ student | ◐ own classes | ◐ finance | ◐ staff | — | — |
| Announcements | ● | ● | ● | ● | ◐ own classes | ● | ◐ staff | portal | portal |
| Documents | — | ◐ register, approvals | ◐ register | ● | — | — | — | portal | portal |
| User Management | ● | ◐ permission review | — | — | — | — | — | — | — |
| System Settings | ● | ◐ read | ◐ academic settings | ◐ student settings | — | ◐ fee rules | — | — | — |
| Audit Logs | ● | ● | ◐ academic | — | — | ◐ finance | — | — | — |

## 12.4 Major Screens

### 12.4.1 Dashboard (role-specific)

| Aspect | Specification |
| --- | --- |
| Purpose | Show key indicators and pending tasks for the user’s role |
| Components | KPI cards (Section 14.4), task lists (attendance to record, scores to submit, approvals pending), recent announcements, charts (attendance trend, collection trend) |
| Filters | Academic year, term, date |
| Actions | Navigate to underlying lists by clicking indicators |
| Permissions | dashboard.<role>.view; values scoped |
| States | Loading skeleton cards; empty state “No data for the selected period”; error card with retry and reference ID |

### 12.4.2 Student List

| Aspect | Specification |
| --- | --- |
| Purpose | Find and manage students |
| Components | Search field (ID, Latin/Khmer name, guardian phone), filter panel (year, grade, class, status, gender), data table (photo, student number, name EN/KM, class, status badge, primary guardian phone), pagination, export button |
| Actions | Open profile; Register student; Enrol; Export (PDF/Excel) — each shown only with permission |
| Validation | Search minimum 2 characters |
| States | Loading table skeleton; empty “No students match your filters” with clear-filters action; error banner |

### 12.4.3 Admission

| Aspect | Specification |
| --- | --- |
| Purpose | Record and decide applications |
| Components | Application list with status badges; multi-step form (Applicant → Guardians → Previous school → Documents → Review); decision dialog; convert-to-student action |
| Validation | Required fields per configuration; date of birth not in future; age warning (BR-STU-008); file type/size |
| Permissions | admission.manage, admission.decide, student.create |
| States | Draft autosave indicator; success toast with application number; duplicate warning dialog |

### 12.4.4 Student Profile

| Aspect | Specification |
| --- | --- |
| Purpose | Single view of a student |
| Components | Header (photo, name EN/KM, student number, status, class); tabs: Overview · Guardians · Enrolment History · Attendance · Results · Finance · Documents · History (audit timeline). Tabs hidden without permission |
| Actions | Edit profile; manage guardians; upload document; transfer; withdraw; graduate; issue certificate |
| Validation | Field-level, inline; optimistic locking conflict dialog (“This record was changed by another user. Reload?”) |
| Permissions | Field-level filtering (Section 5.5); sensitive section requires student.sensitive.view |

### 12.4.5 Enrolment

| Aspect | Specification |
| --- | --- |
| Purpose | Enrol, transfer and promote students |
| Components | Class selector with capacity indicator (e.g., 38/40); student picker; effective date; transfer dialog; bulk promotion wizard with per-student decision table and preview |
| Validation | Capacity (block or override reason); one active enrolment per year |
| States | Preview summary before commit; job progress for bulk promotion |

### 12.4.6 Academic Set-up (Years, Terms, Grades, Classes, Subjects)

| Aspect | Specification |
| --- | --- |
| Purpose | Maintain academic structure |
| Components | Data tables with inline create/edit drawers; “Copy from previous year” wizard; class subject matrix (subjects × classes) with weekly periods |
| Validation | Date overlaps; unique codes; capacity positive |
| Permissions | academic.configure |

### 12.4.7 Timetable

| Aspect | Specification |
| --- | --- |
| Purpose | Build and view weekly timetables |
| Components | Weekly grid (days × time slots) per class, teacher or room; entry editor (subject, teacher, room); conflict panel listing conflicts; version selector with Draft/Published badges; publish button |
| Validation | Real-time conflict check via API before save; teacher-assignment check |
| States | Conflicts highlighted in red with explanation; mobile shows day-by-day list |

### 12.4.8 Take Attendance

| Aspect | Specification |
| --- | --- |
| Purpose | Fast attendance recording |
| Components | Class/lesson selector (defaults to teacher’s current lesson), date, student list with photo and segmented status buttons (P/A/L/E), remark field, “Mark all present”, counters, Submit |
| Validation | All students have a status before submission; reason required for configured statuses; locked indicator after edit window |
| States | Unsaved changes warning; success toast “Attendance submitted for Grade 7-A (38 present, 2 absent)”; locked state with “Request correction” action |

### 12.4.9 Score Entry

| Aspect | Specification |
| --- | --- |
| Purpose | Enter assessment scores |
| Components | Assessment selector; spreadsheet-like grid (student, score input, special code menu, computed percentage); keyboard navigation (Enter moves down); import/export template; autosave indicator; Submit button for result batch |
| Validation | Range 0–max per cell with inline error; special code and score mutually exclusive |
| States | Batch status badge (Draft/Submitted/…); read-only after submission; correction request link |

### 12.4.10 Results and Approvals

| Aspect | Specification |
| --- | --- |
| Purpose | Review, approve and publish results |
| Components | Matrix of classes × subjects with batch status badges; per-batch result preview (component breakdown, final %, grade); grade distribution chart; approve/publish actions; return-to-draft dialog with reason |
| Validation | Cannot approve own entries; publication requires approval (if configured) |
| States | Confirmation dialog summarising number of students and classes to be published |

### 12.4.11 Report Cards

| Aspect | Specification |
| --- | --- |
| Purpose | Generate report cards |
| Components | Class/term/language selectors; student multi-select; preview pane; generate (single or bulk) with job progress; download links |
| States | Draft watermark notice for unpublished results |

### 12.4.12 Fee Structures

| Aspect | Specification |
| --- | --- |
| Purpose | Configure fees |
| Components | Structure list per year and grade with version/status badges; item editor (category, amount, currency, frequency, due date or instalment schedule); approval action |
| Validation | Non-negative amounts; currency required; structure in use cannot be edited (new version prompt) |

### 12.4.13 Invoices

| Aspect | Specification |
| --- | --- |
| Purpose | Generate, issue and manage invoices |
| Components | Invoice list (number, student, due date, total, paid, outstanding, status badge incl. Overdue); bulk generation wizard (scope → preview counts and totals → confirm); invoice detail (items, concessions, adjustments, allocations, history); issue, void and adjustment actions |
| Validation | Void disabled when allocations exist (tooltip explains why) |
| States | Bulk run progress and summary (created, skipped as duplicate, failed) |

### 12.4.14 Payments and Receipts

| Aspect | Specification |
| --- | --- |
| Purpose | Record payments quickly and accurately |
| Components | Student search; outstanding invoice list with checkboxes and amounts; payment form (amount, currency, date, method, reference, payer); allocation preview (auto or manual) showing remaining balances and credit; receipt preview/print; reversal request button on posted payments |
| Validation | Amount > 0; date not in future; allocations ≤ outstanding; submit button disabled after first click; idempotency key generated per form instance |
| States | Duplicate-reference warning dialog requiring reason; success panel with receipt number and print button |

### 12.4.15 Outstanding Balances

| Aspect | Specification |
| --- | --- |
| Purpose | Monitor arrears |
| Components | Table by student or class (amount due, paid, outstanding, oldest overdue days, guardian phone); ageing buckets (0–30, 31–60, 61–90, > 90 days); send reminder action; export |
| Permissions | invoice.view, report.export |

### 12.4.16 Refunds and Reversals (Approvals)

| Aspect | Specification |
| --- | --- |
| Purpose | Request and approve financial corrections |
| Components | Request lists by status; detail panel showing original transaction, effect preview (balances before/after), reason; approve/reject with note |
| Validation | Approver ≠ requester; refund ≤ credit |

### 12.4.17 Teachers and Staff

| Aspect | Specification |
| --- | --- |
| Purpose | Manage staff and assignments |
| Components | Staff list; profile with tabs (Details, Employment, Assignments, Documents, Status History); status change dialog |

### 12.4.18 Reports

| Aspect | Specification |
| --- | --- |
| Purpose | Run standard reports |
| Components | Catalogue cards grouped by area; report page with required filters, preview table, export controls (PDF, Excel), language selector |
| States | Background job notice for large exports with link in notifications |

### 12.4.19 Announcements

| Aspect | Specification |
| --- | --- |
| Purpose | Communicate with audiences |
| Components | List; editor with rich text (sanitised), language tabs (EN/KM), audience selector, schedule/expiry, attachments, preview |

### 12.4.20 Documents

| Aspect | Specification |
| --- | --- |
| Purpose | Issue official documents |
| Components | Issue wizard (student → document type → language → preview → issue); issued documents register with status and verification code; template editor with preview (privileged) |

### 12.4.21 User Management

| Aspect | Specification |
| --- | --- |
| Purpose | Manage accounts and permissions |
| Components | Users table (status, roles, last login); user drawer (details, roles, sessions); roles page with permission checklist grouped by module, sensitive permissions marked with a warning icon; permission review report |
| Validation | Reason required for sensitive permissions; cannot edit own roles |

### 12.4.22 System Settings

| Aspect | Specification |
| --- | --- |
| Purpose | Configure school policies |
| Components | Settings sections with typed forms; effective-date selector for calculation-affecting settings; change history panel |

### 12.4.23 Audit Logs

| Aspect | Specification |
| --- | --- |
| Purpose | Investigate changes |
| Components | Filter bar (date range, user, action, entity type, entity ID); results table; detail drawer showing before/after diff; export |

### 12.4.24 Portal Screens

| Screen | Content |
| --- | --- |
| Home | Child switcher (guardians); cards for attendance rate this term, latest published results, outstanding balance, next lessons, announcements |
| Timetable | Weekly view; daily list on mobile |
| Attendance | Calendar heat-map and list of absences/lates |
| Results | Published results by term; download report card |
| Fees | Invoices, payments, receipts, statement download |
| My Account | Contact details (if editable), language, notification preferences, password, sessions |

## 12.5 Common State Patterns

| State | Pattern |
| --- | --- |
| Loading | Skeletons matching the layout; buttons show spinner and are disabled during submission |
| Empty | Illustration-free message explaining why it is empty and the next action (e.g., “No invoices yet — Generate invoices”) |
| Success | Toast for routine saves; result panel for important operations (receipt number, published count) |
| Error | Inline field errors (422); banner for 409/403 with explanation; full-page error with reference ID for 500; session-expired dialog returning to the same page after login |
| Permission | Controls the user cannot use are hidden; direct navigation to a forbidden page shows “You do not have access to this page” |

## 12.6 Reusable Components

| Component | Behaviour |
| --- | --- |
| Data table | Server-side pagination, sorting and filtering; column visibility; row selection; sticky header; responsive card layout on mobile |
| Search field | Debounced (300 ms); minimum characters; clear button; Khmer input supported |
| Filter panel | Chips showing active filters; reset; persisted per user in local storage (convenience only) |
| Pagination | Page size selector (25/50/100); total count |
| Form | Labels above fields; required markers; inline validation; dirty-state warning; submit disabled while pending |
| Confirmation dialog | States action, consequence and affected count; requires typing a reason where required |
| Status badge | Consistent colour and text per status across modules; never colour-only |
| Date picker | Locale-aware; keyboard accessible; restricts to valid ranges (e.g., school days) |
| File upload | Drag-and-drop and browse; type/size hint; progress; virus-scan/processing status |
| Report export control | Format selector (PDF/Excel), language, “generate in background” notice |
| Money display | Currency-aware formatting; negative values for credits shown clearly with label |
| Bilingual name display | Shows Latin and Khmer names according to language setting and display order |
| Approval panel | Shows requester, reason, before/after effect, approve/reject with note |
| Audit timeline | Chronological list of changes with user, time and diff |

# 13. Use Cases and Workflows

## 13.1 Use Case Overview

| ID | Use Case | Primary Actor | Related Requirements |
| --- | --- | --- | --- |
| UC-01 | Register a new student | Registrar | FR-STU-001 to 009 |
| UC-02 | Enrol a student in a class | Registrar | FR-STU-011, FR-ACA-008 |
| UC-03 | Assign a teacher to a subject | Academic Administrator | FR-STF-005 |
| UC-04 | Create a timetable | Academic Administrator | FR-TTB-001 to 005 |
| UC-05 | Record student attendance | Teacher | FR-ATT-002 to 006 |
| UC-06 | Create an examination | Academic Administrator | FR-EXM-002 to 004 |
| UC-07 | Enter and publish examination results | Teacher, Academic Administrator, Director | FR-EXM-005 to 013 |
| UC-08 | Generate a tuition invoice | Accountant | FR-FIN-006 to 008 |
| UC-09 | Record a payment | Accountant | FR-FIN-009 to 012 |
| UC-10 | Generate a receipt | Accountant | FR-FIN-013 |
| UC-11 | View student academic progress | Guardian (also Student, Teacher) | FR-PRT-005, 006, FR-ATT-009 |
| UC-12 | Generate an administrative report | Director | FR-RPT-001 to 004, 010, 011 |
| UC-13 | Create a user and assign permissions | System Administrator | FR-AUTH-004, 007 |
| UC-14 | Correct an examination result | Teacher, Academic Administrator, Director | FR-EXM-016 |
| UC-15 | Reverse an incorrect financial transaction | Accountant, Director | FR-FIN-014 |

## 13.2 Use Case Specifications

### UC-01 Register a New Student

| Element | Description |
| --- | --- |
| Primary actor | Registrar |
| Preconditions | Registrar signed in with student.create; target academic year exists; either an Accepted application exists or direct registration is permitted |
| Main success flow | 1. Registrar opens an Accepted application and selects Convert to student (or Register student). 2. System pre-fills applicant and guardian data. 3. Registrar completes the profile (English and Khmer names, date of birth, gender, address). 4. System checks for duplicates (FR-STU-009) and finds none. 5. Registrar adds or links guardians and sets relationship flags, including one primary contact. 6. Registrar saves. 7. System validates, generates the student number, creates student, guardians and links in one transaction, marks the application Converted, and writes audit entries. 8. System displays the new profile with the student number. 9. Registrar uploads photograph and documents. |
| Alternative flows | A1 (step 4): Possible duplicate found — system shows matches; Registrar links to the existing student (flow ends) or confirms a new record with reason (continue at 5). A2 (step 1): Direct registration without application — Registrar enters all data manually. A3 (step 5): Guardian already exists — Registrar searches by phone and links the existing guardian. |
| Exception flows | E1: Validation failure — fields highlighted; nothing saved. E2: No primary contact — save blocked (BR-STU-005). E3: Concurrent edit of the application — 409; Registrar reloads. E4: Upload rejected (type/size) — message shown; profile remains saved. |
| Postconditions | Student exists with status Registered and a unique student number; guardians linked; audit entries written |
| Related requirements | FR-STU-001 to 009, FR-STU-004, BR-STU-001, BR-STU-005, NFR-AVL-003 |

### UC-02 Enrol a Student in a Class

| Element | Description |
| --- | --- |
| Primary actor | Registrar |
| Preconditions | Student Registered (or Enrolled in a previous year); class exists in an Open academic year |
| Main success flow | 1. Registrar opens the student profile and selects Enrol. 2. System lists classes for the chosen academic year with capacity indicators. 3. Registrar selects a class and start date. 4. System locks the class row, checks capacity and existing active enrolment, creates the enrolment, sets the student status to Enrolled and audits. 5. System confirms; the student appears in the class list. |
| Alternative flows | A1: Class full and policy is “warn” — Registrar with enrollment.override_capacity enters a reason and proceeds. A2: Bulk enrolment through promotion (FR-STU-016). |
| Exception flows | E1: Class full and policy is “block” — 409 CAPACITY_EXCEEDED. E2: Student already has an active enrolment for the year — 409; Registrar is offered Transfer instead. |
| Postconditions | Active enrolment exists; student eligible for invoicing and appears in attendance and score entry lists |
| Related requirements | FR-STU-011, FR-ACA-008, BR-STU-004, BR-ACA-004 |

### UC-03 Assign a Teacher to a Subject

| Element | Description |
| --- | --- |
| Primary actor | Academic Administrator |
| Preconditions | Class subject exists; teacher is an active, teaching-eligible staff member |
| Main success flow | 1. Administrator opens Teacher Assignments for the class. 2. Selects a class subject and a teacher, role Main, effective dates. 3. System validates and creates the assignment, audits it and notifies the teacher. 4. Teacher now sees the class in attendance, score entry and timetable views. |
| Alternative flows | A1: Replace the main teacher mid-year — system end-dates the existing assignment on the day before the new start date. A2: Add an assistant teacher. |
| Exception flows | E1: Another Main teacher overlaps — 409 with the conflicting assignment. E2: Teacher not teaching-eligible or inactive — 422. |
| Postconditions | Teacher holds scope over the class subject for the effective period |
| Related requirements | FR-STF-005, BR-ACA-005, FR-AUTH-006 |

### UC-04 Create a Timetable

| Element | Description |
| --- | --- |
| Primary actor | Academic Administrator |
| Preconditions | Time slots, rooms, class subjects and teacher assignments exist |
| Main success flow | 1. Administrator creates a Draft timetable version with an effective-from date. 2. For each class, places class subjects into time slots; the teacher defaults to the assigned teacher; selects a room. 3. System checks teacher, room and class conflicts on each save. 4. System compares scheduled periods with planned weekly periods. 5. Administrator publishes the version. 6. System end-dates the previous version, makes the new version visible and notifies affected users. |
| Alternative flows | A1: Copy previous version and edit. A2: Substitute teacher for specific dates (FR-TTB-006). |
| Exception flows | E1: Conflict detected — save rejected with the conflicting entry identified. E2: Publish attempted with unresolved conflicts or under-scheduled subjects — conflicts block; under-scheduling produces a warning requiring confirmation. |
| Postconditions | Published timetable effective from the stated date; attendance sessions generated if session mode is enabled |
| Related requirements | FR-TTB-001 to 008, BR-TTB-001, BR-TTB-002 |

### UC-05 Record Student Attendance

| Element | Description |
| --- | --- |
| Primary actor | Teacher |
| Preconditions | Teacher signed in; today is a school day; teacher is homeroom (daily mode) or subject teacher (session mode) |
| Main success flow | 1. Teacher opens Take Attendance; system proposes the current class or lesson. 2. System lists students actively enrolled on the date. 3. Teacher selects Mark all present and changes exceptions (Absent, Late with minutes, Excused with reason). 4. Teacher submits. 5. System validates, saves the session and records in one transaction, audits, and queues absence notifications. 6. System displays a summary. |
| Alternative flows | A1: Teacher edits the session later within the edit window. A2: Academic Administrator records attendance on behalf of an absent teacher. A3: Unscheduled lesson — teacher creates a manual session with reason. |
| Exception flows | E1: Non-school day — blocked. E2: Edit window passed — session locked; teacher submits a correction request (FR-ATT-007). E3: Network failure during submit — client retries with the same session key; no duplicate session (BR-ATT-002). |
| Postconditions | Attendance session submitted; rates updated; notifications queued per policy |
| Related requirements | FR-ATT-002 to 010, BR-ATT-002, BR-ATT-005 |

### UC-06 Create an Examination

| Element | Description |
| --- | --- |
| Primary actor | Academic Administrator |
| Preconditions | Term exists; grading scale assigned; assessment components defined with weights totalling 100 % |
| Main success flow | 1. Administrator selects term and grade level and opens Assessments. 2. Selects Create examination (e.g., “Midterm Examination”), component (Midterm), date and maximum mark. 3. Chooses to create it for all classes of the grade (bulk) or selected class subjects. 4. System creates assessments for each class subject and confirms the count. 5. Teachers see the new assessments in score entry. |
| Alternative flows | A1: Teacher creates a classroom quiz for own class subject (if assessment.create.own). |
| Exception flows | E1: Components invalid (weights ≠ 100 %) — 422 WEIGHTS_INVALID. E2: Result batch already submitted for a class subject — assessment cannot be added there without returning the batch to Draft. |
| Postconditions | Assessments exist for the selected class subjects |
| Related requirements | FR-EXM-002 to 004, BR-GRD-001 |

### UC-07 Enter and Publish Examination Results

| Element | Description |
| --- | --- |
| Primary actor | Teacher (entry), Academic Administrator (review, publish), Director (approval if configured) |
| Preconditions | Assessments exist; teacher assigned; result batch in Draft |
| Main success flow | 1. Teacher enters scores in the grid (autosaved). 2. System validates each score (range, special codes). 3. Teacher previews calculated results and submits the batch. 4. System locks the batch (Submitted). 5. Academic Administrator reviews class results and marks Reviewed. 6. Director approves (if configured). 7. Academic Administrator publishes. 8. System creates result snapshots, makes results visible in portals and queues notifications to guardians and students. |
| Alternative flows | A1: Score import from Excel template (FR-EXM-018). A2: Administrator returns a batch to Draft with reason; teacher corrects and resubmits. A3: Director approval not required — publish directly after review. |
| Exception flows | E1: Missing scores — submission blocked with list of students. E2: Approver is the score enterer — 403 SELF_APPROVAL_NOT_ALLOWED. E3: Notification delivery fails — results remain published; failure listed for retry. |
| Postconditions | Results Published with version 1 snapshots; report cards can be generated |
| Related requirements | FR-EXM-005 to 013, FR-EXM-015, BR-GRD-002, 004, 006 |

Figure 17. UC-07 Enter and Publish Examination Results

### UC-08 Generate a Tuition Invoice

| Element | Description |
| --- | --- |
| Primary actor | Accountant |
| Preconditions | Active fee structure for the year and grade; students actively enrolled; concessions approved |
| Main success flow | 1. Accountant opens Invoices → Generate. 2. Selects academic year, term and scope (grade or class). 3. System previews the number of invoices, items and total amount, listing students already invoiced for the period (to be skipped). 4. Accountant confirms. 5. System runs a background job creating Draft invoices one per transaction, applying concessions, and reports created/skipped/failed counts. 6. Accountant reviews and issues invoices (bulk). 7. System assigns invoice numbers, makes invoices visible in the portal and notifies guardians. |
| Alternative flows | A1: Individual invoice for one student including student-specific charges. A2: Accountant issues invoices immediately in the same run if configured. |
| Exception flows | E1: No active fee structure — run blocked. E2: Duplicate billing key — student skipped and reported (BR-FIN-002). E3: Individual failure — recorded in run summary; other invoices unaffected. |
| Postconditions | Issued invoices with unique numbers; balances updated |
| Related requirements | FR-FIN-002, 005, 006, 007, 008, BR-FIN-001, 002 |

### UC-09 Record a Payment

| Element | Description |
| --- | --- |
| Primary actor | Accountant |
| Preconditions | Student has issued invoices or the payment is an advance; accountant holds payment.record |
| Main success flow | 1. Accountant searches the student. 2. System shows outstanding invoices and credit. 3. Accountant enters amount, date, method, reference and payer. 4. System proposes allocation (oldest due first). 5. Accountant confirms. 6. System, using the form’s idempotency key, records the payment, receipt number and allocations in one transaction, updates invoice statuses and audits. 7. System displays the receipt number and offers printing (UC-10). |
| Alternative flows | A1: Manual allocation to selected invoices. A2: Overpayment — remainder becomes credit. A3: Advance payment with no invoices — full amount becomes credit. |
| Exception flows | E1: Double-click or network retry — same idempotency key returns the original payment (no duplicate). E2: Same method and external reference already recorded — warning; accountant cancels or confirms with reason. E3: Allocation exceeds outstanding (concurrent payment) — 422; accountant refreshes. E4: Currency mismatch with invoice — allocation blocked (BR-FIN-004). |
| Postconditions | Payment Posted; allocations active; balances and invoice statuses updated |
| Related requirements | FR-FIN-009 to 012, BR-FIN-004, BR-FIN-007, NFR-AVL-004 |

### UC-10 Generate a Receipt

| Element | Description |
| --- | --- |
| Primary actor | Accountant |
| Preconditions | Payment Posted |
| Main success flow | 1. After recording a payment (or from the payment detail), accountant selects Print receipt and language. 2. System renders the receipt template with school header, receipt number, payer, student, amount in figures, method, reference, allocations, remaining balance and cashier name. 3. PDF opens for printing; receipt also visible in the guardian portal. |
| Alternative flows | A1: Reprint — PDF marked “COPY” and reprint audited. |
| Exception flows | E1: Payment Reversed — receipt marked “CANCELLED”. E2: PDF generation failure — error with reference ID; payment unaffected. |
| Postconditions | Receipt issued |
| Related requirements | FR-FIN-013, FR-DOC-009, RPT-12 |

### UC-11 View Student Academic Progress

| Element | Description |
| --- | --- |
| Primary actor | Guardian (also Student for self, Teacher for assigned classes) |
| Preconditions | Guardian account active and linked to the student with portal access |
| Main success flow | 1. Guardian signs in and selects a child. 2. System shows overview: attendance rate this term, latest published results, outstanding balance, announcements. 3. Guardian opens Results, selects a term and views subject results and grades. 4. Guardian downloads the published report card. 5. Guardian opens Attendance to see absences and lates. |
| Alternative flows | A1: Guardian with several children switches child. |
| Exception flows | E1: Results not yet published — “Results for this term are not yet available”. E2: Link ended or portal disabled — child no longer listed; direct URL returns 404. |
| Postconditions | None (read-only) |
| Related requirements | FR-PRT-002 to 007, FR-AUTH-006, BR-SEC-002 |

### UC-12 Generate an Administrative Report

| Element | Description |
| --- | --- |
| Primary actor | Director (or any user with the report permission) |
| Preconditions | User holds the report’s permission |
| Main success flow | 1. User opens Reports and selects, e.g., Fee Collection Summary (RPT-09). 2. Sets required filters (date range, academic year). 3. Previews on screen. 4. Exports to PDF or Excel. 5. System generates the file with metadata and audits the export. |
| Alternative flows | A1: Large report runs in background; user is notified when ready. |
| Exception flows | E1: Missing required filter — 422. E2: Generation failure — job marked Failed with reference ID. |
| Postconditions | File delivered; export audited |
| Related requirements | FR-RPT-001 to 005, 010, 011 |

### UC-13 Create a User and Assign Permissions

| Element | Description |
| --- | --- |
| Primary actor | System Administrator |
| Preconditions | Administrator holds user.manage (and role.manage for sensitive roles) |
| Main success flow | 1. Administrator opens Users → New user. 2. Enters username, display name, email; links the staff record. 3. Assigns roles (e.g., Teacher). 4. System validates (no self-assignment, uniqueness), creates the account as Pending, audits, and sends an activation invitation (or shows a temporary password). 5. User activates the account and sets a password. |
| Alternative flows | A1: Create a role by copying a built-in role and adjusting permissions, then assign it. A2: Guardian portal accounts created from guardian records (FR-PRT-001). |
| Exception flows | E1: Username exists — 409. E2: Sensitive role without role.manage — 403. E3: Administrator attempts to assign roles to own account — 403. |
| Postconditions | Account exists with intended roles; audit entries and, for sensitive permissions, Director alert |
| Related requirements | FR-AUTH-004, 007, 013, BR-SEC-003 |

### UC-14 Correct an Examination Result

| Element | Description |
| --- | --- |
| Primary actor | Teacher or Academic Administrator (request); Director (approve) |
| Preconditions | Result batch Submitted or Published; error identified |
| Main success flow | 1. Teacher opens the student’s score and selects Request correction. 2. Enters new value and reason, attaches evidence if available. 3. System records the request and notifies approvers. 4. Director reviews old and new values and the effect on the final grade. 5. Director approves. 6. System updates the score, recalculates, creates a new result version (previous version retained), marks issued report cards for that term as Superseded, audits and notifies the guardian if results were published. |
| Alternative flows | A1: Batch still Submitted (not published) — Academic Administrator may return the batch to Draft instead. |
| Exception flows | E1: Approver is the requester — 403. E2: Rejected — no change; requester notified with note. E3: Closed academic year — correction allowed only with result.correct.closed_year permission. |
| Postconditions | Corrected result published as new version; full history retained |
| Related requirements | FR-EXM-015, FR-EXM-016, FR-DOC-006, BR-GRD-005, BR-GRD-006 |

### UC-15 Reverse an Incorrect Financial Transaction

| Element | Description |
| --- | --- |
| Primary actor | Accountant (request); Director (approve) |
| Preconditions | Payment Posted; error identified (e.g., recorded against the wrong student or wrong amount) |
| Main success flow | 1. Accountant opens the payment and selects Request reversal, entering the reason. 2. System records the request (status Requested) and notifies approvers. 3. Director reviews the payment, allocations and the effect on balances. 4. Director approves. 5. System, in one transaction, cancels the allocations, marks the payment Reversed, restores invoice outstanding amounts and statuses, and audits. 6. Receipt reprints show “CANCELLED”. 7. Accountant records the correct payment if applicable (UC-09). |
| Alternative flows | A1: Payment day already reconciled — reversal appears in the reversal date’s collection summary as a negative line, not by changing the reconciled day. |
| Exception flows | E1: Approver is the requester — 403. E2: Payment already reversed — 409. E3: Allocated credit was already refunded — reversal blocked until the refund situation is resolved (Director guidance). |
| Postconditions | Original payment retained with status Reversed; balances restored; audit trail complete |
| Related requirements | FR-FIN-014, BR-FIN-006, BR-FIN-009, NFR-AVL-003 |

Figure 18. UC-15 Reverse an Incorrect Financial Transaction

# 14. Reporting Specifications

## 14.1 Report Catalogue

All reports display the metadata required by FR-RPT-010, apply record scope, and audit exports (FR-RPT-011). Output formats: S on-screen, P PDF, X Excel.

Table 14.1a — Report summary

| ID | Report | Purpose | Intended Users | Output | Access (permission) |
| --- | --- | --- | --- | --- | --- |
| RPT-01 | Student enrolment report | Enrolment counts and movements | Director, Registrar, Academic Admin | S P X | report.enrolment |
| RPT-02 | Class list | List of students in a class | Teachers (own), Registrar, Academic Admin | S P X | report.classlist (scoped) |
| RPT-03 | Student profile report | Printable full record | Registrar, Director | P | report.studentprofile |
| RPT-04 | Attendance summary | Attendance rates by class or grade | Academic Admin, Director, Teachers (own) | S P X | report.attendance (scoped) |
| RPT-05 | Student attendance history | Detailed attendance for one student | Teachers (own), Registrar, Guardians (portal) | S P | report.attendance (scoped) |
| RPT-06 | Examination results | Results by class subject and term | Academic Admin, Teachers (own) | S P X | report.results (scoped) |
| RPT-07 | Class performance summary | Compare performance across subjects | Academic Admin, Director | S P X | report.performance |
| RPT-08 | Student report card | Official term report | Registrar, Academic Admin; Guardians/Students (published) | P | reportcard.generate |
| RPT-09 | Fee collection summary | Money collected in a period | Accountant, Director | S P X | report.finance |
| RPT-10 | Outstanding fee report | Arrears and ageing | Accountant, Director | S P X | report.finance |
| RPT-11 | Invoice statement | Student account statement | Accountant; Guardians (portal) | S P X | invoice.view (scoped) |
| RPT-12 | Payment receipt | Proof of payment | Accountant; Guardians (portal) | P | payment.view (scoped) |
| RPT-13 | User activity report | Review of user actions | System Admin, Director | S P X | audit.view |

Table 14.1b — Report content specification

| ID | Required Filters | Data Sources | Important Fields | Calculation Rules |
| --- | --- | --- | --- | --- |
| RPT-01 | Academic year; as-of date | enrollments, students, classes, grade_levels | Grade, class, capacity, active count by gender, new, transferred in/out, withdrawn | Active = enrolments with status ACTIVE on as-of date; movements counted by effective date within period |
| RPT-02 | Class; as-of date | enrollments, students, student_guardians | No., student number, name EN/KM, gender, DOB, primary guardian phone (if permitted) | Sorted by configured order (default Latin surname) |
| RPT-03 | Student | students, guardians, enrollments, documents | Profile, guardians, enrolment history, document list | Sensitive fields only with permission |
| RPT-04 | Academic year; date range; class or grade | attendance_sessions, attendance_records, attendance_statuses | Per student: eligible sessions, attended, absent, late, excused, rate %; class totals | Section 14.3 formula |
| RPT-05 | Student; date range | as RPT-04 | Date, session, status, remark, minutes late | — |
| RPT-06 | Term; class (and subject) | student_subject_results (current versions), student_scores | Per student: component %, final %, grade, pass/fail | As calculated (FR-EXM-007) — no recalculation in reporting |
| RPT-07 | Term; class or grade | student_subject_results | Per subject: students assessed, mean %, median %, pass rate, grade distribution | Pass rate = passing students ÷ students with a final result × 100 |
| RPT-08 | Student or class; term; language | results snapshots, attendance, remarks | Subjects, component scores, final %, grade, average, rank (if enabled), attendance summary, remarks, signatures | Uses published snapshot; draft watermark otherwise |
| RPT-09 | Date range; currency | payments, payment_reversals, refunds | Gross collected, reversed, net collected, refunds paid, net cash; by method, by fee category (via allocations), by cashier | Section 14.5 |
| RPT-10 | As-of date; academic year; currency | invoices, invoice_items, adjustments, allocations | Student, class, guardian, amount due, paid, outstanding, oldest due date, days overdue, ageing bucket | Section 14.5; ageing by days past due date |
| RPT-11 | Student; date range | invoices, adjustments, payments, allocations, refunds | Chronological lines with debit, credit, running balance; opening and closing balance | Opening balance = balance at start date; each line updates running balance |
| RPT-12 | Payment | payments, allocations | Receipt number, date, payer, student, amount, method, reference, allocations, remaining balance, cashier | — |
| RPT-13 | Date range; user (optional); action category | audit_logs, users | Timestamp, user, role, action, entity, outcome, IP | Counts by action type; failed logins highlighted |

## 14.2 Common Rules

- Reports read published or posted data unless the report is explicitly a working report (RPT-06 for teachers shows draft scores labelled “Draft”).

- Historical reports use stored snapshots and names in force at the time (Section 10.6).

- Numeric totals in Excel are numeric cells and match on-screen totals.

- Reports containing personal data show “Confidential — for authorised use only” in the footer.

## 14.3 Attendance Rate Definition

Attendance Rate (%) = Number of eligible attended sessions ÷ Number of eligible scheduled sessions × 100

Rules (default configuration — school policy to confirm [Decision required OQ-06]):

| Item | Treatment (default) | Configurable |
| --- | --- | --- |
| Present (P) | Eligible; attended | — |
| Late (L) | Eligible; attended (late count reported separately) | Yes — may be configured as not attended, or as a fraction |
| Absent (A) | Eligible; not attended | — |
| Excused (E) | Not eligible (excluded from numerator and denominator) | Yes — alternative: eligible and not attended |
| Cancelled sessions | Excluded | — |
| Non-school days and holidays | Excluded (no sessions created) | — |
| Days before enrolment start or after enrolment end | Excluded for that student | — |
| Missing attendance (session not recorded) | Excluded from the student’s rate; reported separately as “unrecorded sessions” so gaps are visible | Yes |
| Student record with no status in a submitted session | Treated as unrecorded and flagged | — |

Illustrative worked example. In a 20-day period a student has 20 scheduled daily sessions: 15 Present, 2 Late, 1 Absent, 1 Excused, and 1 session cancelled due to a school event.

- Eligible sessions = 20 − 1 cancelled − 1 excused = 18

- Attended = 15 Present + 2 Late = 17

- Attendance rate = 17 ÷ 18 × 100 = 94.44 % (rounded to two decimals)

If excused absences were configured as eligible but not attended, the rate would be 17 ÷ 19 × 100 = 89.47 %.

Class attendance rate = Σ eligible attended sessions of all students ÷ Σ eligible sessions of all students × 100 (session-weighted, not an average of student percentages).

## 14.4 Dashboard Indicators

| Indicator | Definition and Calculation | Dashboard |
| --- | --- | --- |
| Active students | Count of students with an ACTIVE enrolment in the selected academic year on the as-of date | Director, Registrar |
| New enrolments (period) | Count of enrolments whose start date falls in the period and that are the student’s first enrolment at the school | Director, Registrar |
| Withdrawals (period) | Count of enrolments ended with status WITHDRAWN (or student TRANSFERRED_OUT) with end date in the period | Director, Registrar |
| Class utilisation | Active enrolments ÷ capacity × 100 per class (classes without capacity excluded) | Academic Admin |
| Today’s attendance rate | Class attendance rate (Section 14.3) for today’s submitted sessions | Director, Academic Admin |
| Unrecorded sessions today | Expected sessions for today with no submitted session after the configured cut-off time | Academic Admin |
| Students below attendance threshold | Count of students whose term attendance rate is below the configured threshold (proposed 85 %, policy) | Director, Academic Admin |
| Results submission progress | Submitted (or later) result batches ÷ total result batches for the term × 100 | Academic Admin |
| Term pass rate | Students passing all counted subjects ÷ students with complete published results × 100 (definition of “pass” per policy) | Director |
| Amount invoiced (period) | Σ total_amount of invoices issued in the period (excluding void) + Σ approved debit adjustments − Σ approved credit adjustments dated in the period | Director, Finance |
| Amount collected (period) | Net collected as defined in Section 14.5 | Director, Finance |
| Outstanding balance (as of) | Σ invoice outstanding for issued, non-void invoices as of the date | Director, Finance |
| Overdue amount and count | Outstanding amount and count of invoices past due date (after grace days) | Finance |
| Collection rate (period) | Net collected allocated to invoices due in the period ÷ amount due for invoices due in the period × 100 | Director, Finance |
| Pending approvals | Count of requests (reversals, refunds, adjustments, corrections) awaiting the user’s approval | Director |

Each indicator displays its definition (FR-RPT-006) and the time the data was calculated.

## 14.5 Financial Report Definitions

| Term | Definition |
| --- | --- |
| Amount invoiced | Sum of issued, non-void invoice totals (by issue date) |
| Adjustments | Approved debit (+) and credit (−) adjustments (by approval date) |
| Amount due | Amount invoiced + adjustments |
| Gross collected | Sum of payments with payment date in the period (all statuses at the time of posting) |
| Reversed | Sum of payments reversed, reported in the period in which the reversal was approved (so closed periods are not restated) |
| Net collected | Gross collected − Reversed |
| Refunds paid | Sum of refunds completed in the period |
| Net cash received | Net collected − Refunds paid |
| Outstanding | Amount due − active allocations (as of date), per Section 6.8 |
| Student credit | Unallocated net payments − refunds (Section 6.8) |

Reconciliation check (shown at the bottom of RPT-09 and RPT-10): Opening outstanding + Amount due in period − Allocations in period + Allocations cancelled by reversal in period = Closing outstanding. A non-zero difference is flagged for investigation.

Illustrative example. Invoice INV-2027-000921 total USD 450.00; a credit adjustment of USD 50.00 (sibling discount applied late) is approved → amount due USD 400.00. Payment USD 300.00 is allocated → outstanding USD 100.00. The payment is later reversed → allocations cancelled → outstanding USD 400.00. In the period report, gross collected includes 300.00 on the payment date, and reversed includes 300.00 on the reversal approval date.

# 15. Testing and Quality Assurance

## 15.1 Test Strategy

No testing has been performed. This section defines the planned approach. All test statuses in this document are “Not run”.

| Test Level | Scope | Proposed Tools | Responsibility | Entry / Exit Criteria |
| --- | --- | --- | --- | --- |
| Unit testing | Domain functions and services: grade calculation, attendance rate, balance calculation, allocation, numbering, permission evaluation | pytest; Vitest for frontend utilities | Developers | Exit: NFR-MNT-004 coverage thresholds; 100 % pass |
| API testing | Each endpoint: success, validation (422), authorisation (401/403/404), conflicts (409), idempotency | pytest + HTTPX test client against a test database | Developers, QA | Exit: all endpoint contract tests pass; OpenAPI schema validated |
| Integration testing | Service + database interactions, transactions, locking, outbox processing, file storage, PDF generation | pytest with PostgreSQL in Docker (same major version as production) | Developers | Exit: forced-failure tests show no partial writes |
| Database integrity testing | Constraints, exclusion constraints, triggers, migrations up/down, seed data | pytest; Alembic migration tests on a production-like dataset | Developers, DBA role | Exit: every constraint has a violating test; migrations apply cleanly |
| Frontend component testing | Reusable components, forms, state handling, accessibility attributes | Vitest/Jest + React Testing Library; axe-core | Frontend developers | Exit: components covered; no critical axe violations |
| End-to-end testing | Critical user journeys (UC-01 to UC-15) in a browser | Playwright | QA | Exit: all critical journeys pass on supported browsers |
| Authorisation testing | Role × endpoint × scope matrix; field-level filtering | Generated pytest matrix | QA, Security | Exit: 100 % expected outcomes (NFR-SEC-002) |
| Security testing | OWASP Top 10 categories: injection, XSS, CSRF, access control, authentication, file upload, headers, dependency scanning | OWASP ZAP, Bandit, Semgrep, pip-audit, npm audit, gitleaks; optional external penetration test | Security reviewer | Exit: no unresolved critical/high findings |
| Performance testing | NFR-PERF-001 to 008 under reference conditions | k6 or Locust; synthetic dataset generator | QA, Architect | Exit: proposed targets met or variances accepted by stakeholders |
| Backup restoration testing | Restore database and files to isolated environment; verify integrity and RPO/RTO | Operations scripts | System Administrator | Exit: NFR-BKP-006 to 008 met |
| User acceptance testing | Business scenarios by school staff, using realistic (anonymised or synthetic) data | UAT scripts derived from Section 13 | School users, Project Manager | Exit: all Must requirements accepted; no open severity-1/2 defects; sign-off by Director |

Test data. Production personal data must not be used in development or test environments. Synthetic data generators will create students with Latin and Khmer names, guardians, multi-year enrolments, attendance, scores and financial transactions at the reference scale (A-03). UAT may use anonymised migrated data if approved.

Defect severity. 1 – Critical (data loss, security breach, incorrect financial or published grade values); 2 – High (key function unusable, no workaround); 3 – Medium (workaround exists); 4 – Low (cosmetic).

## 15.2 Detailed Acceptance Tests for Critical Functions

### 15.2.1 Student Registration

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-001 | Register a valid student | Registrar account; accepted application | Convert application; complete required fields; add one primary guardian; save | 201; student status Registered; student number matches configured pattern; application Converted; audit entries for student, guardian and link | FR-STU-003, FR-STU-004 | Not run |
| TST-002 | Primary contact required | As TST-001 | Save with guardian not marked primary contact | 422 BUSINESS_RULE_VIOLATION referencing BR-STU-005; nothing saved | BR-STU-005 | Not run |
| TST-003 | Duplicate warning | Existing student “Sok Dara”, DOB 2014-03-02 | Register a new student with same name and DOB | 409 POSSIBLE_DUPLICATE listing the existing student; resubmission with override reason succeeds and reason is audited | FR-STU-009 | Not run |
| TST-004 | Atomic registration | Database fault injected on guardian link insert | Register student with new guardian | 500 to client; no student, guardian or link rows created; sequence value not consumed visibly (no gap requirement) | NFR-AVL-003 | Not run |
| TST-005 | Student number immutable | Existing student | PATCH student_number | 422; value unchanged | FR-STU-004 | Not run |
| TST-006 | Concurrent unique IDs | 50 parallel registration requests | Execute concurrently | 50 students with 50 distinct student numbers; no constraint errors surfaced to users | FR-STU-004, BR-STU-001 | Not run |
| TST-010 | Latin partial search | Student “Chan Sopheap” | Search soph | Student returned within NFR-PERF-002 | FR-STU-015 | Not run |
| TST-011 | Khmer partial search | Student with Khmer name “សុខ ដារ៉ា” | Search ដារ៉ា | Student returned; Khmer text displayed correctly | FR-STU-015, NFR-CMP-004 | Not run |

### 15.2.2 Enrolment

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-020 | Enrol student | Registered student; class with capacity 40 and 39 active | Enrol | 201; class count 40; student Enrolled | FR-STU-011 | Not run |
| TST-021 | Capacity block | Policy = block; class full | Enrol | 409 CAPACITY_EXCEEDED | FR-ACA-008 | Not run |
| TST-022 | Capacity override | Policy = warn; user with enrollment.override_capacity | Enrol with reason | 201; reason stored and audited | FR-ACA-008 | Not run |
| TST-023 | One active enrolment per year | Student active in Grade 7-A | Enrol in Grade 7-B same year | 409; user directed to transfer | BR-STU-004 | Not run |
| TST-024 | Transfer preserves history | Student with attendance and scores in 7-A | Transfer to 7-B effective 2027-02-01 | Old enrolment Transferred with end date 2027-01-31; new Active; prior attendance and scores still linked to 7-A records | FR-STU-012, BR-STU-006 | Not run |
| TST-025 | Concurrent capacity | Policy block; 1 seat left; 5 simultaneous enrolments | Execute concurrently | Exactly 1 succeeds; 4 receive 409 | FR-ACA-008, NFR-INT-003 | Not run |

### 15.2.3 Timetable

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-030 | Conflict detection | Teacher T1 scheduled Monday period 2 in 7-A | Schedule T1 Monday period 2 in 8-B; schedule room R1 twice; schedule 7-A twice | Each save rejected with 409 TIMETABLE_CONFLICT naming the conflicting entry | FR-TTB-004, BR-TTB-001 | Not run |

### 15.2.4 Attendance

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-040 | Attendance rate calculation | Student data per Section 14.3 example | Run attendance summary | Rate 94.44 %; with excused configured as eligible: 89.47 % | FR-ATT-008, RPT-04 | Not run |
| TST-041 | Only enrolled students | Student withdrawn on 2027-01-10 | Open attendance for 2027-01-11 | Student not listed; API rejects a record for that student with 422 | BR-ATT-005 | Not run |
| TST-042 | Lock after edit window | Window = end of next school day | Edit session two school days later | 422 ATTENDANCE_LOCKED | FR-ATT-006 | Not run |
| TST-043 | Correction approval | Locked record Absent | Teacher requests Excused; Academic Admin approves | Record Excused; original value in history; rate recalculated; audit entries for request and approval | FR-ATT-007 | Not run |
| TST-044 | No duplicate session | Session exists for class/date | Submit again (network retry) | Same session updated; one session row | BR-ATT-002 | Not run |

### 15.2.5 Grade Calculation and Publication

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-050 | Score range | Assessment max 100 | Enter 101; enter −1; enter 99.5 | 101 and −1 rejected with field errors; 99.5 accepted | FR-EXM-006, BR-GRD-002 | Not run |
| TST-051 | Weighted calculation | Components and scores from Section 6.7 example; illustrative scale | Preview results | Coursework 80.00 %, Midterm 70.00 %, Final 75.00 %, result 74.50 %, grade B, Pass; identical values on screen, PDF and Excel | FR-EXM-007, NFR-INT-008 | Not run |
| TST-052 | Weights must total 100 % | Components 20/30/40 | Submit batch | 422 WEIGHTS_INVALID | FR-EXM-004 | Not run |
| TST-053 | Unpublished results hidden | Batch Approved, not published | Guardian requests results and report card | Results absent; report card endpoint 404; after publication, visible | FR-EXM-012, FR-PRT-006 | Not run |
| TST-054 | History unchanged by scale change | Published results using scale v1 | Activate scale v2 with different boundaries | Published results and transcripts still show v1 grades | FR-EXM-015 | Not run |
| TST-055 | Grade correction versioning | Published result 74.50 % | Request Final 75→85; Director approves | New version 79.50 % (grade B); version 1 retained; issued report card Superseded; audit entries; guardian notified | FR-EXM-016 | Not run |
| TST-056 | Segregation of duties | Academic Admin entered scores for a batch | Same user attempts approval | 403 SELF_APPROVAL_NOT_ALLOWED | BR-GRD-006 | Not run |
| TST-057 | Exempt handling | Quiz 2 marked EXC | Preview | Coursework = 80.00 % computed from Quiz 1 only | FR-EXM-006, FR-EXM-007 | Not run |

### 15.2.6 Invoice Generation

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-060 | Bulk generation without duplicates | Grade 7 with 120 students; 10 already invoiced for Term 1 tuition | Run preview then commit | Preview: 110 to create, 10 skipped; commit creates 110 Draft invoices; rerun creates 0 | FR-FIN-006, BR-FIN-002 | Not run |
| TST-061 | Issue and numbering | 3 Draft invoices | Issue concurrently | 3 unique sequential numbers; invoices read-only; visible in portal | FR-FIN-007, FR-FIN-008 | Not run |
| TST-069 | Concession applied | Student with 10 % sibling discount on tuition 450.00 | Generate invoice | Item concession 45.00; total 405.00 | FR-FIN-005, FR-FIN-006 | Not run |

### 15.2.7 Payment Recording and Reversal

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-062 | Idempotent payment | Outstanding invoice 250.00 | POST payment twice with same Idempotency-Key | One payment; second response identical to first | FR-FIN-012, BR-FIN-007 | Not run |
| TST-063 | Auto-allocation and credit | Invoices A (due Jan, 250.00) and B (due Feb, 250.00) | Pay 600.00 auto-allocate | A 250 Paid; B 250 Paid; credit 100.00 | FR-FIN-010, FR-FIN-011 | Not run |
| TST-064 | Reversal | Payment 300 allocated 250 to A and 50 to B | Request reversal; Director approves | Payment Reversed; allocations Cancelled; A outstanding 250, B outstanding back to previous value; all in one transaction; receipt reprint shows CANCELLED | FR-FIN-014, BR-FIN-006 | Not run |
| TST-065 | Self-approval blocked | Accountant requested reversal | Same accountant approves | 403 | BR-FIN-009 | Not run |
| TST-066 | Statement reconciles | Mixed invoices, adjustments, payments, reversal, refund | Generate statement | Closing running balance equals computed outstanding minus credit | FR-FIN-018, BR-FIN-011 | Not run |
| TST-067 | Refund limit | Credit 100.00 | Request refund 150.00 | 422; refund 100.00 succeeds after approval | BR-FIN-008 | Not run |
| TST-068 | Concurrent payments | Invoice outstanding 200.00 | Two simultaneous payments of 200.00 with manual allocation to the invoice | One allocation succeeds; the other returns 422 or allocates to credit per user choice; no over-allocation | NFR-INT-003, BR-FIN-004 | Not run |
| TST-070 | Duplicate reference warning | Payment with bank reference TRX-1 exists | Record new payment with same method and reference | 409 POSSIBLE_DUPLICATE; succeeds only with confirmation reason (audited) | FR-FIN-012 | Not run |

### 15.2.8 Role-Based Access

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-080 | Teacher limited to assigned classes | Teacher assigned to 7-A Math only | GET student in 8-B; GET 7-A list | 404 for 8-B student; 7-A list returned | FR-AUTH-006 | Not run |
| TST-081 | Teacher cannot see finance | Teacher | GET /invoices | 403 | FR-AUTH-005 | Not run |
| TST-082 | Guardian limited to linked children | Guardian linked to student S1 | GET S2 results | 404 | FR-AUTH-006, BR-SEC-002 | Not run |
| TST-083 | Student self scope | Student S1 | GET S2 attendance | 404 | FR-AUTH-006 | Not run |
| TST-084 | System Administrator without operational roles | SYSADMIN only | GET results; POST payment | 403 for both | Section 5.3.1 | Not run |
| TST-085 | Immediate revocation | Guardian logged in viewing S1 | Registrar clears portal flag | Next request for S1 returns 404 without re-login | FR-PRT-010 | Not run |
| TST-086 | No self-elevation | SYSADMIN | Assign role.manage-holding role to self | 403; audit entry with outcome DENIED | BR-SEC-003 | Not run |
| TST-087 | Every endpoint has a permission | Application route table | Automated scan | Test fails if any non-public route lacks a permission mapping | FR-AUTH-005 | Not run |
| TST-088 | Field-level filtering | Teacher in scope | GET student with medical notes | Response omits sensitive fields | Section 5.5 | Not run |

### 15.2.9 Reports, Audit and Recovery

| Test ID | Scenario | Preconditions / Data | Steps | Expected Result | Related | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TST-090 | Report equals source calculation | Attendance data of TST-040 | Run RPT-04 PDF and Excel | Values identical to API calculation | RPT-04, NFR-INT-008 | Not run |
| TST-091 | Khmer PDF rendering | Validation word list including subscript consonants (e.g., ស្រី, ក្រុម, ព្រះ) | Generate report card in Khmer | Rendering matches approved reference images; text extractable | FR-DOC-009, NFR-CMP-005 | Not run |
| TST-092 | Dashboard totals | Financial dataset for a month | Compare finance dashboard with RPT-09 and RPT-10 | Totals identical | FR-RPT-008 | Not run |
| TST-093 | Export audit | Registrar | Export class list to Excel | Audit entry with report, filters, row count | FR-RPT-011 | Not run |
| TST-094 | Report metadata | Any report | Export PDF | Report name, filters, user, timestamp and page numbers present | FR-RPT-010 | Not run |
| TST-095 | Audit immutability | Application database role | Execute UPDATE/DELETE on audit_logs | Permission denied | FR-AUD-003 | Not run |
| TST-096 | Audit completeness | Perform each event type in Section 6.14 | Query audit log | One entry per event with all required fields | FR-AUD-001, FR-AUD-002 | Not run |
| TST-097 | Backup restoration | Latest backup and WAL archive | Restore to isolated environment; run integrity checks; start application | Restored within proposed RTO; data loss within proposed RPO; reconciliation job reports no discrepancies | NFR-BKP-006 to 008 | Not run |

## 15.3 Requirements Traceability Matrix

The matrix links every functional requirement to at least one test case. Test cases TST-001 to TST-097 are specified in Section 15.2; test cases numbered TST-101 and above are planned functional tests to be detailed in the test plan using the requirement’s acceptance criteria. All statuses are “Not run”.

Table 15.3a — Functional requirements traceability

| Requirement ID | Module | Test Case ID(s) | Expected Result | Test Status |
| --- | --- | --- | --- | --- |
| FR-AUTH-001 | Authentication and Authorization | TST-101 | User is signed in and redirected to the dashboard for their role(s). | Not run |
| FR-AUTH-002 | Authentication and Authorization | TST-102 | Session and refresh token are revoked; the user is returned to the login page. | Not run |
| FR-AUTH-003 | Authentication and Authorization | TST-103 | User sets a new password; all existing sessions of that user are revoked. | Not run |
| FR-AUTH-004 | Authentication and Authorization | TST-104 | Account status changes to Pending, Active or Inactive; inactive accounts cannot sign in and their sessions are revoked immediately. | Not run |
| FR-AUTH-005 | Authentication and Authorization | TST-081, TST-087 | Unauthorised requests are rejected with HTTP 403 and no data disclosure. | Not run |
| FR-AUTH-006 | Authentication and Authorization | TST-080, TST-082, TST-083 | Only in-scope records are returned or modified; out-of-scope record requests return HTTP 404 to avoid disclosing existence. | Not run |
| FR-AUTH-007 | Authentication and Authorization | TST-105 | Role definitions and assignments are updated and effective from the next request. | Not run |
| FR-AUTH-008 | Authentication and Authorization | TST-106 | Sessions expire as configured and can be revoked. | Not run |
| FR-AUTH-009 | Authentication and Authorization | TST-107 | Brute-force attempts are slowed or blocked. | Not run |
| FR-AUTH-010 | Authentication and Authorization | TST-108 | Weak passwords are rejected with a clear message. | Not run |
| FR-AUTH-011 | Authentication and Authorization | TST-109 | Privileged users complete a second factor at login. | Not run |
| FR-AUTH-012 | Authentication and Authorization | TST-110 | Authentication events are available in the audit log and user activity report. | Not run |
| FR-AUTH-013 | Authentication and Authorization | TST-111 | User sets a compliant password; the flag is cleared. | Not run |
| FR-STU-001 | Student Admission and Registration | TST-112 | Application saved with status Draft or Submitted and an application number. | Not run |
| FR-STU-002 | Student Admission and Registration | TST-113 | Application status updated; applicant optionally notified. | Not run |
| FR-STU-003 | Student Admission and Registration | TST-001 | Student record created with status Registered and a unique student ID. | Not run |
| FR-STU-004 | Student Admission and Registration | TST-001, TST-005, TST-006 | Each student receives one ID that is never reused, even after withdrawal. | Not run |
| FR-STU-005 | Student Admission and Registration | TST-114 | Profile updated with change history. | Not run |
| FR-STU-006 | Student Admission and Registration | TST-115 | File stored in file storage; metadata recorded in stored_files and student_documents. | Not run |
| FR-STU-007 | Student Admission and Registration | TST-116 | Guardian created or updated. | Not run |
| FR-STU-008 | Student Admission and Registration | TST-117 | Relationship created, updated or ended. | Not run |
| FR-STU-009 | Student Admission and Registration | TST-003 | User sees potential matches and either links to an existing record or confirms a new one with a reason. | Not run |
| FR-STU-010 | Student Admission and Registration | TST-118 | Complete, chronological enrolment history shown. | Not run |
| FR-STU-011 | Student Admission and Registration | TST-020 | Enrolment created with status Active; student status becomes Enrolled. | Not run |
| FR-STU-012 | Student Admission and Registration | TST-024 | Previous enrolment status Transferred with end date; new enrolment Active. | Not run |
| FR-STU-013 | Student Admission and Registration | TST-119 | Enrolment ended; student status Withdrawn or Transferred Out; portal access for the student account disabled according to policy. | Not run |
| FR-STU-014 | Student Admission and Registration | TST-120 | Enrolment status Completed; student status Graduated with graduation date. | Not run |
| FR-STU-015 | Student Admission and Registration | TST-010, TST-011 | Matching, in-scope students are listed. | Not run |
| FR-STU-016 | Student Admission and Registration | TST-121 | New enrolments created in the next year; previous enrolments marked Completed. | Not run |
| FR-STU-017 | Student Admission and Registration | TST-122 | Valid rows imported; invalid rows reported with reasons. | Not run |
| FR-ACA-001 | Academic Structure | TST-123 | Academic year created or updated. | Not run |
| FR-ACA-002 | Academic Structure | TST-124 | Terms defined for the year. | Not run |
| FR-ACA-003 | Academic Structure | TST-125 | Grade levels available for classes, subjects and fee structures. | Not run |
| FR-ACA-004 | Academic Structure | TST-126 | Class available for enrolment. | Not run |
| FR-ACA-005 | Academic Structure | TST-127 | Subjects available for assignment. | Not run |
| FR-ACA-006 | Academic Structure | TST-128 | Class subjects defined; teachers can be assigned (FR-STF-005). | Not run |
| FR-ACA-007 | Academic Structure | TST-129 | Calendar available to attendance, timetable and portals. | Not run |
| FR-ACA-008 | Academic Structure | TST-021, TST-022, TST-025 | Over-capacity enrolments are blocked or recorded with an override reason. | Not run |
| FR-ACA-009 | Academic Structure | TST-130 | Configuration applies to the selected academic year. | Not run |
| FR-ACA-010 | Academic Structure | TST-131 | Historical data unchanged by subsequent configuration changes. | Not run |
| FR-ACA-011 | Academic Structure | TST-132 | Draft structure created. | Not run |
| FR-STF-001 | Teacher and Staff Management | TST-133 | Staff record created or updated. | Not run |
| FR-STF-002 | Teacher and Staff Management | TST-134 | Employment information available for assignments and reports. | Not run |
| FR-STF-003 | Teacher and Staff Management | TST-135 | Status updated; history retained. | Not run |
| FR-STF-004 | Teacher and Staff Management | TST-136 | User’s self scope and teacher scope resolved through the staff record. | Not run |
| FR-STF-005 | Teacher and Staff Management | TST-137 | Assignment created; teacher gains ASSIGNED_CLASSES scope for that class subject. | Not run |
| FR-STF-006 | Teacher and Staff Management | TST-138 | Homeroom teacher recorded. | Not run |
| FR-STF-007 | Teacher and Staff Management | TST-139 | Assignment history listed. | Not run |
| FR-STF-008 | Teacher and Staff Management | TST-140 | Documents stored and accessible only to HR and DIRECTOR by default. | Not run |
| FR-STF-009 | Teacher and Staff Management | TST-141 | Leave request recorded with status. | Not run |
| FR-STF-010 | Teacher and Staff Management | TST-142 | Staff attendance recorded. | Not run |
| FR-TTB-001 | Timetable Management | TST-143 | Time slots available for timetable entries. | Not run |
| FR-TTB-002 | Timetable Management | TST-144 | Rooms available for timetable entries. | Not run |
| FR-TTB-003 | Timetable Management | TST-145 | Entry saved in a draft timetable version. | Not run |
| FR-TTB-004 | Timetable Management | TST-030 | Conflicts are blocked with a message identifying the conflicting entry. | Not run |
| FR-TTB-005 | Timetable Management | TST-146 | Version published; previous version end-dated. | Not run |
| FR-TTB-006 | Timetable Management | TST-147 | Change effective from the specified date; notifications sent. | Not run |
| FR-TTB-007 | Timetable Management | TST-148 | Timetable displayed in a weekly grid and list view on mobile. | Not run |
| FR-TTB-008 | Timetable Management | TST-149 | Attendance sessions available to teachers for each lesson. | Not run |
| FR-TTB-009 | Timetable Management | TST-150 | File generated. | Not run |
| FR-ATT-001 | Attendance Management | TST-151 | Policy stored and applied to attendance entry and calculations. | Not run |
| FR-ATT-002 | Attendance Management | TST-152 | Attendance session saved with one record per enrolled student. | Not run |
| FR-ATT-003 | Attendance Management | TST-153 | Session saved. | Not run |
| FR-ATT-004 | Attendance Management | TST-154 | Statuses available for entry and calculation. | Not run |
| FR-ATT-005 | Attendance Management | TST-155 | All students set to Present, exceptions edited. | Not run |
| FR-ATT-006 | Attendance Management | TST-042 | Locked sessions can only be changed through a correction (FR-ATT-007). | Not run |
| FR-ATT-007 | Attendance Management | TST-043 | Record updated; original value retained in history. | Not run |
| FR-ATT-008 | Attendance Management | TST-040 | Rates displayed in profiles, dashboards and reports. | Not run |
| FR-ATT-009 | Attendance Management | TST-156 | History displayed. | Not run |
| FR-ATT-010 | Attendance Management | TST-157 | Notifications created (FR-NOT-004). | Not run |
| FR-ATT-011 | Attendance Management | TST-158 | Outstanding sessions listed; reminders sent. | Not run |
| FR-ATT-012 | Attendance Management | TST-159 | Document linked to the attendance record. | Not run |
| FR-ATT-013 | Attendance Management | TST-160 | Audit entries available. | Not run |
| FR-EXM-001 | Examination and Grade Management | TST-161 | Scale available for result calculation. | Not run |
| FR-EXM-002 | Examination and Grade Management | TST-162 | Component structure available for assessments. | Not run |
| FR-EXM-003 | Examination and Grade Management | TST-163 | Assessment available for score entry. | Not run |
| FR-EXM-004 | Examination and Grade Management | TST-052 | Invalid structures are reported and block submission. | Not run |
| FR-EXM-005 | Examination and Grade Management | TST-164 | Scores saved as Draft. | Not run |
| FR-EXM-006 | Examination and Grade Management | TST-050, TST-057 | Only valid scores are stored. | Not run |
| FR-EXM-007 | Examination and Grade Management | TST-051, TST-057 | Calculated results stored with the rule versions used. | Not run |
| FR-EXM-008 | Examination and Grade Management | TST-165 | Rounding applied consistently in screens and documents. | Not run |
| FR-EXM-009 | Examination and Grade Management | TST-166 | Averages (and ranks if enabled) available for report cards. | Not run |
| FR-EXM-010 | Examination and Grade Management | TST-167 | Status Submitted; scores locked for the teacher. | Not run |
| FR-EXM-011 | Examination and Grade Management | TST-168 | Status Reviewed or Approved. | Not run |
| FR-EXM-012 | Examination and Grade Management | TST-053 | Status Published; snapshot of results stored; notifications sent. | Not run |
| FR-EXM-013 | Examination and Grade Management | TST-169 | PDF generated. | Not run |
| FR-EXM-014 | Examination and Grade Management | TST-170 | Transcript PDF issued and registered (FR-DOC-006). | Not run |
| FR-EXM-015 | Examination and Grade Management | TST-054 | Snapshot retained for the retention period. | Not run |
| FR-EXM-016 | Examination and Grade Management | TST-055 | Corrected result version published; affected users notified. | Not run |
| FR-EXM-017 | Examination and Grade Management | TST-171 | Proposed decisions available for confirmation (FR-STU-016). | Not run |
| FR-EXM-018 | Examination and Grade Management | TST-172 | Valid scores imported; errors reported. | Not run |
| FR-FIN-001 | Fee and Payment Management | TST-173 | Categories available for fee items. | Not run |
| FR-FIN-002 | Fee and Payment Management | TST-174 | Fee structure Active after approval (if configured). | Not run |
| FR-FIN-003 | Fee and Payment Management | TST-175 | Charge available for invoicing. | Not run |
| FR-FIN-004 | Fee and Payment Management | TST-176 | Concession types available. | Not run |
| FR-FIN-005 | Fee and Payment Management | TST-069 | Approved concession applied to subsequently generated invoices. | Not run |
| FR-FIN-006 | Fee and Payment Management | TST-060, TST-069 | Draft invoices created with items; bulk run summary displayed. | Not run |
| FR-FIN-007 | Fee and Payment Management | TST-061 | Status updated according to rules. | Not run |
| FR-FIN-008 | Fee and Payment Management | TST-061 | Unique number assigned. | Not run |
| FR-FIN-009 | Fee and Payment Management | TST-177 | Payment Posted; allocation performed (FR-FIN-010); receipt issued (FR-FIN-013). | Not run |
| FR-FIN-010 | Fee and Payment Management | TST-063 | Allocations recorded; invoice statuses updated. | Not run |
| FR-FIN-011 | Fee and Payment Management | TST-063 | Invoice Partially Paid or credit available. | Not run |
| FR-FIN-012 | Fee and Payment Management | TST-062, TST-070 | Duplicate submissions return the original result; suspected duplicates require explicit confirmation. | Not run |
| FR-FIN-013 | Fee and Payment Management | TST-178 | Receipt available; reprints marked “COPY”. | Not run |
| FR-FIN-014 | Fee and Payment Management | TST-064 | Payment Reversed; balances restored; audit entries created. | Not run |
| FR-FIN-015 | Fee and Payment Management | TST-179 | Refund Completed; student credit reduced. | Not run |
| FR-FIN-016 | Fee and Payment Management | TST-180 | Invoice amount due updated after approval. | Not run |
| FR-FIN-017 | Fee and Payment Management | TST-181 | Invoice Void; excluded from balances. | Not run |
| FR-FIN-018 | Fee and Payment Management | TST-066 | Balances and statement displayed or exported. | Not run |
| FR-FIN-019 | Fee and Payment Management | TST-182 | Overdue list and reminders generated. | Not run |
| FR-FIN-020 | Fee and Payment Management | TST-183 | Summary produced; reconciliation recorded. | Not run |
| FR-FIN-021 | Fee and Payment Management | TST-184 | Export file generated. | Not run |
| FR-FIN-022 | Fee and Payment Management | TST-185 | Amounts displayed with correct currency and precision. | Not run |
| FR-PRT-001 | Parent and Student Portals | TST-186 | Account Pending until activated. | Not run |
| FR-PRT-002 | Parent and Student Portals | TST-187 | Summary displayed. | Not run |
| FR-PRT-003 | Parent and Student Portals | TST-188 | Profile displayed. | Not run |
| FR-PRT-004 | Parent and Student Portals | TST-189 | Timetable displayed. | Not run |
| FR-PRT-005 | Parent and Student Portals | TST-190 | Attendance displayed. | Not run |
| FR-PRT-006 | Parent and Student Portals | TST-053 | Results displayed. | Not run |
| FR-PRT-007 | Parent and Student Portals | TST-191 | Financial information displayed. | Not run |
| FR-PRT-008 | Parent and Student Portals | TST-192 | Announcements listed. | Not run |
| FR-PRT-009 | Parent and Student Portals | TST-193 | Preferences saved. | Not run |
| FR-PRT-010 | Parent and Student Portals | TST-085 | Subsequent requests for that student return 404. | Not run |
| FR-NOT-001 | Notifications and Announcements | TST-194 | Announcement saved as Draft or Published. | Not run |
| FR-NOT-002 | Notifications and Announcements | TST-195 | Published and expired at configured times. | Not run |
| FR-NOT-003 | Notifications and Announcements | TST-196 | Notification visible to the recipient. | Not run |
| FR-NOT-004 | Notifications and Announcements | TST-197 | Notifications queued for recipients. | Not run |
| FR-NOT-005 | Notifications and Announcements | TST-198 | Templates used for rendering. | Not run |
| FR-NOT-006 | Notifications and Announcements | TST-199 | Emails sent with delivery status recorded. | Not run |
| FR-NOT-007 | Notifications and Announcements | TST-200 | Messages sent; delivery status recorded where the provider supports it. | Not run |
| FR-NOT-008 | Notifications and Announcements | TST-201 | Preferences applied when sending. | Not run |
| FR-NOT-009 | Notifications and Announcements | TST-202 | Status visible; failures retried or reported. | Not run |
| FR-NOT-010 | Notifications and Announcements | TST-203 | Read statistics displayed. | Not run |
| FR-RPT-001 | Reports and Dashboards | TST-204 | Permitted reports listed. | Not run |
| FR-RPT-002 | Reports and Dashboards | TST-205 | Results displayed. | Not run |
| FR-RPT-003 | Reports and Dashboards | TST-206 | PDF downloaded. | Not run |
| FR-RPT-004 | Reports and Dashboards | TST-207 | Workbook downloaded. | Not run |
| FR-RPT-005 | Reports and Dashboards | TST-208 | File available for download for a limited period. | Not run |
| FR-RPT-006 | Reports and Dashboards | TST-209 | Indicators displayed for the selected academic year and term. | Not run |
| FR-RPT-007 | Reports and Dashboards | TST-210 | Dashboard displayed. | Not run |
| FR-RPT-008 | Reports and Dashboards | TST-092 | Dashboard displayed. | Not run |
| FR-RPT-009 | Reports and Dashboards | TST-211 | Dashboard displayed. | Not run |
| FR-RPT-010 | Reports and Dashboards | TST-094 | Metadata printed. | Not run |
| FR-RPT-011 | Reports and Dashboards | TST-093 | Audit entry created. | Not run |
| FR-DOC-001 | Document and Certificate Management | TST-212 | Document stored and listed in the profile. | Not run |
| FR-DOC-002 | Document and Certificate Management | TST-213 | Template version active. | Not run |
| FR-DOC-003 | Document and Certificate Management | TST-214 | Certificate PDF issued. | Not run |
| FR-DOC-004 | Document and Certificate Management | TST-215 | Transcript PDF issued. | Not run |
| FR-DOC-005 | Document and Certificate Management | TST-216 | Certificate PDF issued. | Not run |
| FR-DOC-006 | Document and Certificate Management | TST-217 | Register entry created. | Not run |
| FR-DOC-007 | Document and Certificate Management | TST-218 | Unauthorised access denied. | Not run |
| FR-DOC-008 | Document and Certificate Management | TST-219 | New version stored; previous versions accessible to authorised users. | Not run |
| FR-DOC-009 | Document and Certificate Management | TST-091 | Khmer text renders correctly in all generated PDFs. | Not run |
| FR-CFG-001 | System Configuration | TST-220 | Profile used in documents and the interface. | Not run |
| FR-CFG-002 | System Configuration | TST-221 | Settings applied for that year. | Not run |
| FR-CFG-003 | System Configuration | TST-222 | Settings applied. | Not run |
| FR-CFG-004 | System Configuration | TST-223 | Rules versioned and applied. | Not run |
| FR-CFG-005 | System Configuration | TST-224 | Rules applied. | Not run |
| FR-CFG-006 | System Configuration | TST-225 | Numbers generated accordingly. | Not run |
| FR-CFG-007 | System Configuration | TST-226 | Interface and documents use configured languages. | Not run |
| FR-CFG-008 | System Configuration | TST-227 | Notification behaviour configured. | Not run |
| FR-CFG-009 | System Configuration | TST-228 | Permissions configured. | Not run |
| FR-CFG-010 | System Configuration | TST-229 | Preferences applied. | Not run |
| FR-CFG-011 | System Configuration | TST-230 | History of configuration available. | Not run |
| FR-AUD-001 | Audit Logs | TST-096 | Audit entry exists whenever the business change is committed. | Not run |
| FR-AUD-002 | Audit Logs | TST-096 | Complete audit entries. | Not run |
| FR-AUD-003 | Audit Logs | TST-095 | Audit entries cannot be altered through the application. | Not run |
| FR-AUD-004 | Audit Logs | TST-231 | Matching entries listed. | Not run |
| FR-AUD-005 | Audit Logs | TST-232 | Entries retained or archived per policy. | Not run |
| FR-AUD-006 | Audit Logs | TST-233 | File generated; export audited. | Not run |
| FR-AUD-007 | Audit Logs | TST-234 | In-app (and optional email) alerts sent. | Not run |
| FR-AUD-008 | Audit Logs | TST-235 | Timeline displayed. | Not run |
| FR-FUT-001 | Optional Future Modules | TST-236 | Library loans managed. | Not run |
| FR-FUT-002 | Optional Future Modules | TST-237 | Assets tracked. | Not run |
| FR-FUT-003 | Optional Future Modules | TST-238 | Leave and payroll processed. | Not run |
| FR-FUT-004 | Optional Future Modules | TST-239 | Analytical dashboards. | Not run |
| FR-FUT-005 | Optional Future Modules | TST-240 | Integrated services. | Not run |
| FR-FUT-006 | Optional Future Modules | TST-241 | Several schools served. | Not run |

Table 15.3b — Non-functional requirements traceability

| Requirement ID | Category | Test Case ID(s) | Expected Result | Test Status |
| --- | --- | --- | --- | --- |
| NFR-PERF-001 | Performance | TST-301 | p95 ≤ 500 ms; error rate < 1 % | Not run |
| NFR-PERF-002 | Performance | TST-302 | p95 ≤ 1.0 s | Not run |
| NFR-PERF-003 | Performance | TST-303 | p95 ≤ 2.0 s | Not run |
| NFR-PERF-004 | Performance | TST-304 | p95 ≤ 5.0 s | Not run |
| NFR-PERF-005 | Performance | TST-305 | ≤ 120 s per class of 40 | Not run |
| NFR-PERF-006 | Performance | TST-306 | All targets met at 200 users | Not run |
| NFR-PERF-007 | Performance | TST-307 | No standard-request query > 200 ms; slow-query logging active | Not run |
| NFR-PERF-008 | Performance | TST-308 | Requests for more than 100 items are capped | Not run |
| NFR-SEC-001 | Security | TST-309 | All authentication tests pass; MFA enforceable | Not run |
| NFR-SEC-002 | Security | TST-310 | 100 % of matrix cases return expected 200/403/404 | Not run |
| NFR-SEC-003 | Security | TST-311 | No reversible password storage | Not run |
| NFR-SEC-004 | Security | TST-312 | Flags present; revoked tokens rejected | Not run |
| NFR-SEC-005 | Security | TST-313 | No TLS < 1.2; HSTS present | Not run |
| NFR-SEC-006 | Security | TST-314 | Invalid input returns 422 with field errors | Not run |
| NFR-SEC-007 | Security | TST-315 | No SQL injection findings | Not run |
| NFR-SEC-008 | Security | TST-316 | No high or medium XSS findings | Not run |
| NFR-SEC-009 | Security | TST-317 | Excess requests receive HTTP 429 | Not run |
| NFR-SEC-010 | Security | TST-318 | No secrets in repository history | Not run |
| NFR-SEC-011 | Security | TST-319 | Cross-origin state-changing requests rejected | Not run |
| NFR-SEC-012 | Security | TST-320 | Disallowed files rejected | Not run |
| NFR-SEC-013 | Security | TST-321 | No sensitive values in logs | Not run |
| NFR-SEC-014 | Security | TST-322 | Encryption at rest enabled for database volume and backups | Not run |
| NFR-SEC-015 | Security | TST-323 | No unresolved critical vulnerabilities at release | Not run |
| NFR-SEC-016 | Security | TST-324 | Headers present | Not run |
| NFR-SEC-017 | Security | TST-325 | No unresolved critical or high findings | Not run |
| NFR-AVL-001 | Availability and Reliability | TST-326 | ≥ 99.5 % per calendar month | Not run |
| NFR-AVL-002 | Availability and Reliability | TST-327 | No raw stack traces shown to users; reference ID present | Not run |
| NFR-AVL-003 | Availability and Reliability | TST-004 | No partial records after failure | Not run |
| NFR-AVL-004 | Availability and Reliability | TST-328 | Repeated requests produce one effect | Not run |
| NFR-AVL-005 | Availability and Reliability | TST-329 | Service healthy ≤ 5 min; no orphaned running jobs | Not run |
| NFR-AVL-006 | Availability and Reliability | TST-330 | Procedure documented and followed | Not run |
| NFR-SCL-001 | Scalability | TST-331 | NFR-PERF targets met | Not run |
| NFR-SCL-002 | Scalability | TST-332 | Requests succeed across instances; no session affinity required | Not run |
| NFR-SCL-003 | Scalability | TST-333 | Partition keys available on tables | Not run |
| NFR-SCL-004 | Scalability | TST-334 | Alerts configured and tested | Not run |
| NFR-USA-001 | Usability | TST-335 | No navigation inconsistencies of severity “major” in UAT | Not run |
| NFR-USA-002 | Usability | TST-336 | All key tasks completed on mobile and desktop | Not run |
| NFR-USA-003 | Usability | TST-337 | All form errors meet the criteria | Not run |
| NFR-USA-004 | Usability | TST-338 | Implemented on all list screens | Not run |
| NFR-USA-005 | Usability | TST-339 | Median time within target | Not run |
| NFR-USA-006 | Usability | TST-340 | Dashboards available for all roles | Not run |
| NFR-USA-007 | Usability | TST-341 | All such actions use confirmation dialogs | Not run |
| NFR-MNT-001 | Maintainability | TST-342 | Structure conforms to Section 9.3 | Not run |
| NFR-MNT-002 | Maintainability | TST-343 | Zero lint errors on main branch | Not run |
| NFR-MNT-003 | Maintainability | TST-344 | Zero type errors | Not run |
| NFR-MNT-004 | Maintainability | TST-345 | Thresholds met | Not run |
| NFR-MNT-005 | Maintainability | TST-346 | No manual schema changes in production | Not run |
| NFR-MNT-006 | Maintainability | TST-347 | All endpoints documented | Not run |
| NFR-MNT-007 | Maintainability | TST-348 | Logs conform to format | Not run |
| NFR-MNT-008 | Maintainability | TST-349 | Documents present and current at each release | Not run |
| NFR-INT-001 | Data Integrity | TST-350 | Constraints present | Not run |
| NFR-INT-002 | Data Integrity | TST-351 | No relationship without a foreign key, except documented polymorphic audit references | Not run |
| NFR-INT-003 | Data Integrity | TST-025, TST-068 | No lost updates or over-allocation under concurrent load | Not run |
| NFR-INT-004 | Data Integrity | TST-352 | Structural rules present as constraints | Not run |
| NFR-INT-005 | Data Integrity | TST-353 | Original values retrievable | Not run |
| NFR-INT-006 | Data Integrity | TST-354 | Applicable tables have status or deleted_at fields | Not run |
| NFR-INT-007 | Data Integrity | TST-355 | Discrepancies detected and alerted | Not run |
| NFR-INT-008 | Data Integrity | TST-051, TST-090 | Identical values | Not run |
| NFR-BKP-001 | Backup and Disaster Recovery | TST-356 | Daily backup success recorded; WAL archive continuous (if enabled) | Not run |
| NFR-BKP-002 | Backup and Disaster Recovery | TST-357 | File backup success recorded | Not run |
| NFR-BKP-003 | Backup and Disaster Recovery | TST-358 | Retention schedule met | Not run |
| NFR-BKP-004 | Backup and Disaster Recovery | TST-359 | Encryption enabled | Not run |
| NFR-BKP-005 | Backup and Disaster Recovery | TST-360 | Independent copy exists | Not run |
| NFR-BKP-006 | Backup and Disaster Recovery | TST-097 | Data loss within RPO | Not run |
| NFR-BKP-007 | Backup and Disaster Recovery | TST-097 | Service restored within RTO | Not run |
| NFR-BKP-008 | Backup and Disaster Recovery | TST-097 | Quarterly test passed and recorded | Not run |
| NFR-CMP-001 | Compatibility | TST-361 | Key workflows pass on all listed browsers | Not run |
| NFR-CMP-002 | Compatibility | TST-362 | No clipping; correct page breaks | Not run |
| NFR-CMP-003 | Compatibility | TST-363 | Files open without repair prompts | Not run |
| NFR-CMP-004 | Compatibility | TST-011 | Text identical after round trip; search matches | Not run |
| NFR-CMP-005 | Compatibility | TST-091 | Rendering matches reference | Not run |
| NFR-CMP-006 | Compatibility | TST-364 | No date shifts | Not run |
| NFR-PRV-001 | Privacy and Compliance | TST-365 | Every field mapped to a purpose | Not run |
| NFR-PRV-002 | Privacy and Compliance | TST-366 | Privacy notice approved and displayed at first login | Not run |
| NFR-PRV-003 | Privacy and Compliance | TST-367 | All pass | Not run |
| NFR-PRV-004 | Privacy and Compliance | TST-368 | Records processed per policy | Not run |
| NFR-PRV-005 | Privacy and Compliance | TST-369 | Exports audited and marked | Not run |
| NFR-PRV-006 | Privacy and Compliance | TST-370 | Procedure documented | Not run |
| NFR-PRV-007 | Privacy and Compliance | TST-371 | Export of a student’s data produced | Not run |
| NFR-AUD-001 | Auditability | TST-372 | All listed events produce entries | Not run |
| NFR-AUD-002 | Auditability | TST-373 | Update/delete denied | Not run |
| NFR-AUD-003 | Auditability | TST-374 | p95 ≤ 3 s | Not run |
| NFR-AUD-004 | Auditability | TST-375 | NTP active | Not run |
| NFR-ACC-001 | Accessibility | TST-376 | All key workflows completed by keyboard only | Not run |
| NFR-ACC-002 | Accessibility | TST-377 | No critical axe violations | Not run |
| NFR-ACC-003 | Accessibility | TST-378 | All checks pass | Not run |
| NFR-ACC-004 | Accessibility | TST-379 | Errors announced | Not run |
| NFR-ACC-005 | Accessibility | TST-380 | Correct lang attributes | Not run |

# 16. Deployment and Operations

## 16.1 Environments

| Environment | Purpose | Data | Access | Notes |
| --- | --- | --- | --- | --- |
| Development | Local development and debugging | Synthetic only | Developers | Docker Compose: frontend, backend, worker, PostgreSQL; hot reload |
| Testing / Staging | Integration, QA, performance, UAT | Synthetic or approved anonymised data | Project team, UAT users | Production-like configuration and versions; deployed automatically from the main branch |
| Production | Live operation | Live data | Authorised school users | Changes only through the release procedure; restricted administrative access |

Each environment has separate databases, file storage, secrets and backup configuration. Production credentials are never used elsewhere.

## 16.2 Deployment Topology

The initial topology for one school (applies to local server or cloud):

| Container / Service | Role | Scaling |
| --- | --- | --- |
| reverse-proxy | TLS termination, HSTS, routing / → frontend and /api → backend, request size limits | 1 |
| frontend | Next.js production server | 1–2 |
| backend | FastAPI on Uvicorn/Gunicorn workers | 1–2 (stateless) |
| worker | Background jobs, notifications, bulk PDF generation | 1 |
| postgres | PostgreSQL (or managed PostgreSQL service in cloud) | 1 primary; optional standby |
| storage | Persistent volume or S3-compatible object storage | — |
| backup | Scheduled backup jobs and off-site copy | — |

## 16.3 Local Server versus Cloud Deployment

The hosting environment has not been selected [Decision required OQ-10]. Considerations:

| Factor | Local (on-premises) server | Cloud hosting |
| --- | --- | --- |
| Up-front cost | Server hardware, UPS, network equipment | Low; pay-as-you-go |
| Ongoing cost | Electricity, maintenance, replacement | Monthly service fees, scale with usage |
| Availability | Depends on local power, internet and hardware; 99.5 % target harder to achieve without redundancy | Provider SLAs; easier redundancy |
| Remote access (parents, staff at home) | Requires reliable public internet connection, static IP or tunnel, firewall configuration | Native |
| Backups | Must arrange off-site copies (NFR-BKP-005) | Managed snapshots plus independent copy in separate account/region |
| Data location and legal requirements | Data stays on premises | Data residency must be checked against legal requirements (OQ-12) |
| Security operations | School responsible for OS patching, physical security | Shared responsibility; provider secures infrastructure |
| Skills required | Local system administration | Cloud administration |
| Scalability | Hardware-bound | Elastic |

A hybrid option (cloud application with local backup copies, or local application with cloud backups) is also possible. The architecture supports all options because the application is containerised and storage is accessed through an adapter.

## 16.4 Environment Variables (Representative)

| Variable | Purpose | Secret |
| --- | --- | --- |
| APP_ENV | development / staging / production | No |
| DATABASE_URL | PostgreSQL connection for the application role | Yes |
| DATABASE_MIGRATION_URL | Connection for the migration role (DDL rights) | Yes |
| SECRET_KEY / TOKEN_SIGNING_KEY | Signing of tokens and CSRF values | Yes |
| ENCRYPTION_KEY | Encryption of MFA secrets and provider credentials | Yes |
| ALLOWED_ORIGINS | CORS/CSRF trusted origins | No |
| FILE_STORAGE_BACKEND, FILE_STORAGE_PATH or S3_* | File storage configuration | Credentials yes |
| SMTP_*, SMS_GATEWAY_* | Optional providers | Credentials yes |
| LOG_LEVEL, LOG_FORMAT | Logging | No |
| BACKUP_* | Backup destination and keys | Yes |
| NEXT_PUBLIC_API_BASE_URL | Frontend API URL (non-secret) | No |

## 16.5 Secret Management

- Secrets are injected at runtime via environment variables from a secret store (cloud secret manager, or on-premises an encrypted .env file readable only by the service account, or Docker secrets).

- Secrets are never committed to Git; CI runs secret scanning (NFR-SEC-010).

- Separate secrets per environment; rotation procedure documented; rotation at least annually and immediately after staff changes or suspected exposure.

- Database roles: sms_app (DML, INSERT/SELECT only on audit_logs), sms_migrate (DDL), sms_readonly (reporting/support, optional), sms_backup.

## 16.6 Database Migrations

- All schema changes are Alembic revisions reviewed in pull requests.

- Migrations run as a separate deployment step before the new application version starts; long-running data migrations run as background jobs.

- Prefer backward-compatible changes (expand → migrate → contract) so the previous application version can run during rollback.

- A backup is taken immediately before each production migration.

- Seed data (permission catalogue, default statuses and roles) is applied through idempotent migrations.

## 16.7 Backup Scheduling

| Item | Schedule (proposed) |
| --- | --- |
| Full database backup (pg_dump custom format or physical base backup) | Daily, outside school hours |
| WAL archiving (optional, for 15-minute RPO) | Continuous |
| File storage backup | Daily, after database backup |
| Off-site/independent copy | Daily replication of the latest backup |
| Pre-migration backup | Before every production release |
| Restore test | Quarterly (NFR-BKP-008) |
| Backup success monitoring | Alert if no successful backup within 26 hours |

## 16.8 Monitoring and Logging

| Area | Approach |
| --- | --- |
| Availability | External uptime check of /health/ready every minute; alert after 3 consecutive failures |
| Application errors | Structured error logs with request ID; alert on error-rate spikes (e.g., > 2 % 5xx over 5 minutes) |
| Performance | Request duration logged per endpoint; weekly p95 review against NFR-PERF targets |
| Database | Connections, slow queries, disk usage (alert at 75 %), replication/backup status |
| Background jobs | Queue length, failed jobs, oldest queued job age |
| Notifications | Failed deliveries list (FR-NOT-009) |
| Security | Lockouts, denied sensitive operations, sensitive permission grants (FR-AUD-007) |
| Log retention | Application logs retained 90 days (proposed); audit logs per FR-AUD-005 |

Application logs must not contain passwords, tokens, full personal records or sensitive fields (NFR-SEC-013).

## 16.9 Error Handling

- Backend maps domain exceptions to the error format in Section 11.2; unexpected exceptions return 500 with a request ID and are logged with stack trace.

- Frontend shows user-friendly messages and the request ID for support.

- Background jobs retry transient failures with exponential back-off and mark permanent failures for review.

## 16.10 Deployment Procedure

- Merge to main after review and passing CI (lint, type check, tests, security scans, build).

- CI builds versioned container images (tagged with Git commit and semantic version) and pushes to a private registry.

- Deploy automatically to staging; run smoke and end-to-end tests.

- Obtain release approval (Project Manager; school representative for releases affecting workflows).

- Announce maintenance if downtime is expected (NFR-AVL-006).

- Take pre-release backup.

- Run migrations.

- Deploy new images; health checks must pass before traffic switches.

- Run production smoke tests (login, student search, report generation).

- Record the release in the change log.

## 16.11 Rollback Procedure

- If smoke tests fail or critical defects appear, redeploy the previous image version.

- If the migration was backward-compatible, the previous version runs against the migrated schema.

- If not, run the Alembic downgrade (if safe) or restore the pre-release backup — accepting loss of transactions since the backup only with Director approval and after exporting any transactions recorded in the interval.

- Record the incident and root cause.

## 16.12 Dependency Updates

- Automated dependency update pull requests (for example Dependabot or Renovate) reviewed weekly.

- Security patches: critical within 7 days, high within 30 days (NFR-SEC-015).

- Base images rebuilt monthly to include OS security patches.

- Major framework upgrades (Next.js, FastAPI, PostgreSQL) planned as separate work items with full regression testing.

## 16.13 Operational Documentation

| Document | Owner |
| --- | --- |
| Installation and configuration guide | Development team |
| Operations runbook (start/stop, health checks, common issues) | Development team → System Administrator |
| Backup and restore procedure | System Administrator |
| Incident response procedure (including data breach steps) | System Administrator, Director |
| User guides per role (English and Khmer) | Project team |
| Administrator guide (users, permissions, configuration) | Project team |
| Release notes and change log | Project Manager |

# 17. Risks and Mitigation

Likelihood and impact are qualitative ratings (Low / Medium / High) based on the project team’s judgement of typical school system projects and on the open decisions listed in Section 18. They are not derived from quantitative data and should be reviewed with stakeholders.

| Risk ID | Description | Likelihood | Impact | Mitigation | Responsible Role |
| --- | --- | --- | --- | --- | --- |
| RISK-01 | Academic policies (grading, attendance, promotion) remain unclear or change late | High | High | Configurable rules; policy workshops before Phase 2; sign-off of BR “P” rules (SD-01); worked examples approved by Academic Administrator | Project Manager; Academic Administrator |
| RISK-02 | Incorrect grade calculations | Medium | High | Single calculation service; exact decimals; 100 % unit-test coverage of calculations; parallel run against manual calculation for one term; approval workflow before publication | Solution Architect; QA |
| RISK-03 | Unauthorised access to student records | Medium | High | Backend RBAC + scope; automated authorisation matrix; MFA for privileged users; audit; security testing; least-privilege defaults | Solution Architect; System Administrator |
| RISK-04 | Incorrect financial balances | Medium | High | Transaction-derived balances; immutable transactions; idempotency; locking; daily reconciliation job; UAT with Accountant using real scenarios | Solution Architect; Accountant |
| RISK-05 | Data loss | Low | High | Daily encrypted backups, off-site copy, optional WAL archiving, quarterly restore tests, pre-migration backups | System Administrator |
| RISK-06 | Poor PDF rendering of Khmer text | Medium | High | Early proof of concept (Phase 1) with WeasyPrint and selected fonts; visual regression tests (TST-091); font licence confirmation | Solution Architect |
| RISK-07 | Inadequate backup procedures in practice (backups not monitored or tested) | Medium | High | Backup monitoring alerts; documented procedure; quarterly restore test reported to Director | System Administrator |
| RISK-08 | Performance degradation as records grow | Medium | Medium | Indexing strategy; pagination; background jobs; performance tests with 10-year synthetic data; partition-ready design | Solution Architect |
| RISK-09 | Scope expansion (e.g., payroll, LMS, mobile apps) | High | Medium | Approved scope (Section 4); change control with impact assessment; MoSCoW priorities | Project Manager |
| RISK-10 | Third-party notification failures (email/SMS) | Medium | Low | In-app notifications as primary channel; outbox and retry; failure monitoring; providers optional | Development team |
| RISK-11 | Incomplete user training and low adoption | Medium | High | Role-based training; bilingual user guides; super-users per department; UAT involvement; phased rollout | Project Manager; School Director |
| RISK-12 | Poor quality of legacy data for migration | High | Medium | Data profiling; import templates with validation and dry run; data cleansing plan; duplicate detection | Registrar; Development team |
| RISK-13 | Unidentified legal or regulatory obligations | Medium | High | Legal review (OQ-12) before production; privacy-by-design controls; configurable retention | School Director |
| RISK-14 | Hosting decision delayed | Medium | Medium | Containerised, hosting-agnostic design; decision required before Phase 1 completion | School Director; IT |
| RISK-15 | Key-person dependency in the development team | Medium | Medium | Code review, documentation, shared ownership of modules | Project Manager |

# 18. Assumptions, Constraints and Open Questions

## 18.1 Assumptions

| ID | Assumption | Impact if Wrong | To Be Confirmed By |
| --- | --- | --- | --- |
| A-01 | The first release serves a single school | Multi-school would require school context in UI, user memberships and cross-school reporting earlier | School Director |
| A-02 | Interface and key documents are required in English and Khmer | Removing Khmer simplifies fonts and PDFs; adding other languages requires translation workflow | School Director |
| A-03 | Provisional scale: up to 3,000 students, 250 staff, 5,000 guardians, 200 concurrent users, 10 years of history | Larger scale may require more resources, partitioning earlier, or caching | School Director; Registrar |
| A-04 | Time zone Asia/Phnom_Penh (UTC+7) | Date boundaries for attendance and due dates | School Director |
| A-05 | Documents are printed on A4 paper | Template layouts | Registrar |
| A-06 | Daily attendance mode is the initial default | Session mode requires timetable completion before attendance go-live | Academic Administrator |
| A-07 | Parents and students access the system through web browsers on their own devices; no native app | Native app would be a separate project | School Director |
| A-08 | Payments are recorded manually by school staff; no online payment gateway in release 1 | Gateway requires integration, reconciliation and security work | Accountant |
| A-09 | The school has, or will procure, reliable internet connectivity for remote portal access | Portal usage and cloud hosting depend on connectivity | IT |
| A-10 | Staff have institutional or personal email addresses for account activation, or the school accepts administrator-issued temporary passwords | Account provisioning process | System Administrator |
| A-11 | Existing records are available in spreadsheets for migration | Migration effort and approach | Registrar |
| A-12 | A single main teacher is responsible for each class subject at a time | Co-teaching models need different scope rules | Academic Administrator |

## 18.2 Technical Constraints

| ID | Constraint |
| --- | --- |
| TCON-01 | Frontend: Next.js, React, TypeScript, Tailwind CSS, shadcn/ui |
| TCON-02 | Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic; REST architecture |
| TCON-03 | Database: PostgreSQL; the frontend must not access the database directly |
| TCON-04 | Reporting: WeasyPrint or ReportLab for PDF; openpyxl for Excel |
| TCON-05 | Business rules and authorisation enforced in the backend |
| TCON-06 | Git version control; Docker packaging where appropriate; environment-based configuration; automated tests; structured logging; automated backups |
| TCON-07 | No additional frameworks or services without documented justification (Section 9.2) |
| TCON-08 | Unicode (UTF-8) storage with Khmer support in UI, search and PDF |

## 18.3 Business Constraints

| ID | Constraint |
| --- | --- |
| BCON-01 | Budget, team size and target go-live date are not yet defined; no delivery dates are committed in this SRS |
| BCON-02 | Implementation must not disrupt the school’s operations during the academic year; go-live timing should align with term or year boundaries |
| BCON-03 | School policies must be approved by the School Director before configuration in production |
| BCON-04 | Staff availability for workshops, UAT and training is limited during examination periods |
| BCON-05 | Applicable legal and regulatory requirements must be respected once identified |

## 18.4 Open Questions

| ID | Question | Why It Matters | Stakeholder |
| --- | --- | --- | --- |
| OQ-01 | Which problems in Section 2.2 apply, and what are current processes and pain points? | Confirms objectives and benefits measures | School Director; department heads |
| OQ-02 | What type of school is it (primary, secondary, K-12, international, vocational), and which programmes/curricula are offered? | Drives grade levels, grading, attendance mode and report card formats | School Director |
| OQ-03 | How many students, staff, guardians and concurrent users, and what growth is expected? | Infrastructure sizing and performance targets | School Director; Registrar |
| OQ-04 | What is the academic calendar (year dates, number of terms/semesters, holidays, examination periods)? | Academic structure configuration | Academic Administrator |
| OQ-05 | What is the grading system: components, weights, scales, rounding, pass marks, treatment of absences, averages and ranking? | Grade calculation correctness | Academic Administrator; School Director |
| OQ-06 | What is the attendance policy: daily, per lesson or both; statuses; treatment of excused and late; thresholds; edit window? | Attendance design and reporting | Academic Administrator |
| OQ-07 | What is the tuition fee policy: categories, frequencies, instalments, due dates, concessions, late fees, refund rules, approval thresholds? | Fee configuration and controls | Accountant; School Director |
| OQ-08 | Which currencies are used (e.g., USD, KHR or both), how are exchange rates handled, which payment methods are accepted, and what export format does the accounting system need? | Financial data model and reports | Accountant |
| OQ-09 | Which languages are required for the interface and for each document (report cards, certificates, receipts), and are bilingual documents needed? | Templates, translation effort, fonts | School Director; Registrar |
| OQ-10 | Will the system be hosted on a local server or in the cloud, and who will operate it? | Deployment design, availability, backup, cost | School Director; IT |
| OQ-11 | Are email and/or SMS notifications required, and which providers and budgets apply? | Integration scope and cost | School Director |
| OQ-12 | Which laws, regulations, ministry requirements and contractual obligations apply (e.g., data protection, education records, financial record keeping, data residency)? | Compliance obligations; cannot be assumed | School Director (with legal advice) |
| OQ-13 | What are the retention periods for student records, academic results, financial records, audit logs and backups? | Retention configuration and storage | School Director (with legal advice); Accountant |
| OQ-14 | What may parents see (fees, teacher contacts), from what age do students get accounts, may students see fee information, and what applies to adult students? | Portal scope and privacy | School Director; Registrar |
| OQ-15 | What backup expectations apply: acceptable data loss (RPO) and downtime (RTO), and service hours? | Backup and availability design | School Director; IT |
| OQ-16 | Is multi-school support expected, when, and with shared or separate databases? | Architecture provisions and timing | School Director |
| OQ-17 | Should teachers create their own assessments, and should Director approval of results be required? | Workflow configuration | Academic Administrator |
| OQ-18 | Are there existing systems or data sources to integrate or migrate from? | Migration scope | Registrar; IT |

## 18.5 Stakeholder Decisions Required

| ID | Decision | Options | Recommended Default | Decision Owner | Needed Before |
| --- | --- | --- | --- | --- | --- |
| SD-01 | Approve school policy rules (BR type “P”) and their values | As listed in Section 7.9 | — | School Director | Configuration of each module (Phase 2/3) |
| SD-02 | Approve MVP scope and priorities | Section 20.1 | As recommended | School Director; Project Manager | Phase 1 start |
| SD-03 | Approve default role–permission matrix | Section 5.4 | As proposed | School Director | Phase 1 completion |
| SD-04 | Select hosting model | Local, cloud, hybrid | Decide after cost and connectivity assessment | School Director; IT | Phase 1 completion |
| SD-05 | Approve proposed NFR targets (performance, availability, RPO/RTO) | Section 8 | As proposed or adjusted | School Director; IT | Phase 1 completion |
| SD-06 | Confirm accessibility target | WCAG 2.2 AA / other | WCAG 2.2 AA | School Director | Phase 1 (UI design) |
| SD-07 | Select PDF library after Khmer proof of concept | WeasyPrint / ReportLab | WeasyPrint | Solution Architect | Phase 1 |
| SD-08 | Select notification providers (if any) | None / email / SMS | In-app only for MVP; email Should | School Director | Phase 4 |
| SD-09 | Approve data migration scope (years of history to migrate) | Current year only / N years | Current year plus active balances | Registrar; Accountant | Phase 2 |
| SD-10 | Approve segregation-of-duties rules and approval thresholds | Section 7.6 | Reversals and refunds always require Director approval | School Director | Phase 3 |

# 19. Implementation Roadmap

No delivery dates or durations are committed. Phase sequencing reflects dependencies; each phase ends with a demonstration and acceptance by the relevant stakeholders. Durations can be estimated once team size, availability of stakeholders for decisions, and data migration scope are known (BCON-01).

Figure 19. Stakeholder Decisions Required

### 19.1 Phase 1 — Foundation

| Aspect | Description |
| --- | --- |
| Objectives | Establish secure, deployable platform and configuration base |
| Included Modules / Requirements | Project setup, CI/CD, environments; FR-AUTH-001 to 013; FR-CFG-001, 006, 007, 009 to 011; FR-AUD-001 to 004; database foundation (schools, users, roles, permissions, settings, audit, jobs); Khmer PDF proof of concept; backup set-up |
| Dependencies | SD-02, SD-03, SD-04 (hosting), SD-07 |
| Deliverables | Running staging environment; login and RBAC; user and role administration; configuration screens; audit logging; backup and restore tested once; architecture and coding guidelines |
| Acceptance Criteria | All Phase 1 Must requirements pass tests; authorisation matrix passes for implemented endpoints; restore test successful; Khmer PDF PoC approved |
| Major Risks | RISK-06, RISK-14 |

### 19.2 Phase 2 — Core Academic Operations

| Aspect | Description |
| --- | --- |
| Objectives | Manage students and daily academic work |
| Included Modules / Requirements | FR-STU (all Must; 016–017 Should); FR-ACA; FR-STF-001 to 007; FR-TTB (Should, if attendance mode requires); FR-ATT; FR-EXM-001 to 016; RPT-01 to 08 basic versions; data import |
| Dependencies | Phase 1; OQ-02, OQ-04, OQ-05, OQ-06 answered; SD-01 for academic rules; SD-09 |
| Deliverables | Student registration and enrolment; academic set-up; attendance; assessments, score entry, approval, publication; report cards; migrated student data |
| Acceptance Criteria | UAT of UC-01 to UC-07 and UC-14 passed; grade calculation parallel run matches approved manual calculation for sample classes |
| Major Risks | RISK-01, RISK-02, RISK-12 |

### 19.3 Phase 3 — Finance and Reporting

| Aspect | Description |
| --- | --- |
| Objectives | Accurate fee management and management reporting |
| Included Modules / Requirements | FR-FIN-001 to 022; RPT-09 to 13; FR-RPT-001 to 011; dashboards |
| Dependencies | Phase 2 (students, enrolments); OQ-07, OQ-08; SD-10 |
| Deliverables | Fee structures, invoices, payments, receipts, reversals, refunds, statements, finance and director dashboards, report exports |
| Acceptance Criteria | UAT of UC-08 to UC-10, UC-12 and UC-15 passed; reconciliation tests pass; dashboard totals match reports |
| Major Risks | RISK-04 |

### 19.4 Phase 4 — Portals and Communication

| Aspect | Description |
| --- | --- |
| Objectives | Extend information to families and improve communication |
| Included Modules / Requirements | FR-PRT-001 to 010; FR-NOT-001 to 010; FR-DOC-001 to 009 |
| Dependencies | Phases 2–3; OQ-09, OQ-11, OQ-14; SD-08 |
| Deliverables | Guardian and student portals, announcements, in-app (and optional email/SMS) notifications, certificates and transcripts |
| Acceptance Criteria | UAT of UC-11 with guardian representatives; scope tests TST-082, 083, 085 pass; notification delivery monitored |
| Major Risks | RISK-10, RISK-11 |

### 19.5 Phase 5 — Optional Enhancements

| Aspect | Description |
| --- | --- |
| Objectives | Add approved optional modules |
| Included Modules / Requirements | FR-FUT-001 to 006; Could requirements deferred from earlier phases |
| Dependencies | Separate approval and analysis |
| Deliverables | As approved |
| Acceptance Criteria | As defined in future change requests |
| Major Risks | RISK-09 |

Cross-phase activities: security testing before production go-live; performance testing at the end of Phases 2 and 3; training and user guides before each go-live; data migration rehearsals; hypercare support after each go-live.

# 20. Final Recommendations

## 20.1 Recommended MVP Scope

The MVP should deliver the Must requirements of Phases 1–3 together with essential portal access for guardians if stakeholder capacity allows:

- Authentication, RBAC with record scopes, user administration, configuration and audit logging.

- Student admission, registration, guardians, enrolment, transfers, withdrawals.

- Academic structure and teacher assignments.

- Daily attendance (session mode later if required).

- Assessments, configurable grading, score entry, approval, publication and report cards.

- Fee structures, invoices, payments with allocation, receipts, reversals, refunds, adjustments and statements.

- Core reports (RPT-01 to RPT-12) with PDF and Excel export, and director/finance dashboards.

- Automated, tested backups.

Timetabling, guardian portal, email notifications and certificates are recommended as the next increment (Should), unless the school prioritises them.

## 20.2 Critical Design Decisions

| Decision | Recommendation |
| --- | --- |
| Authorisation | Backend-enforced RBAC plus record scopes applied in queries; deny by default |
| Grade calculation | Single calculation service, exact decimals, versioned rules, published snapshots |
| Financial integrity | Transaction-derived balances, immutable postings, reversals instead of deletions, idempotency keys, row locking, daily reconciliation |
| History | Effective dating and versioning; closed years read-only |
| Architecture | Modular monolith with PostgreSQL job queue/outbox; no additional broker initially |
| PDF | WeasyPrint with embedded Khmer fonts, subject to proof of concept |
| Multi-school readiness | school_id on top-level tables from the start |

## 20.3 Requirements Needing Stakeholder Approval

- All school policy business rules (Section 7.9) and their values.

- Role–permission matrix and field-level restrictions (Sections 5.4, 5.5).

- Non-functional targets, especially performance, availability, RPO and RTO (Section 8).

- Portal content and access rules (OQ-14).

- Hosting model and operating responsibilities (OQ-10).

- Retention periods and legal requirements (OQ-12, OQ-13).

- MVP scope and phase priorities (SD-02).

## 20.4 Technical Recommendations

- Generate the TypeScript API client from the OpenAPI schema to keep frontend and backend contracts aligned.

- Implement permission checks as reusable FastAPI dependencies and scope filters in repositories; test them with a generated matrix.

- Use PostgreSQL constraints (unique, check, exclusion) as the last line of defence for business invariants.

- Build the grade and balance calculation modules first, with exhaustive unit tests and stakeholder-approved worked examples.

- Conduct the Khmer PDF and search proof of concept in Phase 1.

- Use the transactional outbox for notifications and background jobs.

- Establish CI with linting, type checks, tests, security scans and migration tests from the first sprint.

## 20.5 Security Priorities

- Correct, tested authorisation and record scope (largest risk for student data).

- Strong authentication, session security, MFA for privileged users.

- Segregation of duties for financial and grade corrections.

- Secret management and least-privilege database roles.

- Encrypted, off-site, tested backups.

- Secure file upload handling.

- Dependency and container vulnerability management.

- Independent security review before go-live.

## 20.6 Suggested Next Steps Before Implementation

- Circulate this draft SRS to the stakeholders listed in Section 1.3.

- Hold policy workshops to answer OQ-02 to OQ-09 and OQ-14, and record decisions SD-01 to SD-10.

- Obtain legal guidance on OQ-12 and OQ-13.

- Decide the hosting model (SD-04) after a cost and connectivity assessment.

- Approve MVP scope (SD-02) and update requirement priorities.

- Collect sample existing documents (report cards, receipts, certificates) to design templates.

- Profile existing data for migration.

- Run the Khmer PDF proof of concept.

- Revise this SRS to version 1.0 and obtain formal approval.

- Prepare the project plan, team and estimates based on the approved scope.

# Appendix A. Consistency Review

A consistency review of this draft was performed on 26 October 2026 by the document authors. It combined automated cross-reference checks of the document source with a manual review. It is a document review only; no software has been implemented or tested.

| Check | Method | Result | Follow-up |
| --- | --- | --- | --- |
| Functional requirement coverage | Each module in the project brief (6.1–6.15) mapped to requirement sets; each bullet in the brief checked for at least one FR | All listed topics covered by 178 functional requirements | Priorities to be confirmed (SD-02) |
| Non-functional requirement coverage | Each category 8.1–8.12 checked for measurable requirements with measurement and acceptance criteria | 88 NFRs across 12 categories; targets labelled as proposed | Targets to be approved (SD-05) |
| Identifier integrity | Automated scan: every referenced FR, BR, NFR, TST, RPT, UC, RISK, A, OQ, SD, TCON and BCON identifier is defined in the document | No undefined references found | Re-run after each revision |
| Traceability | Every FR and NFR appears in the traceability matrix (Section 15.3) with at least one test case | 178 FRs and 88 NFRs traced; all statuses “Not run” | Detail planned tests (TST-101+) in the test plan |
| Role and permission consistency | Roles in Section 5 compared with use-case actors (Section 13), navigation (Section 12.3) and API permissions (Section 11); permission keys compared with the catalogue (Appendix B) | All permission keys used in the document are listed in Appendix B; no catalogue entry is unused | Default matrix to be approved (SD-03) |
| Database relationship consistency | Entities referenced by FRs and APIs compared with Section 10; redundant entities from the brief resolved (Section 10.2) | Consistent; staff_assignments and generic documents replaced with justified alternatives | Physical schema to be finalised in design |
| API and UI alignment | Each major screen (Section 12.4) checked for supporting endpoints (Section 11.3) | Consistent; document issuing endpoints added to Section 11.3.17 during review | — |
| Business rule consistency | BRs checked against FR acceptance criteria and database constraints | Consistent; policy rules (type P) separated for approval (Section 7.9) | SD-01 |
| Report calculation consistency | Attendance and financial formulas in Sections 6.8, 14.3, 14.4 and 14.5 compared; worked examples recalculated | Consistent: attendance example 17 ÷ 18 = 94.44 %; grade example 16.00 + 21.00 + 37.50 = 74.50 %; correction example 16.00 + 21.00 + 42.50 = 79.50 % | Worked examples to be replaced by approved school examples |
| Testability | FR acceptance criteria reviewed for verifiable conditions | Criteria stated as observable outcomes; vague terms avoided | — |
| Unresolved decisions | Policy-dependent statements checked for OQ/SD/A labels | 18 open questions, 10 stakeholder decisions, 12 assumptions recorded (Section 18) | Resolve before implementation of affected modules |
| Claims check | Searched for claims of compliance, achieved benefits, completed testing or delivery dates | None found; compliance not claimed; benefits described as expected; tests “Not run”; no dates committed | — |

# Appendix B. Permission Catalogue (Proposed)

Permissions are seeded by database migration (Section 5.6). “Sensitive” permissions require a reason when granted and trigger an alert. Default roles indicate the proposed initial assignment (SD-03); scopes are applied according to Section 5.2.

| Permission | Module | Description | Sensitive | Default Roles |
| --- | --- | --- | --- | --- |
| user.view | AUTH | View user accounts | No | SYSADMIN, DIRECTOR, HR |
| user.manage | AUTH | Create, edit, activate, deactivate users; assign non-sensitive roles | Yes | SYSADMIN |
| role.manage | AUTH | Manage roles and role permissions; assign sensitive roles | Yes | SYSADMIN |
| settings.view | CFG | View configuration | No | SYSADMIN, DIRECTOR, ACADADMIN, REGISTRAR, ACCOUNTANT |
| settings.manage | CFG | Change configuration and numbering | Yes | SYSADMIN |
| finance.policy.manage | CFG | Change financial approval thresholds and fee rules | Yes | DIRECTOR |
| template.manage | DOC | Manage document templates | Yes | SYSADMIN, REGISTRAR |
| academic.view | ACA | View academic structure | No | DIRECTOR, ACADADMIN, REGISTRAR, TEACHER, ACCOUNTANT |
| academic.configure | ACA | Manage years, terms, grade levels, classes, subjects, calendar | No | ACADADMIN |
| admission.view | STU | View applications | No | DIRECTOR, ACADADMIN, REGISTRAR, ACCOUNTANT |
| admission.manage | STU | Create and edit applications | No | REGISTRAR |
| admission.decide | STU | Record admission decisions | No | REGISTRAR, DIRECTOR |
| student.view | STU | View student profiles (scoped, field-filtered) | No | DIRECTOR, ACADADMIN, REGISTRAR, TEACHER, ACCOUNTANT |
| student.create | STU | Register students | No | REGISTRAR |
| student.edit | STU | Edit student profiles | No | REGISTRAR |
| student.sensitive.view | STU | View sensitive fields and documents | Yes | REGISTRAR, DIRECTOR |
| student.sensitive.edit | STU | Edit sensitive fields | Yes | REGISTRAR |
| student.lifecycle | STU | Withdraw, transfer out, graduate | No | REGISTRAR |
| student.documents.view | STU | View non-sensitive student documents | No | REGISTRAR, DIRECTOR, ACADADMIN |
| student.documents.manage | STU | Upload and replace student documents | No | REGISTRAR |
| student.import | STU | Bulk import students | Yes | REGISTRAR, SYSADMIN |
| guardian.view | STU | View guardians | No | DIRECTOR, ACADADMIN, REGISTRAR, ACCOUNTANT |
| guardian.manage | STU | Manage guardians and relationships | No | REGISTRAR |
| enrollment.manage | STU | Enrol and transfer students | No | REGISTRAR |
| enrollment.override_capacity | STU | Exceed class capacity with reason | Yes | REGISTRAR, ACADADMIN |
| enrollment.promote | STU | Bulk promotion | No | REGISTRAR, ACADADMIN |
| staff.view | STF | View staff records | No | DIRECTOR, ACADADMIN, HR |
| staff.manage | STF | Manage staff records and status | No | HR |
| staff.documents.view | STF | View staff documents | Yes | HR, DIRECTOR |
| assignment.manage | STF | Manage teacher assignments | No | ACADADMIN |
| leave.request | STF | Submit leave requests (optional module) | No | All staff roles |
| leave.approve | STF | Approve leave requests (optional module) | No | HR, DIRECTOR |
| timetable.view | TTB | View timetables (scoped) | No | All roles |
| timetable.manage | TTB | Edit draft timetables, time slots, rooms | No | ACADADMIN |
| timetable.publish | TTB | Publish timetable versions | No | ACADADMIN |
| timetable.override | TTB | Schedule unassigned teacher with reason | No | ACADADMIN |
| attendance.view | ATT | View attendance (scoped) | No | DIRECTOR, ACADADMIN, REGISTRAR, TEACHER, STUDENT, GUARDIAN |
| attendance.record | ATT | Record attendance (scoped) | No | TEACHER, ACADADMIN |
| attendance.configure | ATT | Configure attendance policy and statuses | No | ACADADMIN |
| attendance.correct.request | ATT | Request attendance corrections | No | TEACHER, ACADADMIN |
| attendance.correct.approve | ATT | Approve attendance corrections | No | ACADADMIN |
| grading.configure | EXM | Configure grading scales, components, rounding | Yes | ACADADMIN |
| assessment.manage | EXM | Create and edit assessments for any class | No | ACADADMIN |
| assessment.create.own | EXM | Create assessments for assigned class subjects | No | TEACHER (if OQ-17 approves) |
| score.enter | EXM | Enter draft scores (scoped) | No | TEACHER |
| score.submit | EXM | Submit result batches (scoped) | No | TEACHER |
| result.view | EXM | View results (scoped; portal: published only) | No | DIRECTOR, ACADADMIN, REGISTRAR, TEACHER, STUDENT, GUARDIAN |
| result.review | EXM | Review and return result batches | No | ACADADMIN |
| result.approve | EXM | Approve results | Yes | DIRECTOR |
| result.publish | EXM | Publish results | Yes | ACADADMIN |
| result.correct.request | EXM | Request grade corrections | No | TEACHER, ACADADMIN |
| result.correct.approve | EXM | Approve grade corrections | Yes | DIRECTOR |
| result.correct.closed_year | EXM | Correct results in closed academic years | Yes | DIRECTOR |
| reportcard.generate | EXM | Generate report cards | No | ACADADMIN, REGISTRAR |
| fee.configure | FIN | Manage fee categories and structures | No | ACCOUNTANT |
| fee.approve | FIN | Approve fee structures | Yes | DIRECTOR |
| concession.configure | FIN | Define concessions | No | ACCOUNTANT |
| concession.request | FIN | Request student concessions | No | ACCOUNTANT |
| concession.approve | FIN | Approve student concessions | Yes | DIRECTOR |
| invoice.view | FIN | View invoices and statements (scoped) | No | DIRECTOR, REGISTRAR, ACCOUNTANT, GUARDIAN, STUDENT (if enabled) |
| invoice.manage | FIN | Create draft invoices, charges, bulk runs | No | ACCOUNTANT |
| invoice.issue | FIN | Issue invoices | No | ACCOUNTANT |
| invoice.void | FIN | Void invoices without allocations | Yes | ACCOUNTANT |
| adjustment.request | FIN | Request invoice adjustments | No | ACCOUNTANT |
| adjustment.approve | FIN | Approve invoice adjustments | Yes | DIRECTOR |
| payment.view | FIN | View payments and receipts (scoped) | No | DIRECTOR, ACCOUNTANT, GUARDIAN, STUDENT (if enabled) |
| payment.record | FIN | Record payments and allocations | No | ACCOUNTANT |
| payment.reverse.request | FIN | Request payment reversals | No | ACCOUNTANT |
| payment.reverse.approve | FIN | Approve payment reversals | Yes | DIRECTOR |
| refund.request | FIN | Request refunds | No | ACCOUNTANT |
| refund.approve | FIN | Approve refunds | Yes | DIRECTOR |
| refund.complete | FIN | Record refund completion | No | ACCOUNTANT |
| payment.reconcile | FIN | Reconcile daily collections | No | ACCOUNTANT |
| portal.view | PRT | Access portal overview (scoped) | No | GUARDIAN, STUDENT |
| announcement.view | NOT | View announcements | No | All roles |
| announcement.create | NOT | Create announcements (scoped audiences) | No | DIRECTOR, ACADADMIN, REGISTRAR, TEACHER, ACCOUNTANT, HR |
| announcement.publish | NOT | Publish school-wide announcements | No | DIRECTOR, ACADADMIN |
| notification.admin | NOT | Monitor and retry deliveries; configure channels | No | SYSADMIN |
| report.enrolment | RPT | RPT-01 | No | DIRECTOR, REGISTRAR, ACADADMIN |
| report.classlist | RPT | RPT-02 (scoped) | No | DIRECTOR, REGISTRAR, ACADADMIN, TEACHER |
| report.studentprofile | RPT | RPT-03 | No | REGISTRAR, DIRECTOR |
| report.attendance | RPT | RPT-04, RPT-05 (scoped) | No | DIRECTOR, ACADADMIN, REGISTRAR, TEACHER |
| report.results | RPT | RPT-06 (scoped) | No | DIRECTOR, ACADADMIN, TEACHER |
| report.performance | RPT | RPT-07 | No | DIRECTOR, ACADADMIN |
| report.finance | RPT | RPT-09, RPT-10 | No | DIRECTOR, ACCOUNTANT |
| report.export | RPT | Export reports to PDF/Excel | Yes | DIRECTOR, ACADADMIN, REGISTRAR, ACCOUNTANT, HR |
| dashboard.director.view | RPT | Director dashboard | No | DIRECTOR |
| dashboard.academic.view | RPT | Academic dashboard | No | ACADADMIN, DIRECTOR |
| dashboard.finance.view | RPT | Finance dashboard | No | ACCOUNTANT, DIRECTOR |
| dashboard.teacher.view | RPT | Teacher dashboard | No | TEACHER |
| document.issue | DOC | Issue certificates and transcripts | No | REGISTRAR |
| document.register.view | DOC | View issued documents register (scoped) | No | REGISTRAR, DIRECTOR, ACADADMIN, STUDENT, GUARDIAN |
| document.revoke | DOC | Revoke issued documents | Yes | DIRECTOR |
| audit.view | AUD | Search audit logs (domain-scoped) | Yes | SYSADMIN, DIRECTOR, ACADADMIN (academic), ACCOUNTANT (finance) |
| audit.export | AUD | Export audit logs | Yes | SYSADMIN, DIRECTOR |

Placeholders dashboard.<role>.view and dashboard.<name>.view used in Sections 11 and 12 refer to the four dashboard permissions above.
