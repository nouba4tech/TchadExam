# Database

The schema is managed by Django migrations. The custom `accounts.User` model is configured before the first migration and stores the `student`, `trainer` or `admin` product role. Django's separate `is_staff` and `is_superuser` fields continue to control access to the administration site.

Reference data (`Country`, `Level`, `Series`, `Subject`) is managed in the Django admin and starter fixtures are available in `apps/catalog/fixtures/`. Levels and subjects keep French, English and literary Arabic display names. Exams and competitions reference this catalog. Course content is hierarchical: `CourseCategory → Course → Module → Lesson`. Learning progress is scoped to a unique student/course enrollment and a unique enrollment/lesson pair.

Past exam papers and corrections are represented by `ExamPaper`; non-exam books and study documents are represented separately by `StudyResource`. Resources are classified by document type, subject, school level and one or more series. Their source filename, collection, page count and publication year (when known) are metadata. A resource can be listed without a public file; attach a PDF only when its distribution is authorized. User uploads are stored in `media/`, not in the database. Payments store transaction status and provider references, but no real provider integration is enabled yet.

See `docs/languages.md` for interface localization and translated catalog labels.

To apply schema changes:

```powershell
python manage.py makemigrations
python manage.py migrate
```
