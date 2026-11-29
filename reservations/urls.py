from django.urls import path
from . import views

app_name = 'reservations'

urlpatterns = [
    path(
        'book/<int:room_type_id>/',
        views.create_reservation,
        name='create_reservation'
    ),
    path(
        'success/<uuid:tracking_code>/',
        views.reservation_success,
        name='reservation_success'
    ),

    path(
        'my-reservations/',
        views.customer_reservations,
        name='customer_reservations'
    ),
    path(
        'manager-reservations/',
        views.manager_reservations,
        name='manager_reservations'
    ),
    path(
        'cancel/<int:pk>/',
        views.cancel_reservation,
        name='cancel_reservation'
    ),

]
