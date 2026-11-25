from .models import Notification


def queue_email(user, subject, message):
    return Notification.objects.create(
        user=user,
        channel=Notification.Channel.EMAIL,
        subject=subject,
        message=message,
    )
