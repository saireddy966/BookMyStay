from django.conf import settings
from django.db import models


class BookingStatus(models.TextChoices):
    PENDING = 'pending', 'Pending'
    CONFIRMED = 'confirmed', 'Confirmed'
    COMPLETED = 'completed', 'Completed'
    DELIVERED = 'delivered', 'Delivered'
    CANCELLED = 'cancelled', 'Cancelled'


class MealPlan(models.TextChoices):
    ROOM_ONLY = 'room_only', 'Room only'
    BREAKFAST = 'breakfast', 'Breakfast included'
    HALF_BOARD = 'half_board', 'Breakfast and dinner'


class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='bookings')
    booking_number = models.PositiveIntegerField(editable=False)
    total_price = models.DecimalField(max_digits=14, decimal_places=2)
    meal_plan = models.CharField(max_length=12, choices=MealPlan.choices, default=MealPlan.ROOM_ONLY)
    address = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-id',)
        constraints = [
            models.UniqueConstraint(fields=('user', 'booking_number'), name='unique_guest_booking_number'),
            models.CheckConstraint(condition=models.Q(booking_number__gt=0), name='positive_guest_booking_number'),
        ]

    @property
    def booking_reference(self):
        return f'BMS-{self.pk:06d}'

    @property
    def status(self):
        statuses = {item.status for item in self.items.all()}
        return next(iter(statuses)) if len(statuses) == 1 else 'mixed'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    room = models.ForeignKey('rooms.Room', on_delete=models.SET_NULL, null=True)
    host = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='reservations')
    room_title = models.CharField(max_length=120)
    hotel = models.CharField(max_length=120)
    price = models.DecimalField(max_digits=9, decimal_places=2)
    quantity = models.PositiveSmallIntegerField()
    check_in = models.DateField()
    check_out = models.DateField()
    status = models.CharField(max_length=10, choices=BookingStatus.choices, default=BookingStatus.PENDING)


class PaymentMethod(models.TextChoices):
    PAY_AT_PROPERTY = 'pay_at_property', 'Pay at property'
    CASH = 'cash_at_property', 'Cash at property'
    UPI = 'upi_at_property', 'UPI at property'
    CARD = 'card_at_property', 'Card at property'


class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.PAY_AT_PROPERTY)
    # This record tracks the payment arrangement. No card data enters the system.
    payment_status = models.CharField(max_length=20, default='unpaid')
