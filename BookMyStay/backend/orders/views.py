from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from cart.views import lock_cart
from rooms.models import Room
from users.models import User
from users.permissions import IsGuest
from .models import BookingStatus, Order, OrderItem, Payment
from .serializers import CheckoutSerializer, OrderSerializer


class GuestOrdersMixin:
    permission_classes = [IsGuest]
    serializer_class = OrderSerializer

    def get_queryset(self):
        items = OrderItem.objects.select_related('room').prefetch_related('room__additional_photos').order_by('pk')
        return Order.objects.filter(user=self.request.user).prefetch_related(
            Prefetch('items', queryset=items)
        ).select_related('payment')


class OrderList(GuestOrdersMixin, generics.ListAPIView):
    pass


class OrderDetail(GuestOrdersMixin, generics.RetrieveAPIView):
    pass


class CheckoutView(APIView):
    permission_classes = [IsGuest]

    @transaction.atomic
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        check_in = serializer.validated_data['check_in']
        cart = lock_cart(request.user)
        items = list(cart.items.all())
        if not items:
            raise serializers.ValidationError({'detail': 'Your cart is empty.'})

        rooms = {
            room.pk: room for room in Room.objects.select_for_update()
            .filter(pk__in=[item.room_id for item in items]).order_by('pk')
        }
        lines = []
        for item in items:
            room = rooms[item.room_id]
            check_out = check_in + timedelta(days=item.quantity)
            if not room.active or OrderItem.objects.filter(
                room=room, check_in__lt=check_out, check_out__gt=check_in,
            ).exclude(status=BookingStatus.CANCELLED).exists():
                raise serializers.ValidationError({'detail': f'{room.title} is unavailable for these dates.'})
            lines.append(OrderItem(
                room=room, host=room.host, room_title=room.title, hotel=room.hotel,
                price=room.price, quantity=item.quantity, check_in=check_in, check_out=check_out,
            ))

        total = sum((line.price * line.quantity for line in lines), Decimal('0.00'))
        guest = User.objects.select_for_update().get(pk=request.user.pk)
        guest.last_booking_number += 1
        guest.save(update_fields=['last_booking_number'])
        order = Order.objects.create(
            user=guest, booking_number=guest.last_booking_number, total_price=total, address=serializer.validated_data['address'],
            meal_plan=serializer.validated_data['meal_plan'],
        )
        for line in lines:
            line.order = order
        OrderItem.objects.bulk_create(lines)
        Payment.objects.create(order=order, payment_method=serializer.validated_data['payment_method'])
        cart.items.all().delete()
        return Response(OrderSerializer(order, context={'request': request}).data, status=status.HTTP_201_CREATED)


class CancelOrder(GuestOrdersMixin, APIView):
    @transaction.atomic
    def post(self, request, pk):
        order = get_object_or_404(Order, pk=pk, user=request.user)
        items = list(OrderItem.objects.select_for_update().filter(order=order).order_by('pk'))
        eligible = [
            item for item in items if item.check_in > timezone.localdate()
            and item.status in (BookingStatus.PENDING, BookingStatus.CONFIRMED)
        ]
        if not eligible:
            raise serializers.ValidationError({'detail': 'No stays in this booking are eligible for cancellation.'})
        OrderItem.objects.filter(pk__in=[item.pk for item in eligible]).update(status=BookingStatus.CANCELLED)
        return Response(OrderSerializer(order, context={'request': request}).data)
