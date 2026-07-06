import os
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "horilla.settings")
django.setup()

from tenant_registry.models import Tenant
from django.core.management import call_command
from django.conf import settings
from horilla.horilla_middlewares import _thread_locals

t = Tenant.objects.get(slug="test-tenant")
alias = t.db_alias
settings.DATABASES[alias] = t.get_db_config()
_thread_locals.tenant_db = alias

call_command("migrate", database=alias)
