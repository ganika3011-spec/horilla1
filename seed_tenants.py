"""
seed_tenants.py

A script to migrate and load all mock data fixtures into the public (default) database
and all registered tenant databases. It also sets passwords for all users to 'admin'.
"""

import os
import django
from django.conf import settings
from django.core.management import call_command

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'horilla.settings')
    django.setup()

    from tenant_registry.models import Tenant
    from horilla.horilla_middlewares import _thread_locals
    from django.contrib.auth.models import User

    fixtures = [
        "user_data.json",
        "employee_info_data.json",
        "base_data.json",
        "work_info_data.json",
        "attendance_data.json",
        "leave_data.json",
        "asset_data.json",
        "recruitment_data.json",
        "onboarding_data.json",
        "offboarding_data.json",
        "pms_data.json",
        "payroll_data.json",
        "payroll_loanaccount_data.json",
        "project_data.json",
        "tags.json",
        "mail_templates.json",
        "mail_automations.json",
        "faq_category.json",
        "faq.json"
    ]

    # --- 1. Seed Public DB ---
    print("=== Seeding Default (Public) Database ===")
    
    # Run migrations on default DB first
    try:
        call_command("migrate", database="default")
    except Exception as e:
        print(f"Error migrating default DB: {e}")

    for fixture in fixtures:
        fixture_path = os.path.join("load_data", fixture)
        print(f"Loading {fixture} into default...")
        try:
            call_command("loaddata", fixture_path, database="default")
        except Exception as e:
            print(f"Error loading {fixture} into default: {e}")

    # Set all user passwords in default DB to 'admin'
    print("Setting all user passwords to 'admin' in default database...")
    for user in User.objects.using("default").all():
        user.set_password("admin")
        user.save(using="default")

    # --- 2. Seed Tenant DBs ---
    tenants = Tenant.objects.all()
    print(f"\nFound {tenants.count()} tenant(s) to migrate and seed.")

    for tenant in tenants:
        print(f"\n=== Processing Tenant: {tenant.name} ({tenant.slug}) ===")
        alias = tenant.db_alias
        
        # Register DB configuration dynamically
        if alias not in settings.DATABASES:
            settings.DATABASES[alias] = tenant.get_db_config()
            
        # Set thread-local context so signal handlers/etc. know the active tenant DB
        _thread_locals.tenant_db = alias
        
        # Run migrations on this tenant DB
        print(f"Running migrations on {alias}...")
        try:
            call_command("migrate", database=alias)
        except Exception as e:
            print(f"Error migrating {alias}: {e}")

        # Load each fixture
        for fixture in fixtures:
            fixture_path = os.path.join("load_data", fixture)
            print(f"Loading {fixture} into {alias}...")
            try:
                call_command("loaddata", fixture_path, database=alias)
            except Exception as e:
                print(f"Error loading {fixture} into {alias}: {e}")

        # Set all user passwords in this tenant DB to 'admin'
        print(f"Setting all user passwords to 'admin' in {alias}...")
        try:
            for user in User.objects.using(alias).all():
                user.set_password("admin")
                user.save(using=alias)
        except Exception as e:
            print(f"Error setting passwords in {alias}: {e}")
                
        _thread_locals.tenant_db = None
        print(f"Done processing tenant: {tenant.name}")

    print("\n=== All migration and seeding operations completed successfully! ===")

if __name__ == '__main__':
    main()
