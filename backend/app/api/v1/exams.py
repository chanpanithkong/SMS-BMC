import uuid
from datetime import date, datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_scoped_student_ids, require_permission
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.academic import ClassSubject, Enrollment, SchoolClass, Subject, Term
from app.models.attendance import AttendanceRecord, AttendanceSession, AttendanceStatus
from app.models.exam import (
    Assessment,
    AssessmentComponent,
    GradeBoundary,
    GradeCorrectionRequest,
    GradingScale,
    ResultBatch,
    StudentScore,
    StudentSubjectResult,
)
from app.models.iam import School
from app.models.student import Student
from app.services.domain_service import (
    calculate_attendance_rate,
    calculate_weighted_result,
    enforce_segregation_of_duties,
    write_audit_log,
)
from app.services.pdf_service import build_report_card_pdf

router = APIRouter(tags=["Examinations & Grades"])


class ScoreItemIn(BaseModel):
    student_id: uuid.UUID
    score: Decimal | None = None
    special_code: str | None = None


class ScoreBatchUpsert(BaseModel):
    scores: list[ScoreItemIn]


class AssessmentCreate(BaseModel):
    class_subject_id: uuid.UUID
    term_id: uuid.UUID
    assessment_component_id: uuid.UUID
    name: str
    assessment_date: date = date.today()
    max_score: Decimal = Decimal("100.00")


class BatchIdsIn(BaseModel):
    batch_ids: list[uuid.UUID]


class ReturnBatchIn(BaseModel):
    reason: str


class GradeCorrectionCreate(BaseModel):
    student_score_id: uuid.UUID | None = None
    result_batch_id: uuid.UUID
    student_id: uuid.UUID
    new_value: str
    reason: str


class GradeCorrectionDecision(BaseModel):
    decision: str  # APPROVED, REJECTED
    note: str | None = None


@router.get("/grading-scales")
async def list_grading_scales(
    principal: Principal = Depends(require_permission("result.view", "grading.configure")),
    db: AsyncSession = Depends(get_db),
):
    scales = (await db.execute(select(GradingScale).where(GradingScale.school_id == principal.school_id).order_by(GradingScale.version_no.desc()))).scalars().all()
    out = []
    for sc in scales:
        bounds = (await db.execute(select(GradeBoundary).where(GradeBoundary.grading_scale_id == sc.id).order_by(GradeBoundary.sort_order))).scalars().all()
        out.append({
            "id": str(sc.id),
            "name": sc.name,
            "version_no": sc.version_no,
            "status": sc.status,
            "pass_mark": float(sc.pass_mark),
            "boundaries": [
                {"min_percent": float(b.min_percent), "max_percent": float(b.max_percent), "grade_label_en": b.grade_label_en, "grade_label_km": b.grade_label_km, "grade_point": float(b.grade_point) if b.grade_point is not None else None, "is_pass": b.is_pass}
                for b in bounds
            ],
        })
    return out


@router.get("/assessments")
async def list_assessments(
    class_subject_id: uuid.UUID | None = None,
    term_id: uuid.UUID | None = None,
    principal: Principal = Depends(require_permission("result.view", "assessment.manage", "score.enter")),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Assessment, ClassSubject, SchoolClass, Subject, AssessmentComponent)
        .join(ClassSubject, ClassSubject.id == Assessment.class_subject_id)
        .join(SchoolClass, SchoolClass.id == ClassSubject.class_id)
        .join(Subject, Subject.id == ClassSubject.subject_id)
        .join(AssessmentComponent, AssessmentComponent.id == Assessment.assessment_component_id)
        .where(Assessment.school_id == principal.school_id)
    )
    if class_subject_id:
        stmt = stmt.where(Assessment.class_subject_id == class_subject_id)
    if term_id:
        stmt = stmt.where(Assessment.term_id == term_id)
    rows = (await db.execute(stmt.order_by(Assessment.assessment_date.desc()))).all()
    return [
        {
            "id": str(a.id),
            "name": a.name,
            "class_subject_id": str(cs.id),
            "class_name": c.name,
            "subject_name": subj.name_en,
            "component_name": comp.name_en,
            "weight_percent": float(comp.weight_percent),
            "max_score": float(a.max_score),
            "assessment_date": str(a.assessment_date),
            "status": a.status,
        }
        for a, cs, c, subj, comp in rows
    ]


