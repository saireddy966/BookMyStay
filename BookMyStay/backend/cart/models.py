from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    room = models.ForeignKey('rooms.Room', on_delete=models.CASCADE)
    quantity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(30)])

    class Meta:
        ordering = ('id',)
        constraints = [
            models.UniqueConstraint(fields=('cart', 'room'), name='unique_cart_room'),
            models.CheckConstraint(condition=models.Q(quantity__range=(1, 30)), name='valid_cart_nights'),
        ]
