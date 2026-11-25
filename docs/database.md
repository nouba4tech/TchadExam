# Database

The schema is managed by Django migrations. The custom `accounts.User` model is configured before the first migration and stores the `student`, `trainer` or `admin` product role. Django's separate `is_staff` and `is_superuser` fields continue to control access to the administration site.

Reference data (`Country`, `Level`, `Series`, `Subject`) is managed in the Django admin and starter fixtures are available in `apps/catalog/fixtures/`. Exams and competitions reference this catalog. Course content is hierarchical: `CourseCategory → Course → Module → Lesson`. Learning progress is scoped to a unique student/course enrollment and a unique enrollment/lesson pair.

Exam papers and corrections are PDF uploads with an extension and size limit. User uploads are stored in `media/`, not in the database. Payments store transaction status and provider references, but no real provider integration is enabled yet.

To apply schema changes:

```powershell
python manage.py makemigrations
python manage.py migrate
```
