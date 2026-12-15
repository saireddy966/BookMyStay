from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class StayType(models.TextChoices):
    HOTEL = 'hotel', 'Hotel'
    RESORT = 'resort', 'Resort'
    GUESTHOUSE = 'guesthouse', 'Guesthouse'
    HOUSEBOAT = 'houseboat', 'Houseboat'


class Room(models.Model):
    host = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='rooms')
    title = models.CharField(max_length=120)
    hotel = models.CharField(max_length=120)
    city = models.CharField(max_length=100)
    description = models.TextField(max_length=3000)
    price = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    stay_type = models.CharField(max_length=12, choices=StayType.choices, default=StayType.HOTEL)
    capacity = models.PositiveSmallIntegerField(default=2, validators=[MinValueValidator(1)])
    image = models.ImageField(upload_to='rooms/', blank=True)
    image_url = models.URLField(blank=True, max_length=500)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ('id',)

    def __str__(self):
        return f'{self.hotel} - {self.title}'

class RoomPhoto(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='additional_photos')
    image = models.ImageField(upload_to='rooms/gallery/')

    class Meta:
        ordering = ('id',)
