
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Notification


def send_reservation_confirmation(reservation):
    recipient = reservation.user.email

    subject = 'Hotel Reservation Confirmed'

    message = f"""
Hello {reservation.user.full_name},

Your hotel reservation has been confirmed successfully.

Hotel: {reservation.room_type.hotel.name}
Room Type: {reservation.room_type.title}
Check-in: {reservation.check_in}
Check-out: {reservation.check_out}
Rooms: {reservation.rooms_count}
Total Price: {reservation.total_price} Toman

Tracking Code: {reservation.tracking_code}

Thank you for choosing us.
"""

    try:
        result = send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [recipient],
            fail_silently=False
        )
        status = 'SENT' if result else 'FAILED'


    except Exception as e:

        print("EMAIL ERROR:", str(e))

        status = 'FAILED'

    Notification.objects.create(
        reservation=reservation,
        user=reservation.user,
        channel='EMAIL',
        recipient=recipient,
        status=status,
        sent_at=timezone.now() if status == 'SENT' else None
    )
