from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("exams", "0006_studyresource_bundled_file"),
    ]

    operations = [
        migrations.AddField(
            model_name="studyresource",
            name="source_url",
            field=models.URLField(blank=True, verbose_name="lien vers la source"),
        ),
        migrations.AlterField(
            model_name="studyresource",
            name="resource_type",
            field=models.CharField(
                choices=[
                    ("bac_paper", "Sujet du baccalauréat"),
                    ("study_guide", "Manuel de révision"),
                    ("course_notes", "Cours"),
                    ("exercises", "Livre d’exercices"),
                    ("other", "Autre ressource"),
                ],
                default="other",
                max_length=20,
                verbose_name="type de document",
            ),
        ),
    ]
