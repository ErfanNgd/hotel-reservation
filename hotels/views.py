
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Hotel , RoomType , Amenity , RoomTypeAmenity
from .forms import HotelForm
from .room_forms import RoomTypeForm


from django.db.models import Sum

from reservations.models import Reservation
from .forms import HotelSearchForm

from .models import Hotel, RoomType, Amenity, RoomTypeAmenity, Review
from .review_forms import ReviewForm



def manager_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')

        if request.user.role != 'Manager':
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper


@login_required
@manager_required
def manager_dashboard(request):

    hotels = Hotel.objects.filter(manager=request.user)

    return render(request, 'hotels/manager_dashboard.html', {
        'hotels': hotels
    })


@login_required
@manager_required
def hotel_create(request):

    if request.method == 'POST':
        form = HotelForm(request.POST)

        if form.is_valid():
            hotel = form.save(commit=False)
            hotel.manager = request.user
            hotel.save()

            return redirect('hotels:manager_dashboard')

    else:
        form = HotelForm()

    return render(request, 'hotels/hotel_form.html', {
        'form': form,
        'title': 'Create Hotel'
    })


@login_required
@manager_required
def hotel_edit(request, pk):

    hotel = get_object_or_404(
        Hotel,
        pk=pk,
        manager=request.user
    )

    if request.method == 'POST':
        form = HotelForm(request.POST, instance=hotel)

        if form.is_valid():
            form.save()
            return redirect('hotels:manager_dashboard')

    else:
        form = HotelForm(instance=hotel)

    return render(request, 'hotels/hotel_form.html', {
        'form': form,
        'title': 'Edit Hotel'
    })


@login_required
@manager_required
@require_POST
def hotel_delete(request, pk):

    hotel = get_object_or_404(
        Hotel,
        pk=pk,
        manager=request.user
    )

    hotel.delete()

    return redirect('hotels:manager_dashboard')



@login_required
@manager_required
def room_type_list(request, hotel_pk):
    hotel = get_object_or_404(
        Hotel,
        pk=hotel_pk,
        manager=request.user
    )

    room_types = RoomType.objects.filter(
        hotel=hotel
    ).prefetch_related('amenities')

    return render(request, 'hotels/room_type_list.html', {
        'hotel': hotel,
        'room_types': room_types,
    })


@login_required
@manager_required
def room_type_create(request, hotel_pk):
    hotel = get_object_or_404(
        Hotel,
        pk=hotel_pk,
        manager=request.user
    )

    if request.method == 'POST':
        form = RoomTypeForm(request.POST)

        if form.is_valid():
            room_type = form.save(commit=False)
            room_type.hotel = hotel
            room_type.save()
            form.save_amenities(room_type)

            return redirect(
                'hotels:room_type_list',
                hotel_pk=hotel.pk
            )
    else:
        form = RoomTypeForm()

    return render(request, 'hotels/room_type_form.html', {
        'form': form,
        'hotel': hotel,
        'title': 'Create Room Type',
    })


@login_required
@manager_required
def room_type_edit(request, hotel_pk, pk):
    hotel = get_object_or_404(
        Hotel,
        pk=hotel_pk,
        manager=request.user
    )

    room_type = get_object_or_404(
        RoomType,
        pk=pk,
        hotel=hotel
    )

    if request.method == 'POST':
        form = RoomTypeForm(request.POST, instance=room_type)

        if form.is_valid():
            room_type = form.save()
            form.save_amenities(room_type)

            return redirect(
                'hotels:room_type_list',
                hotel_pk=hotel.pk
            )
    else:
        form = RoomTypeForm(instance=room_type)

        form.fields['amenities'].initial = (
            room_type.amenities.all()
        )

    return render(request, 'hotels/room_type_form.html', {
        'form': form,
        'hotel': hotel,
        'title': 'Edit Room Type',
    })


def hotel_search(request):
    form = HotelSearchForm(request.GET or None)
    hotel_results = []

    if request.GET and form.is_valid():
        city = form.cleaned_data['city']
        check_in = form.cleaned_data['check_in']
        check_out = form.cleaned_data['check_out']
        guests_count = form.cleaned_data['guests_count']
        rooms_count = form.cleaned_data['rooms_count']

        hotels = Hotel.objects.filter(
            city__icontains=city
        )

        for hotel in hotels:
            available_room_types = []

            room_types = RoomType.objects.filter(
                hotel=hotel
            ).prefetch_related('amenities')

            for room_type in room_types:

                if room_type.capacity * rooms_count < guests_count:
                    continue

                reserved_rooms = Reservation.objects.filter(
                    room_type=room_type,
                    status='CONFIRMED',
                    check_in__lt=check_out,
                    check_out__gt=check_in
                ).aggregate(
                    total=Sum('rooms_count')
                )['total'] or 0

                available_rooms = (
                    room_type.total_count - reserved_rooms
                )

                if available_rooms >= rooms_count:
                    available_room_types.append({
                        'room_type': room_type,
                        'available_rooms': available_rooms,
                    })

            if available_room_types:
                hotel_results.append({
                    'hotel': hotel,
                    'room_types': available_room_types,
                })

    return render(request, 'hotels/search.html', {
        'form': form,
        'hotel_results': hotel_results,
    })




@login_required
def create_review(request, reservation_id):
    if request.user.role != 'Customer':
        raise PermissionDenied

    reservation = get_object_or_404(
        Reservation.objects.select_related('room_type__hotel'),
        pk=reservation_id,
        user=request.user,
        status=Reservation.Status.CONFIRMED,
        check_out__lte=timezone.localdate()
    )

    if Review.objects.filter(reservation=reservation).exists():
        raise PermissionDenied

    if request.method == 'POST':
        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.hotel = reservation.room_type.hotel
            review.reservation = reservation
            review.save()

            return redirect('hotels:hotel_search')
    else:
        form = ReviewForm()

    return render(request, 'hotels/review_form.html', {
        'form': form,
        'reservation': reservation,
    })

