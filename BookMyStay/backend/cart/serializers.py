from decimal import Decimal

from rest_framework import serializers

from rooms.models import Room
from rooms.serializers import RoomSerializer
from .models import CartItem


class CartItemSerializer(serializers.ModelSerializer):
    room = RoomSerializer(read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ('id', 'room', 'quantity', 'subtotal')

    def get_subtotal(self, item):
        return str(item.room.price * item.quantity)


class AddItemSerializer(serializers.Serializer):
    room = serializers.PrimaryKeyRelatedField(queryset=Room.objects.filter(active=True))
    quantity = serializers.IntegerField(min_value=1, max_value=30)


def serialize_cart(cart, request):
    items = list(cart.items.select_related('room').prefetch_related('room__additional_photos'))
    return {
        'id': cart.pk,
        'items': CartItemSerializer(items, many=True, context={'request': request}).data,
        'total_price': str(sum((item.room.price * item.quantity for item in items), Decimal('0.00'))),
    }
