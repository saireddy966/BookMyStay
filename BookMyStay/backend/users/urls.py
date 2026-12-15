from django.urls import path

from .password_reset import PasswordResetConfirm, PasswordResetRequest
from .views import LoginView, LogoutView, ProfileView, RefreshView, RegisterView

urlpatterns = [
    path('register/', RegisterView.as_view()), path('login/', LoginView.as_view()),
    path('logout/', LogoutView.as_view()), path('refresh/', RefreshView.as_view()),
    path('password-reset/', PasswordResetRequest.as_view()),
    path('password-reset/confirm/', PasswordResetConfirm.as_view()),
    path('me/', ProfileView.as_view()),
]
