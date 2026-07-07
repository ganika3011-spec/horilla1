"""
tenant_registry/views.py

Tenant-scoped login and logout views.
All credential lookups happen against the tenant's own database.
"""

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _
from django.db import transaction

from horilla.horilla_middlewares import _thread_locals


def tenant_login(request, tenant_slug):
    """
    Branded login page for a specific tenant.
    Authenticates the user against the tenant's own database.
    """
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        messages.error(request, _("Tenant not found."))
        return redirect("/")

    if request.user.is_authenticated:
        return redirect("/")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        next_url = request.GET.get("next", "/")

        # Authenticate against the tenant DB via our router
        user = authenticate(request, username=username, password=password)

        if user is None:
            # Check if user exists but is inactive
            db_alias = _thread_locals.tenant_db
            user_obj = User.objects.using(db_alias).filter(username=username).first()
            if user_obj and not user_obj.is_active:
                messages.warning(
                    request, _("Access Denied: Your account is blocked.")
                )
            else:
                messages.error(request, _("Invalid username or password."))
            return render(
                request,
                "tenant_login.html",
                {"tenant": tenant, "tenant_slug": tenant_slug},
            )

        # Verify the user has an associated employee record
        employee = getattr(user, "employee_get", None)
        if employee is None:
            messages.error(
                request,
                _(
                    "An employee record linked to this account does not exist. "
                    "Contact your administrator."
                ),
            )
            return render(
                request,
                "tenant_login.html",
                {"tenant": tenant, "tenant_slug": tenant_slug},
            )

        if not employee.is_active:
            messages.warning(
                request,
                _(
                    "This account is archived. "
                    "Please contact your manager for more information."
                ),
            )
            return render(
                request,
                "tenant_login.html",
                {"tenant": tenant, "tenant_slug": tenant_slug},
            )

        login(request, user)

        # Pin company session to this tenant's company
        from base.models import Company
        company = Company.objects.using(_thread_locals.tenant_db).first()
        if company:
            request.session["selected_company"] = str(company.id)

        messages.success(request, _("Login successful. Welcome!"))

        if not url_has_allowed_host_and_scheme(
            next_url, allowed_hosts={request.get_host()}
        ):
            next_url = "/"
        return redirect(next_url)

    return render(
        request,
        "tenant_login.html",
        {"tenant": tenant, "tenant_slug": tenant_slug},
    )


def tenant_logout(request, tenant_slug):
    """Logs out the current tenant user and redirects to their login page."""
    logout(request)
    return redirect(f"/t/{tenant_slug}/login")


def tenant_initialize(request, tenant_slug):
    """
    Initialize the tenant database by setting up the first company and superuser.
    """
    tenant = getattr(request, "tenant", None)
    if tenant is None:
        messages.error(request, _("Tenant not found."))
        return redirect("/")

    if tenant.is_ready:
        messages.info(request, _("Tenant is already initialized."))
        return redirect("/")

    if request.method == "POST":
        company_name = request.POST.get("company_name", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        db_alias = _thread_locals.tenant_db

        try:
            with transaction.atomic(using=db_alias):
                # Fetch or create the user
                user = User.objects.using(db_alias).filter(username=username).first()
                if not user:
                    user = User.objects.db_manager(db_alias).create_superuser(
                        username=username, email=email, password=password
                    )
                else:
                    user.email = email
                    user.set_password(password)
                    user.save(using=db_alias)

                from employee.models import Employee
                employee = Employee.objects.using(db_alias).filter(employee_user_id=user).first()
                if not employee:
                    employee = Employee(
                        employee_user_id=user,
                        employee_first_name=first_name,
                        employee_last_name=last_name,
                        email=email
                    )
                    employee.save(using=db_alias)
                else:
                    employee.employee_first_name = first_name
                    employee.employee_last_name = last_name
                    employee.email = email
                    employee.save(using=db_alias)

                from base.models import Company
                company = Company.objects.using(db_alias).first()
                if not company:
                    company = Company(
                        company=company_name
                    )
                    company.save(using=db_alias)
                else:
                    company.company = company_name
                    company.save(using=db_alias)

                from employee.models import EmployeeWorkInformation
                # Employee.save() automatically creates an EmployeeWorkInformation record.
                # Fetch and update it instead of creating a new one to avoid OneToOne constraint violation.
                work_info = EmployeeWorkInformation.objects.using(db_alias).get(employee_id=employee)
                work_info.company_id = company
                work_info.save(using=db_alias)

        except Exception as e:
            messages.error(request, f"Initialization failed: {str(e)}")
            return render(
                request,
                "tenant_initialize.html",
                {"tenant": tenant, "tenant_slug": tenant_slug},
            )

        tenant.is_ready = True
        tenant.save()

        user = authenticate(request, username=username, password=password)
        login(request, user)
        # login() flushes the session, so we MUST re-add the tenant DB to maintain the fallback context
        request.session["tenant_db"] = db_alias
        request.session["selected_company"] = str(company.id)

        messages.success(request, _("Database initialized successfully."))
        # Redirect to the tenant's actual domain if it's set
        if tenant.domain:
            return redirect(f"http://{tenant.domain}:8000/")
        return redirect("/")

    return render(
        request,
        "tenant_initialize.html",
        {"tenant": tenant, "tenant_slug": tenant_slug},
    )
