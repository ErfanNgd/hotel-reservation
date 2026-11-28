
from django.conf import settings
from django.db import models

from reservations.models import Reservation


class Notification(models.Model):

    class Channel(models.TextChoices):
        EMAIL = 'EMAIL', 'Email'
        SMS = 'SMS', 'SMS'

    class Status(models.TextChoices):
        SENT = 'SENT', 'Sent'
        FAILED = 'FAILED', 'Failed'

    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='notifications'
    )

    channel = models.CharField(
        max_length=5,
        choices=Channel.choices
    )

    recipient = models.CharField(max_length=255)

    status = models.CharField(
        max_length=10,
        choices=Status.choices
    )

    sent_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f'{self.channel} - {self.status} - {self.recipient}'
