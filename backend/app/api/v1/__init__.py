from fastapi import APIRouter

from app.api.v1 import (
    academic,
    attendance,
    auth,
    comms,
    dashboard,
    exams,
    finance,
    iam,
    portal,
    public,
    reports,
    students,
    system,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(iam.router)
api_router.include_router(students.router)
api_router.include_router(academic.router)
api_router.include_router(attendance.router)
api_router.include_router(exams.router)
api_router.include_router(finance.router)
api_router.include_router(comms.router)
api_router.include_router(reports.router)
api_router.include_router(dashboard.router)
api_router.include_router(public.router)
api_router.include_router(portal.router)
api_router.include_router(system.router)
