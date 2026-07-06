import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "horilla.settings")
django.setup()

from tenant_registry.models import Tenant

# Create a tenant with is_ready=False
tenant, created = Tenant.objects.get_or_create(
    slug="test-tenant",
    defaults={
        "name": "Test Tenant",
        "domain": "test-tenant.localhost",
        "db_engine": "django.db.backends.sqlite3",
        "db_name": "tenant_test_tenant.sqlite3",
        "is_ready": False
    }
)
if created:
    print(f"Created test tenant: {tenant.name} (slug: {tenant.slug})")
else:
    print(f"Test tenant already exists: {tenant.name} (slug: {tenant.slug})")
    # ensure it's not ready for testing
    tenant.is_ready = False
    tenant.save()
