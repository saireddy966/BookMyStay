from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import BookingStatus, OrderItem
from rooms.models import Room
from rooms.serializers import RoomSerializer
from .permissions import IsHost, is_main_host
from .serializers import HostOrderSerializer, StatusSerializer


class HostRooms(generics.ListAPIView):
    permission_classes = [IsHost]
    serializer_class = RoomSerializer

    def get_queryset(self):
        return Room.objects.filter(host=self.request.user).prefetch_related('additional_photos')


def host_bookings(user):
    bookings = OrderItem.objects.all()
    return bookings if is_main_host(user) else bookings.filter(host=user)


class HostOrders(generics.ListAPIView):
    permission_classes = [IsHost]
    serializer_class = HostOrderSerializer

    def get_queryset(self):
        return host_bookings(self.request.user).select_related('host', 'order__user', 'order__payment', 'room').prefetch_related('room__additional_photos').order_by('-order__created_at', '-pk')


class HostStatus(APIView):
    permission_classes = [IsHost]

    @transaction.atomic
    def patch(self, request, pk):
        item = get_object_or_404(host_bookings(request.user).select_for_update(), pk=pk)
        serializer = StatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        desired = serializer.validated_data['status']
        if item.host_id != request.user.pk and desired != BookingStatus.CONFIRMED:
            raise PermissionDenied('Only the listing owner can make this change.')
        allowed = {
            BookingStatus.PENDING: (BookingStatus.CONFIRMED, BookingStatus.DELIVERED, BookingStatus.CANCELLED),
            BookingStatus.CONFIRMED: (BookingStatus.COMPLETED, BookingStatus.DELIVERED, BookingStatus.CANCELLED),
        }
        if desired != item.status and desired not in allowed.get(item.status, ()):
            raise serializers.ValidationError({'status': 'This status change is unavailable.'})
        if desired == BookingStatus.COMPLETED and item.check_out > timezone.localdate():
            raise serializers.ValidationError({'status': 'You can complete the stay on or after checkout.'})
        item.status = desired
        item.save(update_fields=('status',))
        return Response(HostOrderSerializer(item, context={'request': request}).data)


class Dashboard(APIView):
    permission_classes = [IsHost]

    def get(self, request):
        main_host = is_main_host(request.user)
        rooms = Room.objects.filter(active=True)
        if not main_host:
            rooms = rooms.filter(host=request.user)
        items = host_bookings(request.user).select_related('order')
        counts = {value: 0 for value in BookingStatus.values}
        sales = {}
        today = timezone.localdate()
        daily = {today - timedelta(days=offset): Decimal('0.00') for offset in range(6, -1, -1)}
        for item in items:
            counts[item.status] += 1
            if item.status not in (BookingStatus.CONFIRMED, BookingStatus.COMPLETED, BookingStatus.DELIVERED):
                continue
            booked = timezone.localtime(item.order.created_at).date()
            amount = item.price * item.quantity
            if booked in daily:
                daily[booked] += amount
            month = booked.strftime('%Y-%m')
            sales[month] = sales.get(month, Decimal('0.00')) + amount
        return Response({
            'rooms': rooms.count(),
            'bookings': sum(counts.values()),
            'booked_stays': sum(count for status, count in counts.items() if status != BookingStatus.CANCELLED),
            'counts': counts,
            'is_main_host': main_host,
            'sales': str(sum(sales.values(), Decimal('0.00'))),
            'weekly_sales': str(sum(daily.values(), Decimal('0.00'))),
            'daily_sales': [{'date': date.isoformat(), 'total': str(total)} for date, total in daily.items()],
            'monthly_sales': [{'month': month, 'total': str(total)} for month, total in sorted(sales.items())],
        })
