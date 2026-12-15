from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .serializers import LoginSerializer, RegisterSerializer, UserSerializer
from .session import (REFRESH_COOKIE, browser_session, clear_session_cookies,
                      require_session_header, set_session_cookies)


class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = RegisterSerializer


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        return set_session_cookies(response) if browser_session(request) else response


class RefreshView(TokenRefreshView):
    def get_serializer(self, *args, **kwargs):
        if browser_session(self.request):
            kwargs['data'] = {'refresh': self.request.COOKIES.get(REFRESH_COOKIE) or ''}
        return super().get_serializer(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        return set_session_cookies(response) if browser_session(request) else response


class ProfileView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class LogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        cookie = request.COOKIES.get(REFRESH_COOKIE)
        if cookie:
            require_session_header(request)
        refresh = cookie if browser_session(request) else request.data.get('refresh')
        if refresh:
            try:
                RefreshToken(serializers.CharField(max_length=8192).run_validation(refresh)).blacklist()
            except TokenError:
                pass
        return clear_session_cookies(Response(status=status.HTTP_205_RESET_CONTENT))
