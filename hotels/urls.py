
from django.urls import path
from . import views

app_name = 'hotels'

urlpatterns = [
    path(
        'manager/',
        views.manager_dashboard,
        name='manager_dashboard'
    ),

    path(
        'manager/hotels/create/',
        views.hotel_create,
        name='hotel_create'
    ),

    path(
        'manager/hotels/<int:pk>/edit/',
        views.hotel_edit,
        name='hotel_edit'
    ),

    path(
        'manager/hotels/<int:pk>/delete/',
        views.hotel_delete,
        name='hotel_delete'
    ),


path(
    'manager/hotels/<int:hotel_pk>/room-types/',
    views.room_type_list,
    name='room_type_list'
),
path(
    'manager/hotels/<int:hotel_pk>/room-types/create/',
    views.room_type_create,
    name='room_type_create'
),
path(
    'manager/hotels/<int:hotel_pk>/room-types/<int:pk>/edit/',
    views.room_type_edit,
    name='room_type_edit'
),


path('search/', views.hotel_search, name='hotel_search'),

path(
    'reviews/create/<int:reservation_id>/',
    views.create_review,
    name='create_review'
),

]
