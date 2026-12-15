from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class BookingUserAdmin(UserAdmin):
    fieldsets = (*UserAdmin.fieldsets, ('BookMyStay', {'fields': ('user_type',)}))
    add_fieldsets = (*UserAdmin.add_fieldsets, ('BookMyStay', {'fields': ('email', 'user_type')}))
    list_filter = (*UserAdmin.list_filter, 'user_type')
