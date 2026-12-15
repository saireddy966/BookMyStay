from datetime import datetime, timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import User

REQUEST_URL = '/api/users/password-reset/'
CONFIRM_URL = '/api/users/password-reset/confirm/'
OLD_PASSWORD = 'Original!Pass851'
NEW_PASSWORD = 'Replacement!Pass972'


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
                   FRONTEND_URL='http://127.0.0.1:5173')
class PasswordResetTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(username='resetguest', email='guest@example.test', password=OLD_PASSWORD)

    def reset_link(self):
        response = self.client.post(REQUEST_URL, {'email': self.user.email.upper()})
        self.assertEqual(response.status_code, 204)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.user.email])
        url = urlsplit(next(line for line in mail.outbox[0].body.splitlines() if line.startswith('http')))
        self.assertEqual((url.netloc, url.path), ('127.0.0.1:5173', '/reset-password'))
        return {key: values[0] for key, values in parse_qs(url.fragment).items()}

    def test_reset_changes_password_and_revokes_existing_session(self):
        login = self.client.post('/api/users/login/', {'username': self.user.username, 'password': OLD_PASSWORD})
        self.assertEqual(login.status_code, 200, login.data)
        fields = self.reset_link()
        self.assertEqual(self.client.post(CONFIRM_URL, {**fields, 'new_password': '123'}).status_code, 400)
        self.assertEqual(self.client.post(CONFIRM_URL, {**fields, 'new_password': NEW_PASSWORD}).status_code, 204)
        self.assertEqual(self.client.post(CONFIRM_URL, {**fields, 'new_password': OLD_PASSWORD}).status_code, 400)
        self.assertEqual(self.client.post('/api/users/login/', {'username': self.user.username, 'password': OLD_PASSWORD}).status_code, 401)
        self.assertEqual(self.client.get('/api/users/me/', HTTP_AUTHORIZATION='Bearer ' + login.data['access']).status_code, 401)
        self.assertEqual(self.client.post('/api/users/refresh/', {'refresh': login.data['refresh']}).status_code, 401)
        self.assertEqual(self.client.post('/api/users/login/', {'username': self.user.username, 'password': NEW_PASSWORD}).status_code, 200)

    def test_unknown_email_has_same_response_and_no_mail(self):
        response = self.client.post(REQUEST_URL, {'email': 'unknown@example.test'})
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b'')
        self.assertEqual(len(mail.outbox), 0)

    def test_expired_link_fails(self):
        now = datetime.now()
        with patch.object(default_token_generator, '_now', return_value=now):
            fields = self.reset_link()
        with patch.object(default_token_generator, '_now', return_value=now + timedelta(hours=2)):
            self.assertEqual(self.client.post(CONFIRM_URL, {**fields, 'new_password': NEW_PASSWORD}).status_code, 400)

    def test_browser_session_cookies_and_logout(self):
        login = self.client.post('/api/users/login/', {
            'username': self.user.username, 'password': OLD_PASSWORD,
        }, HTTP_X_BOOKMYSTAY_SESSION='1')
        self.assertEqual(login.status_code, 200, login.data)
        self.assertEqual(set(login.cookies), {'bookmystay_access', 'bookmystay_refresh'})
        self.assertNotIn('access', login.data)
        self.assertEqual(self.client.get('/api/users/me/').data['username'], self.user.username)
        self.assertEqual(self.client.post('/api/cart/add/', {'room': 1, 'quantity': 1}).status_code, 403)
        refreshed = self.client.post('/api/users/refresh/', HTTP_X_BOOKMYSTAY_SESSION='1')
        self.assertEqual(refreshed.status_code, 200, refreshed.data)
        logout = self.client.post('/api/users/logout/', HTTP_X_BOOKMYSTAY_SESSION='1')
        self.assertEqual(logout.status_code, 205)
        self.assertTrue(all(cookie['max-age'] == 0 for cookie in logout.cookies.values()))
        self.assertEqual(self.client.get('/api/users/me/').status_code, 401)

    @override_settings(MAIN_HOST_USERNAME='saireddy906')
    def test_public_registration_cannot_claim_main_host_account(self):
        response = self.client.post('/api/users/register/', {
            'username': 'Saireddy906', 'email': 'other@example.test',
            'password': OLD_PASSWORD, 'user_type': 'host',
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn('username', response.data)
