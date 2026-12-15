from django.urls import path

from .views import CancelOrder, CheckoutView, OrderDetail, OrderList

urlpatterns = [
    path('', OrderList.as_view()), path('checkout/', CheckoutView.as_view()),
    path('<int:pk>/', OrderDetail.as_view()), path('<int:pk>/cancel/', CancelOrder.as_view()),
]
