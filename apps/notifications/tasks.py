from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Notification


@shared_task
def send_notification(notification_id):
    notification = Notification.objects.select_related("user").get(pk=notification_id)
    if notification.channel != Notification.Channel.EMAIL:
        raise ValueError(f"Canal non pris en charge : {notification.channel}")
    sent = send_mail(
        notification.subject,
        notification.message,
        settings.DEFAULT_FROM_EMAIL,
        [notification.user.email],
        fail_silently=False,
    )
    if not sent:
        raise RuntimeError("Le serveur e-mail n'a pas confirmé l'envoi.")
    notification.status = Notification.Status.SENT
    notification.sent_at = timezone.now()
    notification.save(update_fields=["status", "sent_at", "updated_at"])
    return notification.pk
