from django.db.models import Case, Value, When
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated, SAFE_METHODS
from rest_framework.response import Response

from host.permissions import IsHost
from .filters import RoomFilter
from .models import Room
from .serializers import RoomSerializer


class RoomOrderingFilter(filters.OrderingFilter):
    def get_ordering(self, request, queryset, view):
        ordering = tuple(super().get_ordering(request, queryset, view) or ())
        if any(field.lstrip('-') == 'id' for field in ordering):
            return ordering
        return (*ordering, 'id')


class RoomPagination(PageNumberPagination):
    page_size = 5


class RoomViewSet(viewsets.ModelViewSet):
    serializer_class = RoomSerializer
    pagination_class = RoomPagination
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, RoomOrderingFilter)
    filterset_class = RoomFilter
    search_fields = ('hotel', 'city', 'title')
    ordering_fields = ('price', 'rating', 'id')

    def get_authenticators(self):
        if self.request.method in SAFE_METHODS and self.action_map.get('get') != 'suites':
            return []
        return super().get_authenticators()

    def get_permissions(self):
        if self.action == 'suites':
            return [IsAuthenticated()]
        return [AllowAny()] if self.request.method in SAFE_METHODS else [IsHost()]

    def get_queryset(self):
        if self.request.method in SAFE_METHODS:
            return Room.objects.filter(active=True).prefetch_related('additional_photos')
        return Room.objects.all()

    @action(detail=False, authentication_classes=[])
    def suggestions(self, request):
        query = ' '.join(request.query_params.get('q', '').split())
        if not 2 <= len(query) <= 120:
            return Response([])

        rooms = self.get_queryset()
        suggestions = []
        for field, kind, columns, limit in (
            ('city', 'destination', ('city',), 3),
            ('hotel', 'property', ('hotel', 'city'), 5),
        ):
            matches = rooms.filter(**{f'{field}__icontains': query}).annotate(
                rank=Case(When(**{f'{field}__istartswith': query}, then=Value(0)), default=Value(1)),
            ).order_by('rank', *columns).values(*columns).distinct()[:limit]
            suggestions.extend({
                'label': match[field],
                'kind': kind,
                'city': match['city'],
            } for match in matches)
        return Response(suggestions)

    @action(detail=False)
    def suites(self, request):
        rooms = self.get_queryset().filter(title__icontains='suite')[:6]
        return Response(self.get_serializer(rooms, many=True).data)

    def get_object(self):
        room = super().get_object()
        if self.request.method not in SAFE_METHODS and room.host_id != self.request.user.pk:
            raise PermissionDenied('Only the host of this stay can change it.')
        return room

    def perform_create(self, serializer):
        serializer.save(host=self.request.user)

    def perform_destroy(self, instance):
        instance.active = False
        instance.save(update_fields=['active'])
