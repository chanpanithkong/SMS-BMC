# SMS-BMC — School Management System

Production-ready full-stack School Management System built from `docs/School_Management_System_SRS.docx` (ISO/IEC/IEEE 29148) with FastAPI, PostgreSQL 16 (Row-Level Security), Alembic, Redis 7, MinIO S3, dual separated Next.js 15 App Router frontends (`frontend-web` & `frontend-admin`), trilingual localization (`EN / KM / ZH`), and Docker Compose.

## Architecture Overview

- **`backend/`**: FastAPI + Async SQLAlchemy 2.0 + PostgreSQL 16 (RLS policies + append-only `audit_logs` trigger) + Alembic baseline migration + `app.worker` Redis-coordinated sweep worker + localized A4/A5 PDF (`fpdf2`) & Excel (`openpyxl`) reports (`RPT-01`..`RPT-13`).
- **`frontend-web/` (`:3000` / Nginx `:8080`)**: Public School Storefront powered live by `GET /api/v1/public/storefront`, Online Admissions, Public Certificate Verification (`/verify`), and authenticated Parent/Guardian & Student Portal (`/portal`).
- **`frontend-admin/` (`:3001` / Nginx `:8081`)**: Staff Administration Console with GMS AppShell, Executive Recharts Dashboard (`TODAY | 7D | MTD | YTD`), Admissions, Students (Latin/Khmer search + barcode scanner), Academic Structure, Timetables, Attendance, Assessments & Grades, Fees/Invoices/Payments, Double-Entry Journal + Trial Balance, Reports Explorer, 3-View RBAC Matrix, and My Account (TOTP 2FA + session revocation).
- **`nginx/`**: Dual-port reverse proxy (`:8080` public portal, `:8081` admin console) + `nginx.tls.conf` TLS 1.3/HSTS production blueprint.
- **`pg_backup`**: Automated daily compressed `pg_dump` sidecar with 14-day retention shared with `backend` for live health reporting.

## Quick Start (Docker Compose)

```bash
docker compose up -d --build
```

The backend container runs `alembic upgrade head` before starting, on new and existing databases. This installs the RLS policies, the audit-log trigger and the restricted `sms_app` role that the API and worker switch to (PostgreSQL superusers and table owners bypass RLS). When running the backend against PostgreSQL without Docker, run `alembic upgrade head` first.

### Live URLs

| Service | URL |
| --- | --- |
| Public School & Parent/Student Portal | http://localhost:8180 |
| Staff Admin Console | http://localhost:8181/login |
| FastAPI OpenAPI Docs | http://localhost:8100/api/docs |
| Public Storefront API | http://localhost:8180/api/v1/public/storefront |
| Health Readiness | http://localhost:8180/health/ready |
| MinIO Console | http://localhost:9101 |

## Seeded Demo Accounts (Password: `Password123!`)

| Role | Username | Portal |
| --- | --- | --- |
| School Director | `director` | Admin Console (`:8081`) |
| System Administrator | `sysadmin` | Admin Console (`:8081`) |
| Academic Administrator | `acadadmin` | Admin Console (`:8081`) |
| Registrar | `registrar` | Admin Console (`:8081`) |
| Accountant | `accountant` | Admin Console (`:8081`) |
| Teacher | `teacher` | Admin Console (`:8081`) |
| HR Officer | `hr` | Admin Console (`:8081`) |
| Parent / Guardian | `guardian` | Public/Parent Portal (`:8080/login`) |
| Student | `student` | Public/Parent Portal (`:8080/login`) |

## Local Verification Commands

```bash
# Backend migrations & acceptance test suite
cd backend
python -m alembic history
python -m pytest -v

# RLS and audit-log checks need a disposable, empty PostgreSQL database (skipped otherwise)
# TEST_POSTGRES_URL=postgresql://user:pass@localhost:5432/scratch python -m pytest tests/test_postgres_security.py

# Frontend TypeScript strict checks
pnpm --dir frontend-web exec tsc --noEmit
pnpm --dir frontend-admin exec tsc --noEmit
```
