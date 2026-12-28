# Modern Hospital Management (MediCore HMS)

A full-stack **Hospital Management & AI Disease Prediction System** built with **React**, **Django**, **Django REST Framework (DRF)**, **PostgreSQL**, **SimpleJWT**, and **scikit-learn**.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, Vite, TypeScript, Tailwind CSS v4, shadcn/ui, TanStack React Query, Wouter, Recharts |
| **Backend** | Python 3.12, Django 5.2, Django REST Framework, `djangorestframework-simplejwt`, `djangorestframework-camel-case`, `django-filter`, `drf-spectacular` (OpenAPI/Swagger) |
| **Database & ORM** | PostgreSQL 16 (with SQLite local fallback when `DATABASE_URL` is unset), Django ORM |
| **AI / ML** | `scikit-learn` (`TfidfVectorizer` + `LogisticRegression` symptom classifier persisted via `joblib`), clinical lab-report parser, Anthropic Claude SDK chatbot with rule-based fallback |
| **Testing & Infra** | `pytest`, `pytest-django`, Gunicorn, WhiteNoise, Nginx, Docker & Docker Compose |

---

## Architecture Highlights

```text
React (Vite / Nginx)
   │  /api/* (Bearer JWT, camelCase JSON)
   ▼
Django REST Framework (backend/)
   ├── apps/accounts      → Custom email-auth User model, JWT register/login/refresh/me
   ├── apps/patients      → Patient profiles, role-scoped querysets & search filters
   ├── apps/doctors       → Public specialist directory, admin/owner-scoped writes
   ├── apps/appointments  → Booking workflow (PENDING → APPROVED → COMPLETED / CANCELLED)
   ├── apps/records       → Prescriptions & Medical Reports with flexible JSON/string parsing
   ├── apps/billing       → Invoices, atomic payment status transitions, automatic paidAt
   ├── apps/analytics     → SQL-level Count, Sum, TruncDay/TruncMonth/TruncYear KPI aggregations
   └── apps/ai_assistant  → scikit-learn disease predictor, specialist recommender, report analyzer, chatbot
```

### Engineering Practices Implemented
* **RBAC & Object-Level Permissions:** `IsAdmin`, `IsDoctorOrAdmin`, `IsPatientOwnerOrStaff`, `IsAppointmentParticipantOrAdmin`, `IsPrescriptionParticipantOrAdmin`, `IsMedicalReportAccessible`, and `IsBillOwnerOrAdmin` enforce strict data isolation across `PATIENT`, `DOCTOR`, and `ADMIN` roles.
* **ORM Query Optimization:** List/detail endpoints use `select_related("patient__user", "doctor__user")` to prevent N+1 queries, and admin analytics aggregate directly in SQL (`Count`, `Sum`, `Coalesce`, `TruncMonth`).
* **CamelCase API & OpenAPI Docs:** `djangorestframework-camel-case` bridges Python `snake_case` conventions with the React client's `camelCase` OpenAPI contract, documented automatically via `drf-spectacular` (`/api/docs/`).
* **Real ML Inference Pipeline:** `apps/ai_assistant/ml/train.py` trains and evaluates a TF-IDF + Logistic Regression symptom classifier across 15 conditions (`disease_model.joblib`).
* **Customized Django Admin:** Tailored `list_display`, `list_filter`, `search_fields`, `list_select_related`, and inline prescriptions/bills on appointments (`/admin/`).

---

## Quick Start (Docker Compose)

```bash
docker compose up --build
```

* **Frontend App:** http://localhost:3000
* **Django API:** http://localhost:8000/api/healthz
* **Swagger Docs:** http://localhost:8000/api/docs/
* **Django Admin:** http://localhost:8000/admin/

---

## Local Development Setup

### 1. Backend (Django + DRF)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Optional: set DATABASE_URL in .env for PostgreSQL (defaults to SQLite if unset)
python manage.py migrate
python -m apps.ai_assistant.ml.train
python manage.py seed_hms
python manage.py runserver 8000
```

### 2. Frontend (React + Vite)

From the repository root:

```bash
pnpm install
pnpm --filter @workspace/hospital-management dev
```

Vite proxies `/api/*` requests to `http://127.0.0.1:8000` (configurable via `VITE_API_PROXY_TARGET`).

---

## Demo Accounts (from `seed_hms`)

| Role | Email | Password |
| :--- | :--- | :--- |
| **Patient** | `patient@demo.com` | `password123` |
| **Doctor** | `doctor@demo.com` | `password123` |
| **Admin** | `admin@demo.com` | `password123` |

*(Note: Public self-registration for `DOCTOR` and `ADMIN` roles is enabled for demo evaluation; in production deployments, restrict privileged role creation to admin workflows.)*

---

## Running Backend Tests

```bash
cd backend
pytest
```

---

## Key API Endpoints

| Domain | Endpoints |
| :--- | :--- |
| **Health & Docs** | `GET /api/healthz`, `GET /api/schema/`, `GET /api/docs/`, `GET /api/redoc/` |
| **Auth** | `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/refresh`, `GET /api/auth/me` |
| **Patients** | `GET/POST /api/patients`, `GET/PATCH/DELETE /api/patients/{id}` |
| **Doctors** | `GET/POST /api/doctors`, `GET/PATCH/DELETE /api/doctors/{id}` |
| **Appointments** | `GET/POST /api/appointments`, `GET/PATCH/DELETE /api/appointments/{id}` |
| **Records** | `GET/POST /api/prescriptions`, `GET/PATCH /api/prescriptions/{id}`, `GET/POST /api/medical-reports`, `GET/DELETE /api/medical-reports/{id}` |
| **Billing** | `GET/POST /api/billing`, `GET/PATCH /api/billing/{id}` |
| **Analytics (Admin)** | `GET /api/analytics/dashboard`, `GET /api/analytics/revenue`, `GET /api/analytics/appointments-summary` |
| **AI Assistant** | `POST /api/ai/predict-disease`, `POST /api/ai/recommend-doctor`, `POST /api/ai/analyze-report`, `POST /api/ai/chatbot` |
