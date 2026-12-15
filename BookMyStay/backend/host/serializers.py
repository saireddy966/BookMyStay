from rest_framework import serializers

from orders.models import BookingStatus
from orders.serializers import OrderItemSerializer


class HostOrderSerializer(OrderItemSerializer):
    customer = serializers.CharField(source='order.user.username')
    meal_plan = serializers.CharField(source='order.meal_plan')
    booking_id = serializers.IntegerField(source='order_id')
    booking_reference = serializers.CharField(source='order.booking_reference')
    property_host = serializers.CharField(source='host.username')
    payment_method = serializers.CharField(source='order.payment.get_payment_method_display', allow_null=True)
    is_owner = serializers.SerializerMethodField()

    def get_is_owner(self, item):
        return item.host_id == self.context['request'].user.pk

    class Meta(OrderItemSerializer.Meta):
        fields = (*OrderItemSerializer.Meta.fields, 'customer', 'booking_id', 'booking_reference', 'property_host', 'payment_method', 'is_owner', 'meal_plan')


class StatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=BookingStatus.choices)
