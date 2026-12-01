from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("exams", "0005_exampaper_bundled_file_alter_exampaper_file"),
    ]

    operations = [
        migrations.AddField(
            model_name="studyresource",
            name="bundled_file",
            field=models.CharField(
                blank=True,
                help_text="Chemin relatif sous static/, pour un PDF intégré au déploiement.",
                max_length=255,
                verbose_name="fichier statique",
            ),
        ),
    ]
