from django.contrib import admin

from .models import Order, OrderItem, Payment


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = ('room', 'host', 'room_title', 'hotel', 'price', 'quantity', 'check_in', 'check_out')

    def has_add_permission(self, request, obj=None):
        return False

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        # A cancellation is terminal so an admin cannot reopen overlapping inventory.
        from django import forms
        from .models import BookingStatus

        class BookingForm(formset.form):
            def clean_status(self):
                value = self.cleaned_data['status']
                if self.instance.status == BookingStatus.CANCELLED and value != BookingStatus.CANCELLED:
                    raise forms.ValidationError('Cancelled stays cannot be reopened.')
                return value

        formset.form = BookingForm
        return formset


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'total_price', 'status', 'created_at')
    search_fields = ('user__username', 'items__room_title')
    list_filter = ('created_at',)
    readonly_fields = ('user', 'total_price', 'created_at')
    inlines = (OrderItemInline,)

    def has_add_permission(self, request):
        return False


admin.site.register(Payment)
