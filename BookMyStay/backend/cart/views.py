from django.db import transaction
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsGuest
from .models import Cart, CartItem
from .serializers import AddItemSerializer, CartItemSerializer, serialize_cart


def lock_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return Cart.objects.select_for_update().get(pk=cart.pk)


class CartView(APIView):
    permission_classes = [IsGuest]

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(serialize_cart(cart, request))


class AddItemView(APIView):
    permission_classes = [IsGuest]

    @transaction.atomic
    def post(self, request):
        cart = lock_cart(request.user)
        serializer = AddItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item, created = CartItem.objects.update_or_create(
            cart=cart, room=serializer.validated_data['room'],
            defaults={'quantity': serializer.validated_data['quantity']},
        )
        return Response(CartItemSerializer(item, context={'request': request}).data,
                        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CartItemView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsGuest]
    serializer_class = CartItemSerializer

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user).select_related('room')

    @transaction.atomic
    def patch(self, request, *args, **kwargs):
        lock_cart(request.user)
        return super().patch(request, *args, **kwargs)

    @transaction.atomic
    def put(self, request, *args, **kwargs):
        lock_cart(request.user)
        return super().put(request, *args, **kwargs)

    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        lock_cart(request.user)
        return super().delete(request, *args, **kwargs)
