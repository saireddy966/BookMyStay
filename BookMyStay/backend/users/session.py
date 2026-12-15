from django.conf import settings
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import SAFE_METHODS
from rest_framework_simplejwt.authentication import JWTAuthentication

ACCESS_COOKIE = 'bookmystay_access'
REFRESH_COOKIE = 'bookmystay_refresh'
SESSION_HEADER = 'X-BookMyStay-Session'


def browser_session(request):
    return request.headers.get(SESSION_HEADER) == '1'


def require_session_header(request):
    if not browser_session(request):
        raise PermissionDenied('Browser session header is required.')


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        if self.get_header(request) is not None:
            return super().authenticate(request)
        token = request.COOKIES.get(ACCESS_COOKIE)
        if not token:
            return None
        if request.method not in SAFE_METHODS:
            require_session_header(request)
        validated = self.get_validated_token(token)
        return self.get_user(validated), validated


def set_session_cookies(response):
    data = response.data
    for field, name, path in (
        ('access', ACCESS_COOKIE, '/api/'),
        ('refresh', REFRESH_COOKIE, '/api/users/'),
    ):
        token = data.pop(field, None)
        if token:
            lifetime = settings.SIMPLE_JWT[field.upper() + '_TOKEN_LIFETIME']
            response.set_cookie(name, token, max_age=int(lifetime.total_seconds()), path=path,
                                secure=not settings.DEBUG, httponly=True, samesite='Lax')
    return response


def clear_session_cookies(response):
    response.delete_cookie(ACCESS_COOKIE, path='/api/', samesite='Lax')
    response.delete_cookie(REFRESH_COOKIE, path='/api/users/', samesite='Lax')
    return response
