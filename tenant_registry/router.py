"""
tenant_registry/router.py

Custom database router for database-per-tenant multi-tenancy.

Rules:
  - tenant_registry app  → ONLY 'default' (public registry DB)
  - ALL other apps       → follow the active tenant DB (thread-local),
                           fallback to 'default' so the standard
                           single-DB Horilla workflow continues to work.

This means the default database holds:
  • The Tenant registry table
  • A full Horilla schema (shared/admin access)
Each tenant_<slug> database holds:
  • A full Horilla schema (isolated per company)
"""

from horilla.horilla_middlewares import _thread_locals

# Apps that must ONLY live in the public (default) database
REGISTRY_ONLY_APPS = {"tenant_registry", "sessions"}


class TenantDatabaseRouter:
    """
    Routes reads and writes to the active tenant database.
    Falls back to 'default' when no tenant context is set,
    preserving the standard Horilla single-DB behaviour.
    """

    def _get_tenant_db(self):
        return getattr(_thread_locals, "tenant_db", None)

    def db_for_read(self, model, **hints):
        if model._meta.app_label in REGISTRY_ONLY_APPS:
            return "default"
        tenant_db = self._get_tenant_db()
        return tenant_db if tenant_db else "default"

    def db_for_write(self, model, **hints):
        if model._meta.app_label in REGISTRY_ONLY_APPS:
            return "default"
        tenant_db = self._get_tenant_db()
        return tenant_db if tenant_db else "default"

    def allow_relation(self, obj1, obj2, **hints):
        db1 = obj1._state.db
        db2 = obj2._state.db
        if db1 == db2:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        - tenant_registry migrations → only on 'default'
        - All other migrations      → on 'default' AND on any tenant_* DB
        """
        if app_label in REGISTRY_ONLY_APPS:
            # Tenant registry table lives only in the public DB
            return db == "default"

        if db == "default":
            # Allow all non-registry apps to migrate on default DB
            return app_label not in REGISTRY_ONLY_APPS

        if db.startswith("tenant_"):
            # Allow all non-registry apps to migrate on tenant DBs
            return app_label not in REGISTRY_ONLY_APPS

        return None
