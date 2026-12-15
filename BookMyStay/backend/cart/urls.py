from django.urls import path

from .views import AddItemView, CartItemView, CartView

urlpatterns = [
    path('', CartView.as_view()), path('add/', AddItemView.as_view()),
    path('items/<int:pk>/', CartItemView.as_view()),
]
