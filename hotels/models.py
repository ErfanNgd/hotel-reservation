
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Hotel(models.Model):

    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='hotels'
    )

    name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    address = models.TextField()
    description = models.TextField()

    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)

    star_rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class RoomType(models.Model):

    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name='room_types'
    )

    title = models.CharField(max_length=100)

    capacity = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)]
    )

    price_per_night = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        validators=[MinValueValidator(0)]
    )

    total_count = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)]
    )

    description = models.TextField()

    amenities = models.ManyToManyField(
        'Amenity',
        through='RoomTypeAmenity',
        related_name='room_types'
    )

    def __str__(self):
        return f'{self.hotel.name} - {self.title}'


class Amenity(models.Model):

    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class RoomTypeAmenity(models.Model):

    room_type = models.ForeignKey(
        RoomType,
        on_delete=models.CASCADE,
    )

    amenity = models.ForeignKey(
        Amenity,
        on_delete=models.CASCADE,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['room_type', 'amenity'],
                name='unique_room_type_amenity'
            )
        ]

    def __str__(self):
        return f'{self.room_type.title} - {self.amenity.name}'




class DiscountCode(models.Model):

    class DiscountType(models.TextChoices):
        PERCENT = 'PERCENT', 'Percentage'
        FIXED = 'FIXED', 'Fixed Amount'

    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name='discount_codes'
    )

    code = models.CharField(max_length=50, unique=True)

    discount_type = models.CharField(
        max_length=10,
        choices=DiscountType.choices
    )

    value = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        validators=[MinValueValidator(1)]
    )

    max_discount = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)]
    )

    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()

    usage_limit = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    used_count = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code



from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

from reservations.models import Reservation


class Review(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='reviews'
    )

    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    reservation = models.OneToOneField(
        Reservation,
        on_delete=models.PROTECT,
        related_name='review'
    )

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comment = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.email} - {self.hotel.name} ({self.rating}/5)'
