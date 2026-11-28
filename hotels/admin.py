
from django.contrib import admin
from .models import (
    Hotel,
    RoomType,
    Amenity,
    RoomTypeAmenity,
    DiscountCode,
    Review
)

admin.site.register(Hotel)
admin.site.register(RoomType)
admin.site.register(Amenity)
admin.site.register(RoomTypeAmenity)
admin.site.register(DiscountCode)
admin.site.register(Review)
