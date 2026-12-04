import os

from django.conf import settings
from django.core.checks import Tags, Warning, register


@register(Tags.database)
def production_storage_check(app_configs, **kwargs):
    """Signale une production qui écrit sur un disque non conservé (Vercel)."""
    if settings.DEBUG:
        return []
    messages = []
    on_vercel = bool(os.getenv("VERCEL"))
    if settings.DATABASES["default"]["ENGINE"].endswith("sqlite3"):
        messages.append(
            Warning(
                "La production utilise SQLite : inscriptions, progression et paiements ne sont pas conservés"
                + (" sur Vercel." if on_vercel else " sur un hébergement sans disque persistant."),
                hint="Définis DATABASE_URL avec une base PostgreSQL (Neon, Supabase…).",
                id="core.W001",
            )
        )
    default_storage = settings.STORAGES.get("default", {}).get("BACKEND", "")
    if on_vercel and default_storage.endswith("FileSystemStorage"):
        messages.append(
            Warning(
                "Les fichiers téléversés dans l'admin sont stockés sur le disque de Vercel, qui n'est pas conservé.",
                hint="Définis AWS_STORAGE_BUCKET_NAME (et les clés associées) pour un stockage S3 compatible.",
                id="core.W002",
            )
        )
    return messages
