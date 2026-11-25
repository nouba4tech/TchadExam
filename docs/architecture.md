# Architecture

TchadExam is a Django monolith organised by business capability. `config/` contains environment-specific settings and HTTP entry points; reusable timestamps, upload validation and template helpers live in `apps/core/`.

The web experience uses Django templates with shared navigation, messages and footer partials. `dashboard` renders the home page. `accounts` owns the custom `User` model and authentication. The catalog is shared by exams and competitions; courses own their modules and lessons, while learning, quizzes, subscriptions, community features and notifications reference those domain models.

The REST API under `/api/v1/` currently exposes read-only endpoints for published exams, papers, competitions and courses. PostgreSQL is selected through `DATABASE_URL`; local development defaults to SQLite. Uploaded files are stored under `media/`, static assets under `static/`, and Celery uses Redis when a worker is started.

Payment provider classes are intentionally explicit placeholders. Add a real provider, signature verification, idempotency and webhook tests before accepting payments.