@router.post("/assessments", status_code=201)
async def create_assessment(
    body: AssessmentCreate,
    principal: Principal = Depends(require_permission("assessment.manage", "assessment.create.own")),
    db: AsyncSession = Depends(get_db),
):
    if body.max_score <= Decimal("0"):
        unprocessable("INVALID_MAX_SCORE", "max_score must be greater than 0")
    a = Assessment(
        school_id=principal.school_id,
        class_subject_id=body.class_subject_id,
        term_id=body.term_id,
        assessment_component_id=body.assessment_component_id,
        name=body.name.strip(),
        assessment_date=body.assessment_date,
        max_score=body.max_score,
    )
    db.add(a)
    await db.commit()
    return {"id": str(a.id), "name": a.name, "max_score": float(a.max_score)}


@router.put("/assessments/{assessment_id}/scores")
async def upsert_scores(
    assessment_id: uuid.UUID,
    body: ScoreBatchUpsert,
    principal: Principal = Depends(require_permission("score.enter")),
    db: AsyncSession = Depends(get_db),
):
    assess = await db.get(Assessment, assessment_id)
    if not assess or assess.school_id != principal.school_id:
        not_found("Assessment")

    batch = (
        await db.execute(
            select(ResultBatch).where(ResultBatch.class_subject_id == assess.class_subject_id, ResultBatch.term_id == assess.term_id)
        )
    ).scalar_one_or_none()
    if batch and batch.status != "DRAFT":
        conflict("BATCH_NOT_DRAFT", "Scores cannot be edited once the result batch has been submitted")

    cs = await db.get(ClassSubject, assess.class_subject_id)
    for item in body.scores:
        # BR-GRD-002 / TST-050: Score range validation
        if item.score is not None and item.special_code is not None:
            unprocessable("SCORE_CONFLICT", "Provide either score or special_code, not both")
        if item.score is not None:
            if item.score < Decimal("0") or item.score > assess.max_score:
                unprocessable("OUT_OF_RANGE", f"Score {item.score} must be between 0 and {assess.max_score} (BR-GRD-002)")
        elif item.special_code not in ("ABS", "EXC", "INC"):
            unprocessable("INVALID_SPECIAL_CODE", "Special code must be ABS, EXC, or INC")

        enr = (
            await db.execute(select(Enrollment).where(Enrollment.student_id == item.student_id, Enrollment.class_id == cs.class_id))
        ).scalar_one_or_none()
        if not enr:
            unprocessable("STUDENT_NOT_ENROLLED", f"Student {item.student_id} is not enrolled in this class")

        existing = (
            await db.execute(select(StudentScore).where(StudentScore.assessment_id == assess.id, StudentScore.student_id == item.student_id))
        ).scalar_one_or_none()
        if existing:
            existing.score = item.score
            existing.special_code = item.special_code
            existing.entered_by = principal.user.id
        else:
            db.add(
                StudentScore(
                    assessment_id=assess.id,
                    student_id=item.student_id,
                    enrollment_id=enr.id,
                    score=item.score,
                    special_code=item.special_code,
                    entered_by=principal.user.id,
                )
            )
    await db.commit()
    return {"assessment_id": str(assess.id), "saved": len(body.scores)}


