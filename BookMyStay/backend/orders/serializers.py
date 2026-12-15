from django.utils import timezone
from rest_framework import serializers

from rooms.serializers import RoomSerializer

from .models import MealPlan, Order, OrderItem, Payment, PaymentMethod


class OrderItemSerializer(serializers.ModelSerializer):
    photo = serializers.SerializerMethodField()

    def get_photo(self, item):
        if item.room_id:
            return RoomSerializer(context=self.context).get_photo(item.room)
        return ''

    class Meta:
        model = OrderItem
        fields = ('id', 'room', 'room_title', 'hotel', 'price', 'quantity', 'check_in', 'check_out', 'status', 'photo')


class PaymentSerializer(serializers.ModelSerializer):
    method_label = serializers.CharField(source='get_payment_method_display', read_only=True)

    class Meta:
        model = Payment
        fields = ('payment_method', 'method_label', 'payment_status')


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    payment = PaymentSerializer()
    status = serializers.CharField()
    booking_reference = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'booking_number', 'booking_reference', 'items', 'payment', 'total_price', 'meal_plan', 'address', 'created_at', 'status')


class CheckoutSerializer(serializers.Serializer):
    address = serializers.CharField(max_length=500)
    check_in = serializers.DateField()
    meal_plan = serializers.ChoiceField(choices=MealPlan.choices, default=MealPlan.ROOM_ONLY)
    payment_method = serializers.ChoiceField(choices=PaymentMethod.choices, default=PaymentMethod.PAY_AT_PROPERTY)

    def validate_check_in(self, value):
        from datetime import timedelta
        today = timezone.localdate()
        if not today <= value <= today + timedelta(days=730):
            raise serializers.ValidationError('Choose a check-in date within the next two years.')
        return value
