"""SRS Section 5 & Appendix B RBAC definitions: 9 roles, 95 permissions, and 8-flag module matrix."""

from typing import TypedDict


class RoleDef(TypedDict):
    code: str
    name_en: str
    name_km: str
    default_scope: str
    is_system: bool
    is_staff: bool


ROLE_DEFINITIONS: list[RoleDef] = [
    {"code": "SYSADMIN", "name_en": "System Administrator", "name_km": "អ្នកគ្រប់គ្រងប្រព័ន្ធ", "default_scope": "ALL", "is_system": True, "is_staff": True},
    {"code": "DIRECTOR", "name_en": "School Director", "name_km": "នាយកសាលា", "default_scope": "ALL", "is_system": True, "is_staff": True},
    {"code": "ACADADMIN", "name_en": "Academic Administrator", "name_km": "អ្នកគ្រប់គ្រងសិក្សាធិការ", "default_scope": "ALL", "is_system": True, "is_staff": True},
    {"code": "REGISTRAR", "name_en": "Registrar", "name_km": "មន្ត្រីចុះឈ្មោះ", "default_scope": "ALL", "is_system": True, "is_staff": True},
    {"code": "TEACHER", "name_en": "Teacher", "name_km": "គ្រូបង្រៀន", "default_scope": "ASSIGNED_CLASSES", "is_system": True, "is_staff": True},
    {"code": "ACCOUNTANT", "name_en": "Accountant", "name_km": "គណនេយ្យករ", "default_scope": "ALL", "is_system": True, "is_staff": True},
    {"code": "HR", "name_en": "HR Officer", "name_km": "មន្ត្រីធនធានមនុស្ស", "default_scope": "ALL", "is_system": True, "is_staff": True},
    {"code": "STUDENT", "name_en": "Student", "name_km": "សិស្ស", "default_scope": "SELF", "is_system": True, "is_staff": False},
    {"code": "GUARDIAN", "name_en": "Parent or Guardian", "name_km": "មាតាបិតា ឬអាណាព្យាបាល", "default_scope": "LINKED_STUDENTS", "is_system": True, "is_staff": False},
]

STAFF_ROLES = {r["code"] for r in ROLE_DEFINITIONS if r["is_staff"]}
ALL_ROLE_CODES = [r["code"] for r in ROLE_DEFINITIONS]

