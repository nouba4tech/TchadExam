# API v1

All endpoints are rooted at `/api/v1/` and use Django REST Framework pagination (`page` and optional `page_size`, capped at 100). Only published content is returned.

| Endpoint | Resource |
| --- | --- |
| `GET /api/v1/exams/` | Published exams |
| `GET /api/v1/sujets/` | Published exam papers |
| `GET /api/v1/concours/` | Published competitions |
| `GET /api/v1/formations/` | Published courses |

These endpoints are read-only. Authentication and write permissions should be designed before adding public mutation endpoints.
