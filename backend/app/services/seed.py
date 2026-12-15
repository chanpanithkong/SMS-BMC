import uuid
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rbac import PERMISSION_CATALOGUE, ROLE_DEFINITIONS
from app.core.security import generate_verification_code, hash_password
from app.models.academic import (
    AcademicYear,
    CalendarEvent,
    Classroom,
    ClassSubject,
    Enrollment,
    GradeLevel,
    SchoolClass,
    Staff,
    Subject,
    TeacherAssignment,
    Term,
    TimeSlot,
    TimetableEntry,
    TimetableVersion,
)
from app.models.attendance import AttendanceRecord, AttendanceSession, AttendanceStatus
from app.models.comms import Announcement, AnnouncementAudience, DocumentTemplate, IssuedDocument, Notification
from app.models.exam import (
    Assessment,
    AssessmentComponent,
    GradeBoundary,
    GradingScale,
    GradingScaleAssignment,
    ResultBatch,
    StudentScore,
    StudentSubjectResult,
)
from app.models.finance import (
    Concession,
    FeeCategory,
    FeeItem,
    FeeStructure,
    Invoice,
    InvoiceItem,
    Payment,
    PaymentAllocation,
)
from app.models.iam import (
    NumberingSequence,
    Permission,
    Role,
    RolePermission,
    School,
    Setting,
    User,
    UserRole,
)
from app.models.student import Admission, Guardian, Student, StudentGuardian
from app.services.domain_service import (
    calculate_weighted_result,
    next_document_number,
    post_double_entry_journal,
    write_audit_log,
)


