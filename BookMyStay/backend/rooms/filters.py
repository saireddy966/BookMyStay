from django import forms
from django_filters import rest_framework as filters

from .models import Room


class PriceRangeForm(forms.Form):
    def clean(self):
        fields = super().clean()
        low, high = fields.get('min_price'), fields.get('max_price')
        if low is not None and high is not None and low > high:
            self.add_error('max_price', 'Maximum price must be at least the minimum price.')
        return fields


class RoomFilter(filters.FilterSet):
    city = filters.CharFilter(lookup_expr='icontains', max_length=100)
    min_price = filters.NumberFilter(field_name='price', lookup_expr='gte', min_value=0)
    max_price = filters.NumberFilter(field_name='price', lookup_expr='lte', min_value=0)
    min_rating = filters.NumberFilter(field_name='rating', lookup_expr='gte', min_value=0, max_value=5)

    class Meta:
        model = Room
        fields = ('city', 'stay_type')
        form = PriceRangeForm
