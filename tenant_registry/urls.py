"""
tenant_registry/urls.py

URL patterns for tenant-scoped views.
All routes are prefixed with /t/<tenant_slug>/ by the root urls.py.
"""

from django.urls import path

from tenant_registry import views

urlpatterns = [
    path("login", views.tenant_login, name="tenant-login"),
    path("logout", views.tenant_logout, name="tenant-logout"),
    path("initialize", views.tenant_initialize, name="tenant-initialize"),
]