# (code, module, description, is_sensitive, default_roles)
PERMISSION_CATALOGUE: list[tuple[str, str, str, bool, list[str]]] = [
    ("user.view", "AUTH", "View user accounts", False, ["SYSADMIN", "DIRECTOR", "HR"]),
    ("user.manage", "AUTH", "Create, edit, activate, deactivate users; assign non-sensitive roles", True, ["SYSADMIN"]),
    ("role.manage", "AUTH", "Manage roles and role permissions; assign sensitive roles", True, ["SYSADMIN"]),
    ("settings.view", "CFG", "View configuration", False, ["SYSADMIN", "DIRECTOR", "ACADADMIN", "REGISTRAR", "ACCOUNTANT"]),
    ("settings.manage", "CFG", "Change configuration and numbering", True, ["SYSADMIN"]),
    ("finance.policy.manage", "CFG", "Change financial approval thresholds and fee rules", True, ["DIRECTOR"]),
    ("template.manage", "DOC", "Manage document templates", True, ["SYSADMIN", "REGISTRAR"]),
    ("academic.view", "ACA", "View academic structure", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "ACCOUNTANT"]),
    ("academic.configure", "ACA", "Manage years, terms, grade levels, classes, subjects, calendar", False, ["ACADADMIN"]),
    ("admission.view", "STU", "View applications", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "ACCOUNTANT"]),
    ("admission.manage", "STU", "Create and edit applications", False, ["REGISTRAR"]),
    ("admission.decide", "STU", "Record admission decisions", False, ["REGISTRAR", "DIRECTOR"]),
    ("student.view", "STU", "View student profiles (scoped, field-filtered)", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "ACCOUNTANT", "STUDENT", "GUARDIAN"]),
    ("student.create", "STU", "Register students", False, ["REGISTRAR"]),
    ("student.edit", "STU", "Edit student profiles", False, ["REGISTRAR"]),
    ("student.sensitive.view", "STU", "View sensitive fields and documents", True, ["REGISTRAR", "DIRECTOR"]),
    ("student.sensitive.edit", "STU", "Edit sensitive fields", True, ["REGISTRAR"]),
    ("student.lifecycle", "STU", "Withdraw, transfer out, graduate", False, ["REGISTRAR"]),
    ("student.documents.view", "STU", "View non-sensitive student documents", False, ["REGISTRAR", "DIRECTOR", "ACADADMIN"]),
    ("student.documents.manage", "STU", "Upload and replace student documents", False, ["REGISTRAR"]),
    ("student.import", "STU", "Bulk import students", True, ["REGISTRAR", "SYSADMIN"]),
    ("guardian.view", "STU", "View guardians", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "ACCOUNTANT", "TEACHER", "GUARDIAN"]),
    ("guardian.manage", "STU", "Manage guardians and relationships", False, ["REGISTRAR"]),
    ("enrollment.manage", "STU", "Enrol and transfer students", False, ["REGISTRAR"]),
    ("enrollment.override_capacity", "STU", "Exceed class capacity with reason", True, ["REGISTRAR", "ACADADMIN"]),
    ("enrollment.promote", "STU", "Bulk promotion", False, ["REGISTRAR", "ACADADMIN"]),
    ("staff.view", "STF", "View staff records", False, ["DIRECTOR", "ACADADMIN", "HR", "TEACHER"]),
    ("staff.manage", "STF", "Manage staff records and status", False, ["HR"]),
    ("staff.documents.view", "STF", "View staff documents", True, ["HR", "DIRECTOR"]),
    ("assignment.manage", "STF", "Manage teacher assignments", False, ["ACADADMIN"]),
    ("leave.request", "STF", "Submit leave requests", False, ["SYSADMIN", "DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "ACCOUNTANT", "HR"]),
    ("leave.approve", "STF", "Approve leave requests", False, ["HR", "DIRECTOR"]),
    ("timetable.view", "TTB", "View timetables (scoped)", False, ALL_ROLE_CODES),
    ("timetable.manage", "TTB", "Edit draft timetables, time slots, rooms", False, ["ACADADMIN"]),
    ("timetable.publish", "TTB", "Publish timetable versions", False, ["ACADADMIN"]),
    ("timetable.override", "TTB", "Schedule unassigned teacher with reason", False, ["ACADADMIN"]),
    ("attendance.view", "ATT", "View attendance (scoped)", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "STUDENT", "GUARDIAN"]),
    ("attendance.record", "ATT", "Record attendance (scoped)", False, ["TEACHER", "ACADADMIN"]),
    ("attendance.configure", "ATT", "Configure attendance policy and statuses", False, ["ACADADMIN"]),
    ("attendance.correct.request", "ATT", "Request attendance corrections", False, ["TEACHER", "ACADADMIN"]),
    ("attendance.correct.approve", "ATT", "Approve attendance corrections", False, ["ACADADMIN"]),
    ("grading.configure", "EXM", "Configure grading scales, components, rounding", True, ["ACADADMIN"]),
    ("assessment.manage", "EXM", "Create and edit assessments for any class", False, ["ACADADMIN"]),
    ("assessment.create.own", "EXM", "Create assessments for assigned class subjects", False, ["TEACHER"]),
    ("score.enter", "EXM", "Enter draft scores (scoped)", False, ["TEACHER"]),
    ("score.submit", "EXM", "Submit result batches (scoped)", False, ["TEACHER"]),
    ("result.view", "EXM", "View results (scoped; portal: published only)", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "STUDENT", "GUARDIAN"]),
    ("result.review", "EXM", "Review and return result batches", False, ["ACADADMIN"]),
    ("result.approve", "EXM", "Approve results", True, ["DIRECTOR"]),
    ("result.publish", "EXM", "Publish results", True, ["ACADADMIN"]),
    ("result.correct.request", "EXM", "Request grade corrections", False, ["TEACHER", "ACADADMIN"]),
    ("result.correct.approve", "EXM", "Approve grade corrections", True, ["DIRECTOR"]),
    ("result.correct.closed_year", "EXM", "Correct results in closed academic years", True, ["DIRECTOR"]),
    ("reportcard.generate", "EXM", "Generate report cards", False, ["ACADADMIN", "REGISTRAR", "DIRECTOR", "STUDENT", "GUARDIAN"]),
    ("fee.configure", "FIN", "Manage fee categories and structures", False, ["ACCOUNTANT"]),
    ("fee.approve", "FIN", "Approve fee structures", True, ["DIRECTOR"]),
    ("concession.configure", "FIN", "Define concessions", False, ["ACCOUNTANT"]),
    ("concession.request", "FIN", "Request student concessions", False, ["ACCOUNTANT"]),
    ("concession.approve", "FIN", "Approve student concessions", True, ["DIRECTOR"]),
    ("invoice.view", "FIN", "View invoices and statements (scoped)", False, ["DIRECTOR", "REGISTRAR", "ACCOUNTANT", "GUARDIAN", "STUDENT"]),
    ("invoice.manage", "FIN", "Create draft invoices, charges, bulk runs", False, ["ACCOUNTANT"]),
    ("invoice.issue", "FIN", "Issue invoices", False, ["ACCOUNTANT"]),
    ("invoice.void", "FIN", "Void invoices without allocations", True, ["ACCOUNTANT"]),
    ("adjustment.request", "FIN", "Request invoice adjustments", False, ["ACCOUNTANT"]),
    ("adjustment.approve", "FIN", "Approve invoice adjustments", True, ["DIRECTOR"]),
    ("payment.view", "FIN", "View payments and receipts (scoped)", False, ["DIRECTOR", "ACCOUNTANT", "GUARDIAN", "STUDENT"]),
    ("payment.record", "FIN", "Record payments and allocations", False, ["ACCOUNTANT"]),
    ("payment.reverse.request", "FIN", "Request payment reversals", False, ["ACCOUNTANT"]),
    ("payment.reverse.approve", "FIN", "Approve payment reversals", True, ["DIRECTOR"]),
    ("refund.request", "FIN", "Request refunds", False, ["ACCOUNTANT"]),
    ("refund.approve", "FIN", "Approve refunds", True, ["DIRECTOR"]),
    ("refund.complete", "FIN", "Record refund completion", False, ["ACCOUNTANT"]),
    ("payment.reconcile", "FIN", "Reconcile daily collections", False, ["ACCOUNTANT"]),
    ("portal.view", "PRT", "Access portal overview (scoped)", False, ["GUARDIAN", "STUDENT"]),
    ("announcement.view", "NOT", "View announcements", False, ALL_ROLE_CODES),
    ("announcement.create", "NOT", "Create announcements (scoped audiences)", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "ACCOUNTANT", "HR"]),
    ("announcement.publish", "NOT", "Publish school-wide announcements", False, ["DIRECTOR", "ACADADMIN"]),
    ("notification.admin", "NOT", "Monitor and retry deliveries; configure channels", False, ["SYSADMIN"]),
    ("report.enrolment", "RPT", "RPT-01 Student enrolment report", False, ["DIRECTOR", "REGISTRAR", "ACADADMIN"]),
    ("report.classlist", "RPT", "RPT-02 Class list", False, ["DIRECTOR", "REGISTRAR", "ACADADMIN", "TEACHER"]),
    ("report.studentprofile", "RPT", "RPT-03 Student profile report", False, ["REGISTRAR", "DIRECTOR"]),
    ("report.attendance", "RPT", "RPT-04 & RPT-05 Attendance reports", False, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "TEACHER", "GUARDIAN", "STUDENT"]),
    ("report.results", "RPT", "RPT-06 Examination results", False, ["DIRECTOR", "ACADADMIN", "TEACHER"]),
    ("report.performance", "RPT", "RPT-07 Class performance summary", False, ["DIRECTOR", "ACADADMIN"]),
    ("report.finance", "RPT", "RPT-09 & RPT-10 Finance reports", False, ["DIRECTOR", "ACCOUNTANT"]),
    ("report.export", "RPT", "Export reports to PDF/Excel", True, ["DIRECTOR", "ACADADMIN", "REGISTRAR", "ACCOUNTANT", "HR"]),
    ("dashboard.director.view", "RPT", "Director dashboard", False, ["DIRECTOR"]),
    ("dashboard.academic.view", "RPT", "Academic dashboard", False, ["ACADADMIN", "DIRECTOR"]),
    ("dashboard.finance.view", "RPT", "Finance dashboard", False, ["ACCOUNTANT", "DIRECTOR"]),
    ("dashboard.teacher.view", "RPT", "Teacher dashboard", False, ["TEACHER"]),
    ("document.issue", "DOC", "Issue certificates and transcripts", False, ["REGISTRAR"]),
    ("document.register.view", "DOC", "View issued documents register (scoped)", False, ["REGISTRAR", "DIRECTOR", "ACADADMIN", "STUDENT", "GUARDIAN"]),
    ("document.revoke", "DOC", "Revoke issued documents", True, ["DIRECTOR"]),
    ("audit.view", "AUD", "Search audit logs (domain-scoped)", True, ["SYSADMIN", "DIRECTOR", "ACADADMIN", "ACCOUNTANT"]),
    ("audit.export", "AUD", "Export audit logs", True, ["SYSADMIN", "DIRECTOR"]),
]