@router.get("/result-batches")
async def list_result_batches(
    principal: Principal = Depends(require_permission("result.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(ResultBatch, ClassSubject, SchoolClass, Subject, Term)
            .join(ClassSubject, ClassSubject.id == ResultBatch.class_subject_id)
            .join(SchoolClass, SchoolClass.id == ClassSubject.class_id)
            .join(Subject, Subject.id == ClassSubject.subject_id)
            .join(Term, Term.id == ResultBatch.term_id)
            .where(ResultBatch.school_id == principal.school_id)
            .order_by(ResultBatch.created_at.desc())
        )
    ).all()
    return [
        {
            "id": str(rb.id),
            "class_name": c.name,
            "subject_name": subj.name_en,
            "term_name": t.name_en,
            "status": rb.status,
            "current_version": rb.current_version,
            "published_at": rb.published_at.isoformat() if rb.published_at else None,
        }
        for rb, _cs, c, subj, t in rows
    ]


@router.post("/result-batches/approve")
async def approve_result_batches(
    body: BatchIdsIn,
    principal: Principal = Depends(require_permission("result.approve")),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    approved = []
    for bid in body.batch_ids:
        rb = await db.get(ResultBatch, bid)
        if not rb or rb.school_id != principal.school_id:
            not_found("ResultBatch")
        # BR-GRD-006 / TST-056: Segregation of duties
        enforce_segregation_of_duties(rb.submitted_by, principal.user.id, "result batch")
        rb.status = "APPROVED"
        rb.approved_by = principal.user.id
        rb.approved_at = now
        approved.append(str(rb.id))
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="result_batch.approve",
        entity_type="result_batch",
        changes={"batch_ids": approved},
    )
    await db.commit()
    return {"approved": approved}


@router.post("/result-batches/publish")
async def publish_result_batches(
    body: BatchIdsIn,
    principal: Principal = Depends(require_permission("result.publish")),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    published = []
    for bid in body.batch_ids:
        rb = await db.get(ResultBatch, bid)
        if not rb or rb.school_id != principal.school_id:
            not_found("ResultBatch")
        if rb.status != "APPROVED":
            conflict("BATCH_NOT_APPROVED", "Only APPROVED result batches can be published")
        rb.status = "PUBLISHED"
        rb.published_by = principal.user.id
        rb.published_at = now
        published.append(str(rb.id))
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="result_batch.publish",
        entity_type="result_batch",
        changes={"batch_ids": published},
    )
    await db.commit()
    return {"published": published}


@router.post("/grade-corrections", status_code=201)
async def request_grade_correction(
    body: GradeCorrectionCreate,
    principal: Principal = Depends(require_permission("result.correct.request")),
    db: AsyncSession = Depends(get_db),
):
    gcr = GradeCorrectionRequest(
        school_id=principal.school_id,
        student_score_id=body.student_score_id,
        result_batch_id=body.result_batch_id,
        student_id=body.student_id,
        new_value=body.new_value,
        reason=body.reason,
        requested_by=principal.user.id,
        status="REQUESTED",
    )
    db.add(gcr)
    await db.commit()
    return {"id": str(gcr.id), "status": gcr.status}


@router.post("/grade-corrections/{correction_id}/decision")
async def decide_grade_correction(
    correction_id: uuid.UUID,
    body: GradeCorrectionDecision,
    principal: Principal = Depends(require_permission("result.correct.approve")),
    db: AsyncSession = Depends(get_db),
):
    gcr = await db.get(GradeCorrectionRequest, correction_id)
    if not gcr or gcr.school_id != principal.school_id:
        not_found("GradeCorrectionRequest")
    enforce_segregation_of_duties(gcr.requested_by, principal.user.id, "grade correction")

    gcr.status = body.decision
    gcr.decided_by = principal.user.id
    gcr.decided_at = datetime.now(timezone.utc)
    gcr.decision_note = body.note

    # FR-EXM-016 / TST-055: Retain previous version, insert new version with updated final_percent
    if body.decision == "APPROVED":
        prev = (
            await db.execute(
                select(StudentSubjectResult).where(
                    StudentSubjectResult.result_batch_id == gcr.result_batch_id,
                    StudentSubjectResult.student_id == gcr.student_id,
                    StudentSubjectResult.is_current.is_(True),
                )
            )
        ).scalar_one_or_none()
        if prev:
            prev.is_current = False
            new_pct = Decimal(gcr.new_value)
            db.add(
                StudentSubjectResult(
                    result_batch_id=prev.result_batch_id,
                    student_id=prev.student_id,
                    version_no=prev.version_no + 1,
                    component_breakdown=prev.component_breakdown,
                    final_percent=new_pct,
                    grade_label_en=prev.grade_label_en,
                    grade_label_km=prev.grade_label_km,
                    grade_point=prev.grade_point,
                    is_pass=new_pct >= Decimal("50.00"),
                    grading_scale_id=prev.grading_scale_id,
                    rule_snapshot={**dict(prev.rule_snapshot or {}), "corrected_reason": gcr.reason},
                    is_current=True,
                )
            )
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="grade_correction.decision",
        entity_type="grade_correction",
        entity_id=gcr.id,
        changes={"decision": body.decision},
    )
    await db.commit()
    return {"id": str(gcr.id), "status": gcr.status}


