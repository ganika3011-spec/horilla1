"""
tenant_registry/models.py

Stores tenant records in the public (default) database.
Each tenant has a unique slug and maps to its own database.
"""

from django.db import models
from django.utils.text import slugify


class Tenant(models.Model):
    """
    Represents a registered tenant (company/organisation).
    Stored in the public 'default' database only.
    """

    name = models.CharField(max_length=100, verbose_name="Company Name")
    slug = models.SlugField(
        max_length=60,
        unique=True,
        help_text="URL identifier, e.g. 'acme-corp' → /t/acme-corp/login",
    )
    domain = models.CharField(
        max_length=253,
        blank=True,
        null=True,
        unique=True,
        help_text="Optional custom subdomain, e.g. acme.yourdomain.com",
    )

    # ── Database connection fields ──────────────────────────────────────────
    db_name = models.CharField(
        max_length=200,
        help_text="SQLite file path OR PostgreSQL database name",
    )
    db_engine = models.CharField(
        max_length=200,
        default="django.db.backends.sqlite3",
    )
    db_host = models.CharField(max_length=200, blank=True, default="")
    db_port = models.CharField(max_length=10, blank=True, default="")
    db_user = models.CharField(max_length=100, blank=True, default="")
    db_password = models.CharField(max_length=200, blank=True, default="")

    is_active = models.BooleanField(default=True)
    is_ready = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "tenant_registry"
        verbose_name = "Tenant"
        verbose_name_plural = "Tenants"

    def __str__(self):
        return f"{self.name} ({self.slug})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_db_config(self):
        """Return a Django DATABASES-compatible dict for this tenant."""
        from django.conf import settings as django_settings
        return {
            "ENGINE": self.db_engine,
            "NAME": self.db_name,
            "HOST": self.db_host,
            "PORT": self.db_port,
            "USER": self.db_user,
            "PASSWORD": self.db_password,
            "ATOMIC_REQUESTS": False,
            "AUTOCOMMIT": True,
            "CONN_MAX_AGE": 0,
            "CONN_HEALTH_CHECKS": False,
            "OPTIONS": {},
            "TIME_ZONE": getattr(django_settings, "TIME_ZONE", "UTC"),
            "TEST": {
                "CHARSET": None,
                "COLLATION": None,
                "DEPENDENCIES": ["default"],
                "MIRROR": None,
                "NAME": None,
            },
        }

    @property
    def db_alias(self):
        """The Django DB alias used for this tenant, e.g. 'tenant_acme'."""
        return f"tenant_{self.slug.replace('-', '_')}"

    def login_url(self):
        return f"/t/{self.slug}/login"
