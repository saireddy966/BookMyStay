from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'user_type', 'is_staff')
        read_only_fields = ('is_staff',)


class RegisterSerializer(UserSerializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
    user_type = serializers.ChoiceField(choices=('guest', 'host'), default='guest')

    class Meta(UserSerializer.Meta):
        fields = (*UserSerializer.Meta.fields, 'password')

    def validate_username(self, value):
        if settings.MAIN_HOST_USERNAME and value.casefold() == settings.MAIN_HOST_USERNAME.casefold():
            raise serializers.ValidationError('This username is reserved.')
        return value

    def validate_email(self, value):
        return value.lower()

    def create(self, validated_data):
        try:
            with transaction.atomic():
                return User.objects.create_user(**validated_data)
        except IntegrityError as error:
            for field in ('username', 'email'):
                if User.objects.filter(**{field: validated_data[field]}).exists():
                    raise serializers.ValidationError({field: 'This value is already registered.'}) from error
            raise

    def validate(self, attrs):
        user = User(username=attrs['username'], email=attrs['email'])
        try:
            validate_password(attrs['password'], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': error.messages}) from error
        return attrs


class LoginSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        return {**super().validate(attrs), 'user': UserSerializer(self.user).data}
