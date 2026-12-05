from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_profile(sender, instance, created, raw=False, **kwargs):
    # raw : chargement de données (loaddata), le profil est importé avec l'utilisateur.
    if created and not raw:
        Profile.objects.get_or_create(user=instance)