@router.get("/students/{student_id}/results")
async def get_student_results(
    student_id: uuid.UUID,
    principal: Principal = Depends(require_permission("result.view")),
    db: AsyncSession = Depends(get_db),
):
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None and student_id not in scoped_ids:
        not_found("Student")

    stmt = (
        select(StudentSubjectResult, ResultBatch, ClassSubject, Subject, Term)
        .join(ResultBatch, ResultBatch.id == StudentSubjectResult.result_batch_id)
        .join(ClassSubject, ClassSubject.id == ResultBatch.class_subject_id)
        .join(Subject, Subject.id == ClassSubject.subject_id)
        .join(Term, Term.id == ResultBatch.term_id)
        .where(StudentSubjectResult.student_id == student_id, StudentSubjectResult.is_current.is_(True))
    )
    # TST-053: Portal users only see PUBLISHED results
    if principal.default_scope in ("SELF", "LINKED_STUDENTS"):
        stmt = stmt.where(ResultBatch.status == "PUBLISHED")

    rows = (await db.execute(stmt)).all()
    return [
        {
            "id": str(ssr.id),
            "version_no": ssr.version_no,
            "term_name": t.name_en,
            "subject_code": subj.code,
            "subject_name": subj.name_en,
            "final_percent": float(ssr.final_percent),
            "grade_label_en": ssr.grade_label_en,
            "grade_label_km": ssr.grade_label_km,
            "grade_point": float(ssr.grade_point) if ssr.grade_point is not None else None,
            "is_pass": ssr.is_pass,
            "batch_status": rb.status,
            "component_breakdown": ssr.component_breakdown,
        }
        for ssr, rb, _cs, subj, t in rows
    ]


@router.get("/students/{student_id}/report-card")
async def download_report_card(
    student_id: uuid.UUID,
    locale: str = "en",
    principal: Principal = Depends(require_permission("reportcard.generate", "result.view")),
    db: AsyncSession = Depends(get_db),
):
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None and student_id not in scoped_ids:
        not_found("Student")

    stu = await db.get(Student, student_id)
    if not stu or stu.school_id != principal.school_id:
        not_found("Student")

    school = await db.get(School, principal.school_id)
    stmt = (
        select(StudentSubjectResult, ResultBatch, ClassSubject, Subject, Term)
        .join(ResultBatch, ResultBatch.id == StudentSubjectResult.result_batch_id)
        .join(ClassSubject, ClassSubject.id == ResultBatch.class_subject_id)
        .join(Subject, Subject.id == ClassSubject.subject_id)
        .join(Term, Term.id == ResultBatch.term_id)
        .where(StudentSubjectResult.student_id == student_id, StudentSubjectResult.is_current.is_(True))
    )
    if principal.default_scope in ("SELF", "LINKED_STUDENTS"):
        stmt = stmt.where(ResultBatch.status == "PUBLISHED")

    rows = (await db.execute(stmt)).all()
    if principal.default_scope in ("SELF", "LINKED_STUDENTS") and not rows:
        not_found("Published Report Card")

    results = [
        {"subject_name": subj.name_en, "final_percent": float(ssr.final_percent), "grade_label_en": ssr.grade_label_en, "is_pass": ssr.is_pass}
        for ssr, _rb, _cs, subj, _t in rows
    ]
    is_draft = any(rb.status != "PUBLISHED" for _ssr, rb, _cs, _subj, _t in rows)
    term_name = rows[0][4].name_en if rows else "Term 1"

    att_rows = (
        await db.execute(
            select(AttendanceStatus.counts_as_eligible, AttendanceStatus.counts_as_attended)
            .join(AttendanceRecord, AttendanceRecord.status_id == AttendanceStatus.id)
            .where(AttendanceRecord.student_id == student_id)
        )
    ).all()
    att = calculate_attendance_rate([(e, a) for e, a in att_rows])

    pdf_bytes = build_report_card_pdf(
        school_name=school.name_en if school else "BMC International School",
        student_name=f"{stu.first_name_en} {stu.last_name_en}",
        student_number=stu.student_number,
        class_name="Grade 7-A",
        term_name=term_name,
        results=results,
        attendance_rate=att["attendance_rate"],
        is_draft=is_draft,
        locale=locale,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="report-card-{stu.student_number}-{locale}.pdf"'},
    )
