from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField("créé le", auto_now_add=True)
    updated_at = models.DateTimeField("modifié le", auto_now=True)

    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    is_deleted = models.BooleanField("supprimé", default=False, db_index=True)
    deleted_at = models.DateTimeField("supprimé le", null=True, blank=True)

    class Meta:
        abstract = True
