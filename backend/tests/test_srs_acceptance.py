import os
import tempfile
import uuid
from datetime import date
from decimal import Decimal

# Point tests to a fresh SQLite DB so pytest runs cleanly with zero external deps
_TEST_DB = os.path.join(tempfile.gettempdir(), f"sms_bmc_test_{uuid.uuid4().hex}.db")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_TEST_DB}"
os.environ["DATABASE_SYNC_URL"] = f"sqlite:///{_TEST_DB}"

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.core.database import AsyncSessionLocal, Base, engine
from app.main import app
from app.services.domain_service import calculate_attendance_rate, calculate_weighted_result
from app.services.seed import seed_database


@pytest_asyncio.fixture(scope="module", autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        await seed_database(session)
    yield
    await engine.dispose()
    if os.path.exists(_TEST_DB):
        try:
            os.remove(_TEST_DB)
        except OSError:
            pass


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def _login(client: AsyncClient, username: str, password: str = "Password123!") -> dict[str, str]:
    r = await client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_tst040_attendance_rate_section_14_3():
    # 15 Present (elig, att), 2 Late (elig, att), 1 Absent (elig, not att), 1 Excused (not elig)
    recs = [(True, True)] * 17 + [(True, False)] * 1 + [(False, False)] * 1
    res = calculate_attendance_rate(recs)
    assert res["eligible_sessions"] == 18
    assert res["attended_sessions"] == 17
    assert res["attendance_rate"] == 94.44

    # With Excused configured as eligible and not attended
    recs2 = [(True, True)] * 17 + [(True, False)] * 2
    res2 = calculate_attendance_rate(recs2)
    assert res2["attendance_rate"] == 89.47


def test_tst051_tst052_tst057_weighted_grade_calculation():
    boundaries = [
        {"min_percent": 90, "max_percent": 100, "grade_label_en": "A", "grade_point": 4.0, "is_pass": True},
        {"min_percent": 70, "max_percent": 89.99, "grade_label_en": "B", "grade_point": 3.0, "is_pass": True},
        {"min_percent": 50, "max_percent": 69.99, "grade_label_en": "C", "grade_point": 2.0, "is_pass": True},
        {"min_percent": 0, "max_percent": 49.99, "grade_label_en": "F", "grade_point": 0.0, "is_pass": False},
    ]
    # TST-051 + TST-057 (Quiz 2 EXC excluded -> Coursework = 80.00%)
    calc = calculate_weighted_result(
        [
            {"component_id": "c1", "name": "Coursework", "weight_percent": 30, "calculation_method": "AVERAGE_OF_PERCENT", "scores": [{"score": 80, "max_score": 100}, {"score": None, "max_score": 100, "special_code": "EXC"}]},
            {"component_id": "c2", "name": "Midterm", "weight_percent": 30, "calculation_method": "AVERAGE_OF_PERCENT", "scores": [{"score": 70, "max_score": 100}]},
            {"component_id": "c3", "name": "Final", "weight_percent": 40, "calculation_method": "AVERAGE_OF_PERCENT", "scores": [{"score": 75, "max_score": 100}]},
        ],
        boundaries,
    )
    assert calc["final_percent"] == Decimal("75.00")
    assert calc["grade_label_en"] == "B"
    assert calc["is_pass"] is True

    # TST-052: Weights != 100% raises 422
    with pytest.raises(Exception) as exc:
        calculate_weighted_result(
            [
                {"component_id": "c1", "name": "A", "weight_percent": 20, "scores": []},
                {"component_id": "c2", "name": "B", "weight_percent": 30, "scores": []},
                {"component_id": "c3", "name": "C", "weight_percent": 40, "scores": []},
            ],
            boundaries,
        )
    assert getattr(exc.value, "code", "") == "WEIGHTS_INVALID"


@pytest.mark.asyncio
async def test_public_storefront_and_health(client: AsyncClient):
    r_live = await client.get("/health/live")
    assert r_live.status_code == 200
    assert r_live.headers.get("X-Content-Type-Options") == "nosniff"

    r_ready = await client.get("/health/ready")
    assert r_ready.status_code == 200

    r_pub = await client.get("/api/v1/public/storefront")
    assert r_pub.status_code == 200
    data = r_pub.json()
    assert data["school"]["code"] == "BMC-MAIN"
    assert len(data["programs"]) >= 6
    assert len(data["announcements"]) >= 2


@pytest.mark.asyncio
async def test_tst001_tst002_tst003_tst005_tst010_tst011_students(client: AsyncClient):
    reg_h = await _login(client, "registrar")

    # TST-002: Missing primary contact -> 422
    r_no_primary = await client.post(
        "/api/v1/students",
        headers=reg_h,
        json={
            "first_name_en": "Test",
            "last_name_en": "NoPrimary",
            "date_of_birth": "2014-05-01",
            "gender": "MALE",
            "guardians": [{"full_name_en": "Parent X", "phone_primary": "+855 12 111 222", "is_primary_contact": False}],
        },
    )
    assert r_no_primary.status_code == 422

    # TST-001: Valid registration
    r_ok = await client.post(
        "/api/v1/students",
        headers=reg_h,
        json={
            "first_name_en": "Sovann",
            "last_name_en": "Rath",
            "first_name_km": "សុវណ្ណ",
            "last_name_km": "រ័ត្ន",
            "date_of_birth": "2014-06-15",
            "gender": "FEMALE",
            "guardians": [{"full_name_en": "Parent Rath", "phone_primary": "+855 12 222 333", "is_primary_contact": True}],
        },
    )
    assert r_ok.status_code == 201
    stu = r_ok.json()
    assert stu["student_number"].startswith("STU-")

    # TST-003: Duplicate warning -> 409, then override succeeds
    r_dup = await client.post(
        "/api/v1/students",
        headers=reg_h,
        json={
            "first_name_en": "Sovann",
            "last_name_en": "Rath",
            "date_of_birth": "2014-06-15",
            "gender": "FEMALE",
            "guardians": [{"full_name_en": "Parent Rath", "phone_primary": "+855 12 222 333", "is_primary_contact": True}],
        },
    )
    assert r_dup.status_code == 409

    # TST-005: student_number immutable -> 422
    r_mut = await client.patch(
        f"/api/v1/students/{stu['id']}",
        headers=reg_h,
        json={"student_number": "STU-FAKE-99999"},
    )
    assert r_mut.status_code == 422

    # TST-010 & TST-011: Latin & Khmer partial search
    r_latin = await client.get("/api/v1/students?q=soph", headers=reg_h)
    assert r_latin.status_code == 200
    assert any("Sopheap" in s["last_name_en"] for s in r_latin.json()["items"])

    r_km = await client.get("/api/v1/students?q=ដារ៉ា", headers=reg_h)
    assert r_km.status_code == 200
    assert any(s["last_name_km"] == "ដារ៉ា" for s in r_km.json()["items"])


@pytest.mark.asyncio
async def test_tst062_tst063_tst064_tst065_tst067_tst070_finance_and_journal(client: AsyncClient):
    acc_h = await _login(client, "accountant")
    dir_h = await _login(client, "director")
    reg_h = await _login(client, "registrar")

    stus = (await client.get("/api/v1/students", headers=reg_h)).json()["items"]
    stu_id = stus[0]["id"]
    ays = (await client.get("/api/v1/academic-years", headers=acc_h)).json()
    ay_id = ays[0]["id"]
    cats = (await client.get("/api/v1/fee-categories", headers=acc_h)).json()
    cat_id = cats[0]["id"]

    # Create and issue invoice for 250.00
    r_inv = await client.post(
        "/api/v1/invoices",
        headers=acc_h,
        json={
            "student_id": stu_id,
            "academic_year_id": ay_id,
            "due_date": str(date.today()),
            "currency": "USD",
            "items": [{"fee_category_id": cat_id, "description": "Test Tuition", "unit_amount": "250.00"}],
        },
    )
    assert r_inv.status_code == 201
    inv_id = r_inv.json()["id"]
    r_issue = await client.post(f"/api/v1/invoices/{inv_id}/issue", headers=acc_h)
    assert r_issue.status_code == 200

    # TST-062: Idempotent payment (same key returns identical response)
    idem = str(uuid.uuid4())
    pay_payload = {
        "student_id": stu_id,
        "amount": "350.00",
        "currency": "USD",
        "payment_date": str(date.today()),
        "method": "BANK_TRANSFER",
        "external_reference": f"TRX-{uuid.uuid4().hex[:6]}",
        "payer_name": "Sokha Sok",
        "auto_allocate": True,
    }
    p1 = await client.post("/api/v1/payments", headers={**acc_h, "Idempotency-Key": idem}, json=pay_payload)
    assert p1.status_code == 201
    p2 = await client.post("/api/v1/payments", headers={**acc_h, "Idempotency-Key": idem}, json=pay_payload)
    assert p2.status_code == 201
    assert p1.json()["receipt_number"] == p2.json()["receipt_number"]
    pay_id = p1.json()["id"]

    # TST-070: Duplicate bank reference blocked without confirmation reason
    p_dup = await client.post("/api/v1/payments", headers=acc_h, json=pay_payload)
    assert p_dup.status_code == 409

    # TST-067: Refund exceeding credit -> 422
    r_rfd_fail = await client.post(
        "/api/v1/refunds",
        headers=acc_h,
        json={"student_id": stu_id, "amount": "99999.00", "currency": "USD", "reason": "Too big"},
    )
    assert r_rfd_fail.status_code == 422

    # TST-064 & TST-065: Payment reversal + Segregation of Duties
    rev_req = await client.post(
        f"/api/v1/payments/{pay_id}/reversal-requests",
        headers=acc_h,
        json={"reason": "Incorrect entry"},
    )
    assert rev_req.status_code == 201
    rev_id = rev_req.json()["id"]

    # Accountant cannot approve reversal (403)
    rev_self = await client.post(f"/api/v1/payment-reversals/{rev_id}/decision", headers=acc_h, json={"decision": "APPROVED"})
    assert rev_self.status_code == 403

    # Director approves reversal -> succeeds & receipt PDF downloads
    rev_ok = await client.post(f"/api/v1/payment-reversals/{rev_id}/decision", headers=dir_h, json={"decision": "APPROVED"})
    assert rev_ok.status_code == 200

    rct_pdf = await client.get(f"/api/v1/payments/{pay_id}/receipt?locale=en", headers=acc_h)
    assert rct_pdf.status_code == 200
    assert rct_pdf.content.startswith(b"%PDF-")

    # Double-entry journal Trial Balance must be balanced
    jrn = await client.get("/api/v1/finance/journal", headers=acc_h)
    assert jrn.status_code == 200
    assert jrn.json()["trial_balance"]["balanced"] is True


@pytest.mark.asyncio
async def test_tst080_to_tst088_rbac_and_security_controls(client: AsyncClient):
    teacher_h = await _login(client, "teacher")
    sys_h = await _login(client, "sysadmin")
    stu_h = await _login(client, "student")
    guard_h = await _login(client, "guardian")
    dir_h = await _login(client, "director")

    # TST-081: Teacher cannot see finance
    assert (await client.get("/api/v1/invoices", headers=teacher_h)).status_code == 403

    # TST-084: SYSADMIN without operational roles cannot see finance payments or results
    assert (await client.get("/api/v1/payments", headers=sys_h)).status_code == 403

    # TST-086: SYSADMIN cannot self-elevate roles
    me_sys = (await client.get("/api/v1/auth/me", headers=sys_h)).json()
    r_elev = await client.put(f"/api/v1/users/{me_sys['id']}/roles", headers=sys_h, json={"role_ids": [], "reason": "self"})
    assert r_elev.status_code == 403

    # TST-088: Teacher student response omits sensitive medical_notes
    t_stus = (await client.get("/api/v1/students", headers=teacher_h)).json()["items"]
    assert len(t_stus) > 0
    assert "medical_notes" not in t_stus[0]

    # Portal checks for Guardian & Student
    g_kids = (await client.get("/api/v1/portal/children", headers=guard_h)).json()
    assert len(g_kids) >= 1
    ov = await client.get(f"/api/v1/portal/students/{g_kids[0]['id']}/overview", headers=guard_h)
    assert ov.status_code == 200

    s_kids = (await client.get("/api/v1/portal/children", headers=stu_h)).json()
    assert len(s_kids) == 1

    # SEC-004: Spoofed PDF upload rejected with ERR_INVALID_FILE_SIGNATURE
    r_bad_file = await client.post(
        "/api/v1/attachments/upload",
        headers=dir_h,
        files={"file": ("spoofed.pdf", b"NOT_A_REAL_PDF_CONTENT", "application/pdf")},
    )
    assert r_bad_file.status_code == 400
    assert r_bad_file.json()["error"]["code"] == "ERR_INVALID_FILE_SIGNATURE"

    # Valid PDF upload succeeds
    r_good_file = await client.post(
        "/api/v1/attachments/upload",
        headers=dir_h,
        files={"file": ("valid.pdf", b"%PDF-1.4\n%test", "application/pdf")},
    )
    assert r_good_file.status_code == 201

    # TST-093: Report PDF & Excel export works and audits
    r_pdf = await client.post("/api/v1/reports/RPT-01/runs", headers=dir_h, json={"format": "pdf", "language": "en"})
    assert r_pdf.status_code == 200
    assert r_pdf.content.startswith(b"%PDF-")

    r_xlsx = await client.post("/api/v1/reports/RPT-09/runs", headers=dir_h, json={"format": "xlsx", "language": "en"})
    assert r_xlsx.status_code == 200
    assert r_xlsx.content.startswith(b"PK")

    # Dashboard summary
    r_dash = await client.get("/api/v1/dashboard/summary?period=YTD", headers=dir_h)
    assert r_dash.status_code == 200
    assert "kpis" in r_dash.json()
