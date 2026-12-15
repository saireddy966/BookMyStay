from django.urls import path

from .views import Dashboard, HostOrders, HostRooms, HostStatus

urlpatterns = [
    path('dashboard/', Dashboard.as_view()), path('rooms/', HostRooms.as_view()),
    path('orders/', HostOrders.as_view()), path('orders/<int:pk>/', HostStatus.as_view()),
]