async def seed_database(db: AsyncSession) -> None:
    # 1. Schools / Campuses
    existing_school = (await db.execute(select(School).where(School.code == "BMC-MAIN"))).scalar_one_or_none()
    if existing_school:
        return

    school = School(
        code="BMC-MAIN",
        name_en="BMC International School — Main Campus",
        name_km="សាលាអន្តរជាតិ ប៊ីអឹមស៊ី — សាខាធំ",
        name_zh="BMC 国际学校 — 主校区",
        address="No. 168 Norodom Blvd, Chamkarmon, Phnom Penh, Cambodia",
        phone="+855 23 888 168",
        email="admissions@bmc-school.edu.kh",
        website="https://bmc-school.edu.kh",
        timezone="Asia/Phnom_Penh",
        default_currency="USD",
    )
    campus2 = School(
        code="BMC-SSK",
        name_en="BMC International School — Sen Sok Campus",
        name_km="សាលាអន្តរជាតិ ប៊ីអឹមស៊ី — សាខាសែនសុខ",
        name_zh="BMC 国际学校 — 森速校区",
        address="Street 1928, Sen Sok, Phnom Penh, Cambodia",
        phone="+855 23 888 199",
        email="sensok@bmc-school.edu.kh",
        website="https://bmc-school.edu.kh/sensok",
        timezone="Asia/Phnom_Penh",
        default_currency="USD",
    )
    db.add_all([school, campus2])
    await db.flush()

    # 2. Permissions catalogue (95 permissions from Appendix B)
    perm_map: dict[str, Permission] = {}
    for code, module, desc, is_sens, _ in PERMISSION_CATALOGUE:
        p = (await db.execute(select(Permission).where(Permission.code == code))).scalar_one_or_none()
        if not p:
            p = Permission(code=code, module=module, description=desc, is_sensitive=is_sens)
            db.add(p)
            await db.flush()
        perm_map[code] = p

    # 3. Roles (9 SRS roles)
    role_map: dict[str, Role] = {}
    for rdef in ROLE_DEFINITIONS:
        r = Role(
            school_id=school.id,
            code=rdef["code"],
            name_en=rdef["name_en"],
            name_km=rdef["name_km"],
            is_system=rdef["is_system"],
            is_active=True,
            default_scope=rdef["default_scope"],
        )
        db.add(r)
        await db.flush()
        role_map[rdef["code"]] = r

    for code, _mod, _desc, _sens, default_roles in PERMISSION_CATALOGUE:
        p = perm_map[code]
        for rcode in default_roles:
            if rcode in role_map:
                db.add(RolePermission(role_id=role_map[rcode].id, permission_id=p.id))
    await db.flush()

    # 4. Settings & Numbering Sequences
    default_settings = [
        ("school.exchange_rate_khr", {"rate": 4100}),
        ("attendance.mode", {"mode": "DAILY", "edit_window_days": 2, "threshold_percent": 85}),
        ("enrollment.capacity_policy", {"mode": "WARN"}),
        ("grading.show_rank", {"enabled": False}),
        ("finance.approval_threshold_usd", {"amount": 500}),
        ("portal.student_finance_visible", {"enabled": True}),
    ]
    for k, v in default_settings:
        db.add(Setting(school_id=school.id, key=k, value=v, effective_from=date(2026, 1, 1)))
    await db.flush()

    # 5. Staff Profiles
    staff_specs = [
        ("STF-2026-0001", "Vannak", "Chhem", "វណ្ណៈ", "ឆែម", "MALE", "School Director", "Executive", False),
        ("STF-2026-0002", "Sovann", "Keo", "សុវណ្ណ", "កែវ", "FEMALE", "Academic Administrator", "Academics", True),
        ("STF-2026-0003", "Bopha", "Meas", "បុប្ផា", "មាស", "FEMALE", "Registrar", "Admissions", False),
        ("STF-2026-0004", "Dara", "Phan", "ដារ៉ា", "ផាន់", "MALE", "Senior Mathematics Teacher", "Mathematics", True),
        ("STF-2026-0005", "Sreymom", "Ly", "ស្រីមុំ", "លី", "FEMALE", "English & Literature Teacher", "Languages", True),
        ("STF-2026-0006", "Rithy", "Nouv", "រិទ្ធី", "នូវ", "MALE", "Chief Accountant", "Finance", False),
        ("STF-2026-0007", "Channary", "Ouk", "ចាន់ណារី", "អ៊ុក", "FEMALE", "HR Officer", "Human Resources", False),
        ("STF-2026-0008", "Piseth", "Heng", "ពិសិដ្ឋ", "ហេង", "MALE", "Science Teacher", "Science", True),
    ]
    staff_list: list[Staff] = []
    for num, fn, ln, fnk, lnk, gen, pos, dept, teach in staff_specs:
        st = Staff(
            school_id=school.id,
            staff_number=num,
            first_name_en=fn,
            last_name_en=ln,
            first_name_km=fnk,
            last_name_km=lnk,
            gender=gen,
            phone="+855 12 345 678",
            email=f"{fn.lower()}.{ln.lower()}@bmc-school.edu.kh",
            position=pos,
            department=dept,
            is_teaching_eligible=teach,
            employment_status="ACTIVE",
            start_date=date(2024, 8, 1),
        )
        db.add(st)
        staff_list.append(st)
    await db.flush()

    # 6. Academic Years, Terms, Grade Levels, Classrooms, Subjects, Classes
    ay_prev = AcademicYear(
        school_id=school.id, name="2025-2026", start_date=date(2025, 9, 1), end_date=date(2026, 6, 30), status="CLOSED", is_current=False
    )
    ay_curr = AcademicYear(
        school_id=school.id, name="2026-2027", start_date=date(2026, 9, 1), end_date=date(2027, 6, 30), status="OPEN", is_current=True
    )
    db.add_all([ay_prev, ay_curr])
    await db.flush()

    term1 = Term(academic_year_id=ay_curr.id, name_en="Term 1", name_km="ឆមាសទី ១", sequence=1, start_date=date(2026, 9, 1), end_date=date(2026, 12, 20))
    term2 = Term(academic_year_id=ay_curr.id, name_en="Term 2", name_km="ឆមាសទី ២", sequence=2, start_date=date(2027, 1, 5), end_date=date(2027, 3, 31))
    term3 = Term(academic_year_id=ay_curr.id, name_en="Term 3", name_km="ឆមាសទី ៣", sequence=3, start_date=date(2027, 4, 15), end_date=date(2027, 6, 30))
    db.add_all([term1, term2, term3])
    await db.flush()

    grade_levels: list[GradeLevel] = []
    for idx, gnum in enumerate([7, 8, 9, 10, 11, 12], start=1):
        gl = GradeLevel(
            school_id=school.id,
            code=f"G{gnum}",
            name_en=f"Grade {gnum}",
            name_km=f"ថ្នាក់ទី {gnum}",
            sequence=idx,
            stage="LOWER_SECONDARY" if gnum <= 9 else "UPPER_SECONDARY",
        )
        db.add(gl)
        grade_levels.append(gl)
    await db.flush()

    rooms: list[Classroom] = []
    for code, name, cap, rtype in [
        ("R-101", "Room 101 — Main Wing", 40, "CLASSROOM"),
        ("R-102", "Room 102 — Main Wing", 40, "CLASSROOM"),
        ("R-201", "Room 201 — Science Lab", 35, "LAB"),
        ("R-202", "Room 202 — IT Studio", 35, "COMPUTER_LAB"),
    ]:
        rm = Classroom(school_id=school.id, code=code, name=name, capacity=cap, room_type=rtype)
        db.add(rm)
        rooms.append(rm)
    await db.flush()

    subjects: list[Subject] = []
    for code, nen, nkm, stype in [
        ("MATH", "Mathematics", "គណិតវិទ្យា", "CORE"),
        ("ENG", "English Literature", "ភាសាអង់គ្លេស", "CORE"),
        ("KHM", "Khmer Literature", "ភាសាខ្មែរ", "CORE"),
        ("SCI", "General Science", "វិទ្យាសាស្ត្រ", "CORE"),
        ("ICT", "Information Technology", "ព័ត៌មានវិទ្យា", "ELECTIVE"),
    ]:
        s = Subject(school_id=school.id, code=code, name_en=nen, name_km=nkm, subject_type=stype)
        db.add(s)
        subjects.append(s)
    await db.flush()

    classes: list[SchoolClass] = []
    for idx, (gl, cname, hr_staff, rm) in enumerate([
        (grade_levels[0], "Grade 7-A", staff_list[3], rooms[0]),
        (grade_levels[0], "Grade 7-B", staff_list[4], rooms[1]),
        (grade_levels[1], "Grade 8-A", staff_list[7], rooms[2]),
        (grade_levels[2], "Grade 9-A", staff_list[3], rooms[3]),
    ]):
        sc = SchoolClass(
            school_id=school.id,
            academic_year_id=ay_curr.id,
            grade_level_id=gl.id,
            name=cname,
            capacity=40,
            homeroom_staff_id=hr_staff.id,
            default_classroom_id=rm.id,
        )
        db.add(sc)
        classes.append(sc)
    await db.flush()

    class_subjects: list[ClassSubject] = []
    for sc in classes:
        for subj in subjects:
            cs = ClassSubject(class_id=sc.id, subject_id=subj.id, weekly_periods=4, counts_toward_average=True, coefficient=Decimal("1.00"))
            db.add(cs)
            class_subjects.append(cs)
    await db.flush()

    # Assign teachers to class_subjects (staff_list[3]=Dara Math/ICT, staff_list[4]=Sreymom Eng/Khm, staff_list[7]=Piseth Sci)
    for cs in class_subjects:
        subj = next(s for s in subjects if s.id == cs.subject_id)
        t_staff = staff_list[3] if subj.code in ("MATH", "ICT") else (staff_list[4] if subj.code in ("ENG", "KHM") else staff_list[7])
        db.add(TeacherAssignment(class_subject_id=cs.id, staff_id=t_staff.id, role="MAIN", start_date=date(2026, 9, 1)))
    await db.flush()

    # 7. Time Slots & Published Timetable
    time_slots: list[TimeSlot] = []
    for day in range(1, 6):
        for idx, (lbl, st_t, en_t) in enumerate([
            ("Period 1", time(7, 30), time(8, 30)),
            ("Period 2", time(8, 40), time(9, 40)),
            ("Period 3", time(10, 0), time(11, 0)),
        ]):
            ts = TimeSlot(academic_year_id=ay_curr.id, label=lbl, day_of_week=day, start_time=st_t, end_time=en_t, slot_type="LESSON")
            db.add(ts)
            time_slots.append(ts)
    await db.flush()

    tt_ver = TimetableVersion(
        school_id=school.id,
        academic_year_id=ay_curr.id,
        name="2026-2027 Term 1 Master Timetable",
        effective_from=date(2026, 9, 1),
        status="PUBLISHED",
        published_at=datetime.now(timezone.utc),
    )
    db.add(tt_ver)
    await db.flush()

    # Populate sample conflict-free timetable entries for Grade 7-A
    g7a_cs = [cs for cs in class_subjects if cs.class_id == classes[0].id]
    for d_idx in range(5):
        for p_idx in range(3):
            cs = g7a_cs[(d_idx + p_idx) % len(g7a_cs)]
            ts = time_slots[d_idx * 3 + p_idx]
            subj = next(s for s in subjects if s.id == cs.subject_id)
            t_staff = staff_list[3] if subj.code in ("MATH", "ICT") else (staff_list[4] if subj.code in ("ENG", "KHM") else staff_list[7])
            db.add(
                TimetableEntry(
                    timetable_version_id=tt_ver.id,
                    class_id=classes[0].id,
                    class_subject_id=cs.id,
                    staff_id=t_staff.id,
                    classroom_id=rooms[0].id,
                    time_slot_id=ts.id,
                    day_of_week=ts.day_of_week,
                    start_time=ts.start_time,
                    end_time=ts.end_time,
                )
            )
    await db.flush()

    # Calendar Events
    db.add_all([
        CalendarEvent(school_id=school.id, academic_year_id=ay_curr.id, title_en="Term 1 Orientation Day", title_km="ថ្ងៃណែនាំឆមាសទី ១", start_date=date(2026, 9, 1), end_date=date(2026, 9, 1), event_type="EVENT", affects_attendance=False, visibility="ALL"),
        CalendarEvent(school_id=school.id, academic_year_id=ay_curr.id, title_en="Pchum Ben Holiday", title_km="បុណ្យភ្ជុំបិណ្ឌ", start_date=date(2026, 10, 10), end_date=date(2026, 10, 12), event_type="HOLIDAY", affects_attendance=True, visibility="ALL"),
        CalendarEvent(school_id=school.id, academic_year_id=ay_curr.id, title_en="Term 1 Final Examinations", title_km="ការប្រឡងបញ្ចប់ឆមាសទី ១", start_date=date(2026, 12, 10), end_date=date(2026, 12, 18), event_type="EXAM_PERIOD", affects_attendance=False, visibility="ALL"),
    ])
    await db.flush()

    # 8. Guardians & Students (Latin + Khmer names)
    guardian_specs = [
        ("Sokha Sok", "សុខា សុខ", "+855 12 811 001", "sokha.sok@example.com", "Business Owner"),
        ("Sopheak Chan", "សុភ័ក្រ ចាន់", "+855 12 811 002", "sopheak.chan@example.com", "Engineer"),
        ("Maly Kim", "ម៉ាលី គីម", "+855 12 811 003", "maly.kim@example.com", "Doctor"),
        ("Vireak Lim", "វីរៈ លឹម", "+855 12 811 004", "vireak.lim@example.com", "Banker"),
    ]
    guardians: list[Guardian] = []
    for gen_n, km_n, ph, em, occ in guardian_specs:
        g = Guardian(school_id=school.id, full_name_en=gen_n, full_name_km=km_n, phone_primary=ph, email=em, occupation=occ, preferred_language="km")
        db.add(g)
        guardians.append(g)
    await db.flush()

    student_specs = [
        ("Sok", "Dara", "សុខ", "ដារ៉ា", date(2013, 3, 2), "MALE", 0, 0),
        ("Chan", "Sopheap", "ចាន់", "សុភាព", date(2013, 5, 14), "FEMALE", 1, 0),
        ("Kim", "Sreypov", "គីម", "ស្រីពៅ", date(2013, 8, 22), "FEMALE", 2, 0),
        ("Lim", "Ratanak", "លឹម", "រតនៈ", date(2013, 1, 19), "MALE", 3, 0),
        ("Sok", "Nita", "សុខ", "នីតា", date(2012, 11, 5), "FEMALE", 0, 2),
        ("Vong", "Kosal", "វង្ស", "កុសល", date(2013, 4, 11), "MALE", 1, 1),
        ("Chea", "Monika", "ជា", "ម៉ូនីកា", date(2012, 7, 29), "FEMALE", 2, 2),
        ("Pech", "Vicheka", "ពេជ្រ", "វិច្ឆិកា", date(2011, 9, 17), "MALE", 3, 3),
    ]
    students: list[Student] = []
    enrollments: list[Enrollment] = []
    for fn, ln, fnk, lnk, dob, gen, g_idx, c_idx in student_specs:
        s_num = await next_document_number(db, school.id, "STUDENT", "2026")
        st = Student(
            school_id=school.id,
            student_number=s_num,
            first_name_en=fn,
            last_name_en=ln,
            first_name_km=fnk,
            last_name_km=lnk,
            date_of_birth=dob,
            gender=gen,
            nationality="Cambodian",
            address="Phnom Penh, Cambodia",
            status="ENROLLED",
            medical_notes="No known allergies (Confidential)",
            status_changed_at=date(2026, 9, 1),
        )
        db.add(st)
        await db.flush()
        students.append(st)

        db.add(
            StudentGuardian(
                student_id=st.id,
                guardian_id=guardians[g_idx].id,
                relationship="FATHER" if g_idx % 2 == 0 else "MOTHER",
                is_primary_contact=True,
                is_emergency_contact=True,
                is_financially_responsible=True,
                portal_access=True,
                pickup_authorised=True,
                valid_from=date(2026, 9, 1),
            )
        )

        enr = Enrollment(
            school_id=school.id,
            student_id=st.id,
            class_id=classes[c_idx].id,
            academic_year_id=ay_curr.id,
            start_date=date(2026, 9, 1),
            status="ACTIVE",
        )
        db.add(enr)
        await db.flush()
        enrollments.append(enr)

    # Sample Admissions
    for idx, (fn, ln, fnk, lnk, status) in enumerate([
        ("Tep", "Sovannara", "ទេព", "សុវណ្ណារ៉ា", "SUBMITTED"),
        ("Ly", "Kanya", "លី", "កញ្ញា", "ACCEPTED"),
        ("Heng", "Vuthy", "ហេង", "វុទ្ធី", "UNDER_REVIEW"),
    ]):
        app_no = await next_document_number(db, school.id, "ADMISSION", "2026")
        db.add(
            Admission(
                school_id=school.id,
                application_number=app_no,
                academic_year_id=ay_curr.id,
                grade_level_id=grade_levels[0].id,
                first_name_en=fn,
                last_name_en=ln,
                first_name_km=fnk,
                last_name_km=lnk,
                date_of_birth=date(2014, 2, 10 + idx),
                gender="FEMALE" if idx == 1 else "MALE",
                previous_school="Phnom Penh Primary School",
                guardian_details={"full_name_en": f"Parent of {fn}", "phone_primary": f"+855 12 900 10{idx}", "relationship": "FATHER"},
                status=status,
            )
        )
    await db.flush()

    # 9. Users (all 9 roles, password: Password123!)
    pw_hash = hash_password("Password123!")
    user_specs = [
        ("sysadmin", "System Administrator", "sysadmin@bmc-school.edu.kh", "SYSADMIN", None, None, None),
        ("director", "Vannak Chhem (Director)", "director@bmc-school.edu.kh", "DIRECTOR", staff_list[0].id, None, None),
        ("acadadmin", "Sovann Keo (Academic Admin)", "acadadmin@bmc-school.edu.kh", "ACADADMIN", staff_list[1].id, None, None),
        ("registrar", "Bopha Meas (Registrar)", "registrar@bmc-school.edu.kh", "REGISTRAR", staff_list[2].id, None, None),
        ("teacher", "Dara Phan (Teacher)", "teacher@bmc-school.edu.kh", "TEACHER", staff_list[3].id, None, None),
        ("accountant", "Rithy Nouv (Accountant)", "accountant@bmc-school.edu.kh", "ACCOUNTANT", staff_list[5].id, None, None),
        ("hr", "Channary Ouk (HR Officer)", "hr@bmc-school.edu.kh", "HR", staff_list[6].id, None, None),
        ("student", "Sok Dara (Student)", "student@bmc-school.edu.kh", "STUDENT", None, None, students[0].id),
        ("guardian", "Sokha Sok (Guardian)", "guardian@bmc-school.edu.kh", "GUARDIAN", None, guardians[0].id, None),
    ]
    user_map: dict[str, User] = {}
    for uname, dname, email, rcode, sid, gid, stuid in user_specs:
        u = User(
            school_id=school.id,
            username=uname,
            display_name=dname,
            email=email,
            password_hash=pw_hash,
            status="ACTIVE",
            preferred_language="en",
            staff_id=sid,
            guardian_id=gid,
            student_id=stuid,
        )
        db.add(u)
        await db.flush()
        db.add(UserRole(user_id=u.id, role_id=role_map[rcode].id, reason="Initial system seed"))
        user_map[uname] = u
    await db.flush()

    # 10. Attendance Statuses & Sample Sessions
    att_p = AttendanceStatus(school_id=school.id, code="P", label_en="Present", label_km="វត្តមាន", counts_as_attended=True, counts_as_eligible=True, requires_reason=False, colour="success")
    att_l = AttendanceStatus(school_id=school.id, code="L", label_en="Late", label_km="យឺត", counts_as_attended=True, counts_as_eligible=True, requires_reason=False, colour="warning")
    att_a = AttendanceStatus(school_id=school.id, code="A", label_en="Absent", label_km="អវត្តមាន", counts_as_attended=False, counts_as_eligible=True, requires_reason=False, colour="danger")
    att_e = AttendanceStatus(school_id=school.id, code="E", label_en="Excused", label_km="មានច្បាប់", counts_as_attended=False, counts_as_eligible=False, requires_reason=True, colour="info")
    db.add_all([att_p, att_l, att_a, att_e])
    await db.flush()

    today = date.today()
    g7a_enrs = [e for e in enrollments if e.class_id == classes[0].id]
    for days_ago in range(14, 0, -1):
        d = today - timedelta(days=days_ago)
        if d.weekday() >= 5:
            continue
        sess = AttendanceSession(
            school_id=school.id,
            class_id=classes[0].id,
            session_date=d,
            session_type="DAILY",
            status="SUBMITTED",
            recorded_by=user_map["teacher"].id,
            submitted_at=datetime.now(timezone.utc),
        )
        db.add(sess)
        await db.flush()
        for idx, enr in enumerate(g7a_enrs):
            st_obj = att_p if (days_ago + idx) % 7 != 0 else (att_l if idx % 2 == 0 else att_e)
            db.add(AttendanceRecord(attendance_session_id=sess.id, student_id=enr.student_id, enrollment_id=enr.id, status_id=st_obj.id))
    await db.flush()

    # 11. Grading Scale, Components, Assessments & Published Term 1 Results
    gscale = GradingScale(school_id=school.id, name="Standard A-F Scale", version_no=1, status="ACTIVE", pass_mark=Decimal("50.00"))
    db.add(gscale)
    await db.flush()

    boundary_specs = [
        (Decimal("90.00"), Decimal("100.00"), "A", "ល្អប្រសើរ", Decimal("4.00"), True, 1),
        (Decimal("80.00"), Decimal("89.99"), "B+", "ល្អណាស់", Decimal("3.50"), True, 2),
        (Decimal("70.00"), Decimal("79.99"), "B", "ល្អ", Decimal("3.00"), True, 3),
        (Decimal("60.00"), Decimal("69.99"), "C", "ល្អបង្គួរ", Decimal("2.00"), True, 4),
        (Decimal("50.00"), Decimal("59.99"), "D", "មធ្យម", Decimal("1.00"), True, 5),
        (Decimal("0.00"), Decimal("49.99"), "F", "ធ្លាក់", Decimal("0.00"), False, 6),
    ]
    boundaries_dicts = []
    for lo, hi, len_l, lkm_l, gp, is_p, so in boundary_specs:
        db.add(GradeBoundary(grading_scale_id=gscale.id, min_percent=lo, max_percent=hi, grade_label_en=len_l, grade_label_km=lkm_l, grade_point=gp, is_pass=is_p, sort_order=so))
        boundaries_dicts.append({"min_percent": lo, "max_percent": hi, "grade_label_en": len_l, "grade_label_km": lkm_l, "grade_point": gp, "is_pass": is_p})
    for gl in grade_levels:
        db.add(GradingScaleAssignment(academic_year_id=ay_curr.id, grade_level_id=gl.id, grading_scale_id=gscale.id))
    await db.flush()

    comp_cw = AssessmentComponent(school_id=school.id, academic_year_id=ay_curr.id, term_id=term1.id, grade_level_id=grade_levels[0].id, name_en="Coursework", name_km="កិច្ចការសិក្សា", weight_percent=Decimal("30.00"), calculation_method="AVERAGE_OF_PERCENT", sort_order=1)
    comp_mid = AssessmentComponent(school_id=school.id, academic_year_id=ay_curr.id, term_id=term1.id, grade_level_id=grade_levels[0].id, name_en="Midterm Exam", name_km="ប្រឡងពាក់កណ្តាលឆមាស", weight_percent=Decimal("30.00"), calculation_method="AVERAGE_OF_PERCENT", sort_order=2)
    comp_fin = AssessmentComponent(school_id=school.id, academic_year_id=ay_curr.id, term_id=term1.id, grade_level_id=grade_levels[0].id, name_en="Final Exam", name_km="ប្រឡងបញ្ចប់ឆមាស", weight_percent=Decimal("40.00"), calculation_method="AVERAGE_OF_PERCENT", sort_order=3)
    db.add_all([comp_cw, comp_mid, comp_fin])
    await db.flush()

    # Publish Math & English results for Grade 7-A
    for cs_idx in range(2):
        cs = g7a_cs[cs_idx]
        a_cw = Assessment(school_id=school.id, class_subject_id=cs.id, term_id=term1.id, assessment_component_id=comp_cw.id, name="Quiz & Homework", max_score=Decimal("100.00"))
        a_mid = Assessment(school_id=school.id, class_subject_id=cs.id, term_id=term1.id, assessment_component_id=comp_mid.id, name="Midterm Paper", max_score=Decimal("100.00"))
        a_fin = Assessment(school_id=school.id, class_subject_id=cs.id, term_id=term1.id, assessment_component_id=comp_fin.id, name="Final Paper", max_score=Decimal("100.00"))
        db.add_all([a_cw, a_mid, a_fin])
        await db.flush()

        batch = ResultBatch(
            school_id=school.id,
            class_subject_id=cs.id,
            term_id=term1.id,
            status="PUBLISHED",
            submitted_by=user_map["teacher"].id,
            submitted_at=datetime.now(timezone.utc),
            reviewed_by=user_map["acadadmin"].id,
            reviewed_at=datetime.now(timezone.utc),
            approved_by=user_map["director"].id,
            approved_at=datetime.now(timezone.utc),
            published_by=user_map["acadadmin"].id,
            published_at=datetime.now(timezone.utc),
            current_version=1,
        )
        db.add(batch)
        await db.flush()

        for s_idx, enr in enumerate(g7a_enrs):
            sc1 = Decimal(str(82 + (s_idx * 3) % 15))
            sc2 = Decimal(str(76 + (s_idx * 4) % 18))
            sc3 = Decimal(str(80 + (s_idx * 5) % 16))
            db.add_all([
                StudentScore(assessment_id=a_cw.id, student_id=enr.student_id, enrollment_id=enr.id, score=sc1, entered_by=user_map["teacher"].id),
                StudentScore(assessment_id=a_mid.id, student_id=enr.student_id, enrollment_id=enr.id, score=sc2, entered_by=user_map["teacher"].id),
                StudentScore(assessment_id=a_fin.id, student_id=enr.student_id, enrollment_id=enr.id, score=sc3, entered_by=user_map["teacher"].id),
            ])
            calc = calculate_weighted_result(
                [
                    {"component_id": comp_cw.id, "name": "Coursework", "weight_percent": Decimal("30.00"), "calculation_method": "AVERAGE_OF_PERCENT", "scores": [{"score": sc1, "max_score": Decimal("100.00")}]},
                    {"component_id": comp_mid.id, "name": "Midterm Exam", "weight_percent": Decimal("30.00"), "calculation_method": "AVERAGE_OF_PERCENT", "scores": [{"score": sc2, "max_score": Decimal("100.00")}]},
                    {"component_id": comp_fin.id, "name": "Final Exam", "weight_percent": Decimal("40.00"), "calculation_method": "AVERAGE_OF_PERCENT", "scores": [{"score": sc3, "max_score": Decimal("100.00")}]},
                ],
                boundaries_dicts,
            )
            db.add(
                StudentSubjectResult(
                    result_batch_id=batch.id,
                    student_id=enr.student_id,
                    version_no=1,
                    component_breakdown=calc["component_breakdown"],
                    final_percent=calc["final_percent"],
                    grade_label_en=calc["grade_label_en"],
                    grade_label_km=calc["grade_label_km"],
                    grade_point=calc["grade_point"],
                    is_pass=calc["is_pass"],
                    grading_scale_id=gscale.id,
                    rule_snapshot={"scale": gscale.name, "version": 1},
                    is_current=True,
                )
            )
    await db.flush()

    # 12. Finance: Fee Categories, Fee Structure, Concessions, 12 Months of Invoices, Payments & Journals
    cat_tuition = FeeCategory(school_id=school.id, code="TUITION", name_en="Tuition Fee", name_km="ថ្លៃសិក្សា")
    cat_reg = FeeCategory(school_id=school.id, code="REG", name_en="Registration Fee", name_km="ថ្លៃចុះឈ្មោះ")
    cat_tech = FeeCategory(school_id=school.id, code="LAB", name_en="Lab & Technology Fee", name_km="ថ្លៃបន្ទប់ពិសោធន៍")
    db.add_all([cat_tuition, cat_reg, cat_tech])
    await db.flush()

    fstruct = FeeStructure(
        school_id=school.id,
        academic_year_id=ay_curr.id,
        grade_level_id=grade_levels[0].id,
        name="Secondary Tuition Schedule 2026-2027",
        version_no=1,
        status="ACTIVE",
        approved_by=user_map["director"].id,
        approved_at=datetime.now(timezone.utc),
    )
    db.add(fstruct)
    await db.flush()

    fi_tuition = FeeItem(fee_structure_id=fstruct.id, fee_category_id=cat_tuition.id, description="Term Tuition Fee", amount=Decimal("450.00"), currency="USD", billing_frequency="TERM", term_id=term1.id, due_date=date(2026, 9, 15))
    fi_lab = FeeItem(fee_structure_id=fstruct.id, fee_category_id=cat_tech.id, description="Science & ICT Lab Fee", amount=Decimal("50.00"), currency="USD", billing_frequency="TERM", term_id=term1.id, due_date=date(2026, 9, 15))
    db.add_all([fi_tuition, fi_lab])
    await db.flush()

    conc_sib = Concession(school_id=school.id, code="SIB10", name="Sibling Discount 10%", concession_type="DISCOUNT", calculation="PERCENT", value=Decimal("10.00"), applicable_categories=[str(cat_tuition.id)])
    db.add(conc_sib)
    await db.flush()

    # Seed 12 months of invoices, payments, and double-entry journals for rich dashboard charts
    methods = ["KHQR", "BANK_TRANSFER", "CASH", "CARD"]
    for m_offset in range(11, -1, -1):
        ref_date = today - timedelta(days=m_offset * 28)
        stu = students[m_offset % len(students)]
        inv_no = await next_document_number(db, school.id, "INVOICE", str(ref_date.year))
        amt = Decimal("500.00") if m_offset % 2 == 0 else Decimal("450.00")
        inv = Invoice(
            school_id=school.id,
            invoice_number=inv_no,
            student_id=stu.id,
            academic_year_id=ay_curr.id,
            term_id=term1.id,
            issue_date=ref_date,
            due_date=ref_date + timedelta(days=15),
            currency="USD",
            total_amount=amt,
            status="PAID" if m_offset > 1 else ("PARTIALLY_PAID" if m_offset == 1 else "ISSUED"),
        )
        db.add(inv)
        await db.flush()
        db.add(
            InvoiceItem(
                invoice_id=inv.id,
                student_id=stu.id,
                fee_item_id=fi_tuition.id,
                fee_category_id=cat_tuition.id,
                description=f"Tuition Fee ({ref_date.strftime('%b %Y')})",
                billing_period_key=f"{ref_date.year}-M{ref_date.month:02d}",
                quantity=Decimal("1.00"),
                unit_amount=amt,
                concession_amount=Decimal("0.00"),
                line_total=amt,
            )
        )
        await post_double_entry_journal(
            db,
            school_id=school.id,
            reference_type="INVOICE",
            reference_id=inv.id,
            description=f"Invoice {inv_no} issued for {stu.first_name_en} {stu.last_name_en}",
            entry_date=ref_date,
            posted_by=user_map["accountant"].id,
            lines=[
                {"account_code": "1200", "account_name": "Accounts Receivable — Tuition", "debit": amt, "credit": Decimal("0.00")},
                {"account_code": "4000", "account_name": "Tuition & Academic Fee Revenue", "debit": Decimal("0.00"), "credit": amt},
            ],
        )

        if m_offset >= 1:
            pay_amt = amt if m_offset > 1 else Decimal("250.00")
            rct_no = await next_document_number(db, school.id, "RECEIPT", str(ref_date.year))
            pay = Payment(
                school_id=school.id,
                receipt_number=rct_no,
                student_id=stu.id,
                payer_name=guardians[m_offset % len(guardians)].full_name_en,
                amount=pay_amt,
                currency="USD",
                payment_date=ref_date + timedelta(days=2),
                method=methods[m_offset % len(methods)],
                external_reference=f"REF-{ref_date.year}{m_offset:03d}",
                status="POSTED",
                recorded_by=user_map["accountant"].id,
            )
            db.add(pay)
            await db.flush()
            db.add(PaymentAllocation(payment_id=pay.id, invoice_id=inv.id, amount=pay_amt, status="ACTIVE", allocated_by=user_map["accountant"].id))
            await post_double_entry_journal(
                db,
                school_id=school.id,
                reference_type="PAYMENT",
                reference_id=pay.id,
                description=f"Payment {rct_no} received via {pay.method}",
                entry_date=pay.payment_date,
                posted_by=user_map["accountant"].id,
                lines=[
                    {"account_code": "1010", "account_name": "Cash & Bank Settlements", "debit": pay_amt, "credit": Decimal("0.00")},
                    {"account_code": "1200", "account_name": "Accounts Receivable — Tuition", "debit": Decimal("0.00"), "credit": pay_amt},
                ],
            )

    # 13. Announcements, Document Templates, Issued Documents & Notifications
    ann1 = Announcement(
        school_id=school.id,
        title_en="2026-2027 Term 1 Report Cards Published",
        title_km="ព្រឹត្តិបត្រពិន្ទុឆមាសទី ១ ឆ្នាំសិក្សា ២០២៦-២០២៧ ត្រូវបានផ្សព្វផ្សាយ",
        body_en="Parents and students can now view and download official Term 1 report cards directly from the Parent & Student Portal.",
        body_km="មាតាបិតា និងសិស្សអាចចូលមើល និងទាញយកព្រឹត្តិបត្រពិន្ទុផ្លូវការនៅក្នុងប្រព័ន្ធផតថល។",
        priority="HIGH",
        status="PUBLISHED",
        publish_at=datetime.now(timezone.utc),
        author_id=user_map["director"].id,
    )
    ann2 = Announcement(
        school_id=school.id,
        title_en="Admissions Open for Academic Year 2027-2028",
        title_km="បើកទទួលពាក្យចុះឈ្មោះសិស្សថ្មី ឆ្នាំសិក្សា ២០២៧-២០២៨",
        body_en="Early-bird applications for Grades 7 through 12 are now open online. Sibling discounts of 10% apply automatically upon approval.",
        body_km="ការដាក់ពាក្យចុះឈ្មោះសម្រាប់ថ្នាក់ទី ៧ ដល់ទី ១២ បានបើកហើយ។",
        priority="NORMAL",
        status="PUBLISHED",
        publish_at=datetime.now(timezone.utc),
        author_id=user_map["registrar"].id,
    )
    db.add_all([ann1, ann2])
    await db.flush()
    db.add_all([
        AnnouncementAudience(announcement_id=ann1.id, audience_type="ALL"),
        AnnouncementAudience(announcement_id=ann2.id, audience_type="ALL"),
    ])

    tpl = DocumentTemplate(
        school_id=school.id,
        template_type="ENROLMENT_CERT",
        language="en",
        version_no=1,
        html_content="<h1>Certificate of Enrolment</h1><p>{{student_name}}</p>",
        status="ACTIVE",
        activated_by=user_map["registrar"].id,
        activated_at=datetime.now(timezone.utc),
    )
    db.add(tpl)
    await db.flush()

    cert_serial = await next_document_number(db, school.id, "CERTIFICATE", "2026")
    db.add(
        IssuedDocument(
            school_id=school.id,
            serial_number=cert_serial,
            document_type="ENROLMENT_CERT",
            student_id=students[0].id,
            template_id=tpl.id,
            source_ref={"academic_year": "2026-2027"},
            verification_code=generate_verification_code(cert_serial),
            status="VALID",
            issued_by=user_map["registrar"].id,
        )
    )

    for uname in ("director", "acadadmin", "accountant", "guardian"):
        db.add(
            Notification(
                school_id=school.id,
                recipient_user_id=user_map[uname].id,
                event_type="SYSTEM_WELCOME",
                title="Term 1 Results & Fee Statements Ready",
                body="All Term 1 report cards and fee statements have been published and reconciled.",
                link_path="/dashboard" if uname != "guardian" else "/portal",
                dedupe_key=f"seed-welcome-{uname}",
            )
        )

    await write_audit_log(
        db,
        school_id=school.id,
        actor_user_id=user_map["sysadmin"].id,
        actor_name="System Seeder",
        actor_roles=["SYSADMIN"],
        action="system.seed",
        entity_type="school",
        entity_id=school.id,
        changes={"status": "initialized"},
    )
    await db.commit()
