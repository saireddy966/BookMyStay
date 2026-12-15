from django.contrib.admin.apps import AdminConfig


class BookMyStayAdminConfig(AdminConfig):
    default_site = 'config.admin.BookMyStayAdminSite'
