from typing import Any

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_principal
from app.core.exceptions import forbidden, not_found
from app.services.report_service import REPORT_CATALOGUE, execute_report

router = APIRouter(prefix="/reports", tags=["Reports"])


class ReportRunRequest(BaseModel):
    filters: dict[str, Any] = {}
    format: str = "json"  # json, pdf, xlsx
    language: str = "en"


@router.get("")
async def list_reports(principal: Principal = Depends(get_current_principal)):
    permitted = [r for r in REPORT_CATALOGUE if principal.has_permission(r["permission"]) or "DIRECTOR" in principal.roles or "SYSADMIN" in principal.roles]
    return {"reports": permitted}


@router.post("/{code}/runs")
async def run_report(
    code: str,
    body: ReportRunRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    meta = next((r for r in REPORT_CATALOGUE if r["code"] == code.upper()), None)
    if not meta:
        not_found("Report")
    if not (principal.has_permission(meta["permission"]) or "DIRECTOR" in principal.roles or "SYSADMIN" in principal.roles):
        forbidden(f"Missing permission '{meta['permission']}' to run {code}")
    if body.format in ("pdf", "xlsx") and not (principal.has_permission("report.export") or "DIRECTOR" in principal.roles or "SYSADMIN" in principal.roles):
        forbidden("Missing 'report.export' permission")

    res = await execute_report(db, principal, meta["code"], body.filters, fmt=body.format, locale=body.language)
    if isinstance(res, tuple):
        content, media_type, filename = res
        return Response(
            content=content,
            media_type=media_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    return res
