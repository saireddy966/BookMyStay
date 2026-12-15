from django.contrib import admin

from .models import Room


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('title', 'hotel', 'city', 'host', 'price', 'active')
    list_filter = ('active', 'city')
    search_fields = ('title', 'hotel', 'host__username')
