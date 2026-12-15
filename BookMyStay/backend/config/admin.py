from django.contrib import admin

from orders.models import BookingStatus, Order
from rooms.models import Room
from users.models import User


class BookMyStayAdminSite(admin.AdminSite):
    site_header = 'BookMyStay administration'
    site_title = 'BookMyStay admin'
    index_template = 'admin/bookmystay_index.html'

    def index(self, request, extra_context=None):
        stats = []
        if request.user.has_perm('users.view_user'):
            stats.extend([
                ('Guests', User.objects.filter(user_type=User.Role.GUEST).count()),
                ('Hosts', User.objects.filter(user_type=User.Role.HOST).count()),
            ])
        if request.user.has_perm('rooms.view_room'):
            stats.append(('Listed rooms', Room.objects.filter(active=True).count()))
        if request.user.has_perm('orders.view_order'):
            stats.extend([
                ('Bookings', Order.objects.count()),
                ('Bookings awaiting confirmation', Order.objects.filter(
                    items__status=BookingStatus.PENDING,
                ).distinct().count()),
            ])
        return super().index(request, {**(extra_context or {}), 'platform_stats': stats})
