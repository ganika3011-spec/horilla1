"""
tenant_registry/admin.py

Admin panel for managing tenants from the superuser interface.
"""

from django.contrib import admin

from tenant_registry.models import Tenant


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "slug",
        "domain",
        "db_name",
        "db_engine",
        "is_active",
        "created_at",
        "login_url",
    ]
    list_filter = ["is_active", "db_engine"]
    search_fields = ["name", "slug", "domain"]
    readonly_fields = ["created_at", "login_url"]

    fieldsets = (
        (
            "Tenant Identity",
            {
                "fields": ("name", "slug", "domain", "is_active"),
            },
        ),
        (
            "Database Configuration",
            {
                "fields": (
                    "db_engine",
                    "db_name",
                    "db_host",
                    "db_port",
                    "db_user",
                    "db_password",
                ),
                "description": (
                    "For SQLite: set db_name to the file path "
                    "(e.g. /path/to/tenant_acme.sqlite3). "
                    "For PostgreSQL: set db_name to the database name "
                    "and fill in host/port/user/password."
                ),
            },
        ),
        (
            "Info",
            {
                "fields": ("created_at", "login_url"),
            },
        ),
    )
