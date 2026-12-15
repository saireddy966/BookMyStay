import logging
from smtplib import SMTPException
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth.forms import PasswordResetForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db import transaction
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from .models import User
from .session import clear_session_cookies

logger = logging.getLogger(__name__)


class ResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class ResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField(max_length=64)
    token = serializers.CharField(max_length=128)
    new_password = serializers.CharField(max_length=128, trim_whitespace=False, write_only=True)


class ResetView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]


class PasswordResetRequest(ResetView):
    throttle_scope = 'password_reset_request'

    def post(self, request):
        serializer = ResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        for user in PasswordResetForm().get_users(serializer.validated_data['email']):
            fragment = urlencode({
                'uid': urlsafe_base64_encode(force_bytes(user.pk)),
                'token': default_token_generator.make_token(user),
            })
            url = f'{settings.FRONTEND_URL}/reset-password#{fragment}'
            try:
                send_mail(
                    'Reset your BookMyStay password',
                    f'Use this link to choose a new password. The link expires in one hour.\n\n'
                    f'{url}\n\nIf you did not request a reset, you can ignore this email.',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                )
            except (OSError, SMTPException):
                logger.exception('BookMyStay password reset email could not be sent.')
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordResetConfirm(ResetView):
    throttle_scope = 'password_reset_confirm'

    @transaction.atomic
    def post(self, request):
        serializer = ResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            user_id = int(urlsafe_base64_decode(data['uid']))
            user = User.objects.select_for_update().filter(pk=user_id, is_active=True).first()
        except (ValueError, OverflowError):
            user = None
        if user is None or not default_token_generator.check_token(user, data['token']):
            raise serializers.ValidationError({'detail': 'This reset link is invalid or expired. Request a new one.'})

        form = SetPasswordForm(user, {'new_password1': data['new_password'], 'new_password2': data['new_password']})
        if not form.is_valid():
            raise serializers.ValidationError({'new_password': [message for errors in form.errors.values() for message in errors]})
        form.save()
        BlacklistedToken.objects.bulk_create(
            [BlacklistedToken(token_id=pk) for pk in OutstandingToken.objects.filter(user=user).values_list('pk', flat=True)],
            ignore_conflicts=True,
        )
        return clear_session_cookies(Response(status=status.HTTP_204_NO_CONTENT))
