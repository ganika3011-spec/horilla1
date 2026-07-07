"""
tenant_registry/middleware.py

TenantMiddleware — resolves the active tenant from:
  1. URL prefix:  /t/<slug>/...
  2. Subdomain:   <slug>.yourdomain.com  (if Company.domain matches HTTP_HOST)
  3. Session:     request.session['tenant_db']  (persists across requests after login)

Sets:
  - request.tenant        → Tenant model instance
  - _thread_locals.tenant_db → DB alias string, e.g. 'tenant_acme'
  - session['tenant_db']  → persisted across requests
"""

import re

from django.conf import settings
from django.db import connections
from django.http import Http404
from django.shortcuts import redirect

from horilla.horilla_middlewares import _thread_locals


class TenantMiddleware:
    """
    Resolves and activates the tenant database for the current request.
    Must be registered BEFORE CompanyMiddleware.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        # Regex to detect /t/<slug>/ prefix
        self._prefix_re = re.compile(r"^/t/(?P<slug>[a-z0-9_-]+)/")

    def _get_tenant_model(self):
        """Import here to avoid circular import at module load time."""
        from tenant_registry.models import Tenant
        return Tenant

    def _register_db(self, tenant):
        """
        Dynamically add the tenant's DB config to Django's DATABASES dict
        so that Django can open a connection to it this request.
        """
        alias = tenant.db_alias
        if alias not in settings.DATABASES:
            settings.DATABASES[alias] = tenant.get_db_config()
        return alias

    def _resolve_tenant(self, request):
        """
        Try URL prefix first, then subdomain, then session fallback.
        Returns (tenant, db_alias) or (None, None).
        """
        Tenant = self._get_tenant_model()

        # 1. URL-prefix match:  /t/<slug>/...
        m = self._prefix_re.match(request.path_info)
        if m:
            slug = m.group("slug")
            tenant = Tenant.objects.filter(slug=slug, is_active=True).first()
            if not tenant:
                raise Http404(f"No active tenant found for slug '{slug}'.")
            return tenant, self._register_db(tenant)

        # 2. Subdomain match:  slug.yourdomain.com
        host = request.META.get("HTTP_HOST", "").split(":")[0]
        tenant = Tenant.objects.filter(domain=host, is_active=True).first()
        if tenant:
            return tenant, self._register_db(tenant)

        # 3. Session fallback (for already-logged-in tenant users)
        tenant_db = request.session.get("tenant_db")
        if tenant_db:
            for t in Tenant.objects.filter(is_active=True):
                if t.db_alias == tenant_db:
                    return t, self._register_db(t)

        return None, None

    def __call__(self, request):
        # Clear any leftover tenant from a previous request on this thread
        _thread_locals.tenant_db = None
        request.tenant = None

        try:
            tenant, db_alias = self._resolve_tenant(request)
        except Http404:
            from django.http import HttpResponseNotFound
            return HttpResponseNotFound("Tenant not found.")

        if tenant and db_alias:
            _thread_locals.tenant_db = db_alias
            request.tenant = tenant
            # Persist to session so authenticated pages keep the tenant context
            if hasattr(request, "session"):
                request.session["tenant_db"] = db_alias
                
            # Redirect uninitialized tenants to the setup page
            if not tenant.is_ready:
                init_url = f"/t/{tenant.slug}/initialize"
                # Avoid redirect loop if already on initialize or static/media files
                if not request.path_info.startswith(init_url) and not request.path_info.startswith("/static/") and not request.path_info.startswith("/media/"):
                    return redirect(init_url)

        response = self.get_response(request)
        return response