SENSITIVE_PERMISSIONS = {code for code, _, _, is_sens, _ in PERMISSION_CATALOGUE if is_sens}

# Grouped UI Modules for 3-view RBAC Matrix (V, C, U, D, A, X, E, M)
RBAC_MODULES = [
    {"key": "admissions", "label": "Admissions", "domain": "Students", "perms": {"view": ["admission.view"], "create": ["admission.manage"], "update": ["admission.manage"], "delete": ["admission.manage"], "approve": ["admission.decide"], "export": ["report.export"]}},
    {"key": "students", "label": "Students & Guardians", "domain": "Students", "perms": {"view": ["student.view"], "create": ["student.create"], "update": ["student.edit", "guardian.manage"], "delete": ["student.lifecycle"], "export": ["report.export"], "extra": ["student.sensitive.view"]}},
    {"key": "enrollments", "label": "Enrollments & Promotions", "domain": "Students", "perms": {"view": ["student.view"], "create": ["enrollment.manage"], "update": ["enrollment.manage"], "approve": ["enrollment.promote"], "extra": ["enrollment.override_capacity"]}},
    {"key": "academic", "label": "Academic Structure", "domain": "Academics", "perms": {"view": ["academic.view"], "create": ["academic.configure"], "update": ["academic.configure"], "delete": ["academic.configure"]}},
    {"key": "timetables", "label": "Timetables & Rooms", "domain": "Academics", "perms": {"view": ["timetable.view"], "create": ["timetable.manage"], "update": ["timetable.manage"], "approve": ["timetable.publish"], "extra": ["timetable.override"]}},
    {"key": "attendance", "label": "Attendance", "domain": "Academics", "perms": {"view": ["attendance.view"], "create": ["attendance.record"], "update": ["attendance.record"], "approve": ["attendance.correct.approve"], "export": ["report.attendance"]}},
    {"key": "exams", "label": "Assessments & Grades", "domain": "Academics", "perms": {"view": ["result.view"], "create": ["assessment.manage", "score.enter"], "update": ["score.enter", "score.submit"], "approve": ["result.approve", "result.publish"], "export": ["reportcard.generate"], "manage": ["grading.configure"]}},
    {"key": "finance", "label": "Fees, Invoices & Payments", "domain": "Finance", "perms": {"view": ["invoice.view", "payment.view"], "create": ["invoice.manage", "payment.record"], "update": ["fee.configure", "invoice.issue"], "delete": ["invoice.void"], "approve": ["fee.approve", "payment.reverse.approve", "refund.approve", "adjustment.approve"], "export": ["report.finance"]}},
    {"key": "staff", "label": "Teachers & Staff", "domain": "Operations", "perms": {"view": ["staff.view"], "create": ["staff.manage"], "update": ["staff.manage", "assignment.manage"], "approve": ["leave.approve"], "extra": ["staff.documents.view"]}},
    {"key": "comms", "label": "Announcements & Alerts", "domain": "Operations", "perms": {"view": ["announcement.view"], "create": ["announcement.create"], "approve": ["announcement.publish"], "manage": ["notification.admin"]}},
    {"key": "documents", "label": "Documents & Certificates", "domain": "Operations", "perms": {"view": ["document.register.view"], "create": ["document.issue"], "delete": ["document.revoke"], "manage": ["template.manage"]}},
    {"key": "reports", "label": "Reports & Analytics", "domain": "Governance", "perms": {"view": ["report.enrolment", "report.attendance", "report.results", "report.finance"], "export": ["report.export"]}},
    {"key": "users", "label": "Users & RBAC", "domain": "Governance", "perms": {"view": ["user.view"], "create": ["user.manage"], "update": ["user.manage"], "delete": ["user.manage"], "manage": ["role.manage"]}},
    {"key": "settings", "label": "System Settings & Audit", "domain": "Governance", "perms": {"view": ["settings.view", "audit.view"], "update": ["settings.manage"], "export": ["audit.export"], "manage": ["finance.policy.manage"]}},
]
