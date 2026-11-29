
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from hotels.models import RoomType, DiscountCode
from .models import Reservation
from .forms import ReservationForm


from django.views.decorators.http import require_POST
from django.utils.timezone import localdate

from notifications.services import send_reservation_confirmation



@login_required
def create_reservation(request, room_type_id):
    if request.user.role != 'Customer':
        raise PermissionDenied

    room_type = get_object_or_404(
        RoomType.objects.select_related('hotel'),
        pk=room_type_id
    )

    if request.method == 'POST':
        form = ReservationForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data

            try:
                with transaction.atomic():

                    locked_room = RoomType.objects.select_for_update().get(
                        pk=room_type_id
                    )

                    check_in = data['check_in']
                    check_out = data['check_out']
                    rooms_count = data['rooms_count']
                    guests_count = data['guests_count']

                    if guests_count > locked_room.capacity * rooms_count:
                        form.add_error(
                            'guests_count',
                            'The selected rooms do not have enough capacity.'
                        )
                        raise ValueError

                    reserved = Reservation.objects.filter(
                        room_type=locked_room,
                        status=Reservation.Status.CONFIRMED,
                        check_in__lt=check_out,
                        check_out__gt=check_in
                    ).aggregate(total=Sum('rooms_count'))['total'] or 0

                    available = locked_room.total_count - reserved

                    if rooms_count > available:
                        form.add_error(
                            'rooms_count',
                            f'Only {available} room(s) are available.'
                        )
                        raise ValueError

                    nights = (check_out - check_in).days

                    base_price = (
                        locked_room.price_per_night
                        * rooms_count
                        * nights
                    )

                    discount_amount = Decimal('0')
                    discount = None

                    code = data['discount_code'].strip()

                    if code:
                        discount = DiscountCode.objects.select_for_update().filter(
                            code__iexact=code,
                            hotel=locked_room.hotel,
                            is_active=True
                        ).first()

                        now = timezone.now()

                        if not discount:
                            form.add_error(
                                'discount_code',
                                'Invalid discount code.'
                            )
                            raise ValueError

                        if not (discount.valid_from <= now <= discount.valid_to):
                            form.add_error(
                                'discount_code',
                                'This discount code is not currently valid.'
                            )
                            raise ValueError

                        if (
                            discount.usage_limit is not None
                            and discount.used_count >= discount.usage_limit
                        ):
                            form.add_error(
                                'discount_code',
                                'This discount code has reached its usage limit.'
                            )
                            raise ValueError

                        if discount.discount_type == DiscountCode.DiscountType.PERCENT:
                            discount_amount = (
                                base_price * discount.value / Decimal('100')
                            )
                        else:
                            discount_amount = discount.value

                        if discount.max_discount is not None:
                            discount_amount = min(
                                discount_amount,
                                discount.max_discount
                            )

                        discount_amount = min(
                            discount_amount,
                            base_price
                        )

                    total_price = base_price - discount_amount

                    reservation = Reservation.objects.create(
                        user=request.user,
                        room_type=locked_room,
                        discount_code=discount,
                        check_in=check_in,
                        check_out=check_out,
                        rooms_count=rooms_count,
                        guests_count=guests_count,
                        base_price=base_price,
                        discount_amount=discount_amount,
                        total_price=total_price,
                        status=Reservation.Status.CONFIRMED
                    )

                    if discount:
                        discount.used_count += 1
                        discount.save(update_fields=['used_count'])

                send_reservation_confirmation(reservation)

                return redirect(
                    'reservations:reservation_success',
                    tracking_code=reservation.tracking_code
                )
            except ValueError:
                pass

    else:
        form = ReservationForm(initial={
            'check_in': request.GET.get('check_in'),
            'check_out': request.GET.get('check_out'),
            'rooms_count': request.GET.get('rooms_count', 1),
            'guests_count': request.GET.get('guests_count', 1),
        })

    return render(request, 'reservations/book.html', {
        'form': form,
        'room_type': room_type,
    })


@login_required
def reservation_success(request, tracking_code):
    reservation = get_object_or_404(
        Reservation.objects.select_related(
            'room_type',
            'room_type__hotel'
        ),
        tracking_code=tracking_code,
        user=request.user
    )

    return render(
        request,
        'reservations/success.html',
        {'reservation': reservation}
    )



@login_required
def customer_reservations(request):
    if request.user.role != 'Customer':
        raise PermissionDenied

    reservations = Reservation.objects.filter(
        user=request.user
    ).select_related(
        'room_type',
        'room_type__hotel',
        'discount_code'
    ).order_by('-created_at')

    return render(request, 'reservations/customer_reservations.html', {
        'reservations': reservations,
        'today': localdate(),
    })


@login_required
def manager_reservations(request):
    if request.user.role != 'Manager':
        raise PermissionDenied

    reservations = Reservation.objects.filter(
        room_type__hotel__manager=request.user
    ).select_related(
        'user',
        'room_type',
        'room_type__hotel',
        'discount_code'
    ).order_by('-created_at')

    return render(request, 'reservations/manager_reservations.html', {
        'reservations': reservations,
        'today': localdate(),
    })


@login_required
@require_POST
def cancel_reservation(request, pk):
    reservation = get_object_or_404(
        Reservation.objects.select_related('room_type__hotel'),
        pk=pk
    )

    if request.user.role == 'Customer':
        if reservation.user_id != request.user.id:
            raise PermissionDenied

    elif request.user.role == 'Manager':
        if reservation.room_type.hotel.manager_id != request.user.id:
            raise PermissionDenied

    else:
        raise PermissionDenied

    if (
        reservation.status == Reservation.Status.CONFIRMED
        and reservation.check_in > localdate()
    ):
        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=['status'])

    if request.user.role == 'Manager':
        return redirect('reservations:manager_reservations')

    return redirect('reservations:customer_reservations')

