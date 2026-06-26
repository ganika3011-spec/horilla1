"""
management/commands/create_tenant.py

Usage:
    python manage.py create_tenant --name "Acme Corp" --slug acme
    python manage.py create_tenant --name "XYZ Ltd" --slug xyz --engine postgresql \
        --db-host localhost --db-port 5432 --db-user postgres --db-password secret

Creates a Tenant record in the public DB and runs all Horilla migrations
on the new tenant's database.
"""

import os

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.utils.text import slugify


class Command(BaseCommand):
    help = "Provision a new tenant with its own dedicated database."

    def add_arguments(self, parser):
        parser.add_argument("--name", required=False, default=None, help="Human-readable company name")
        parser.add_argument(
            "--slug",
            default=None,
            help="URL slug (auto-derived from name if omitted)",
        )
        parser.add_argument(
            "--domain",
            default=None,
            help="Optional custom domain, e.g. acme.yourdomain.com",
        )
        parser.add_argument(
            "--engine",
            default=None,
            choices=["sqlite3", "postgresql"],
            help="Database engine for this tenant (default: sqlite3)",
        )
        # PostgreSQL options
        parser.add_argument("--db-name", default=None, help="Database name (PostgreSQL)")
        parser.add_argument("--db-host", default=None, help="DB host (PostgreSQL)")
        parser.add_argument("--db-port", default=None, help="DB port (PostgreSQL)")
        parser.add_argument("--db-user", default=None, help="DB user (PostgreSQL)")
        parser.add_argument("--db-password", default=None, help="DB password (PostgreSQL)")

    def handle(self, *args, **options):
        from tenant_registry.models import Tenant

        name = options["name"]
        interactive = False
        if not name:
            interactive = True
            try:
                name = input("Enter Company/Tenant Name: ").strip()
                while not name:
                    name = input("Company Name cannot be empty. Enter Company/Tenant Name: ").strip()
            except (KeyboardInterrupt, EOFError):
                self.stdout.write("\nOperation cancelled.")
                return

        slug = options["slug"]
        if not slug:
            default_slug = slugify(name)
            if interactive:
                try:
                    slug_input = input(f"Enter URL Slug [default: {default_slug}]: ").strip()
                    slug = slug_input if slug_input else default_slug
                except (KeyboardInterrupt, EOFError):
                    self.stdout.write("\nOperation cancelled.")
                    return
            else:
                slug = default_slug

        domain = options["domain"]
        if domain is None and interactive:
            try:
                domain_input = input("Enter Custom Domain (optional, press Enter to skip): ").strip()
                domain = domain_input if domain_input else None
            except (KeyboardInterrupt, EOFError):
                self.stdout.write("\nOperation cancelled.")
                return

        engine_short = options["engine"]
        if not engine_short:
            if interactive:
                try:
                    engine_input = input("Enter Database Engine (sqlite3/postgresql) [default: sqlite3]: ").strip().lower()
                    if not engine_input:
                        engine_short = "sqlite3"
                    elif engine_input in ["sqlite3", "postgresql"]:
                        engine_short = engine_input
                    else:
                        self.stdout.write(self.style.WARNING("Invalid choice. Defaulting to sqlite3."))
                        engine_short = "sqlite3"
                except (KeyboardInterrupt, EOFError):
                    self.stdout.write("\nOperation cancelled.")
                    return
            else:
                engine_short = "sqlite3"

        # ── Resolve DB engine and name ──────────────────────────────────────
        if engine_short == "sqlite3":
            engine = "django.db.backends.sqlite3"
            db_name = os.path.join(
                settings.BASE_DIR, f"tenant_{slug.replace('-', '_')}.sqlite3"
            )
            db_host = db_port = db_user = db_password = ""
        else:
            engine = "django.db.backends.postgresql"
            db_name = options["db_name"]
            if not db_name:
                default_db = f"tenant_{slug.replace('-', '_')}"
                if interactive:
                    try:
                        db_name_input = input(f"Enter PostgreSQL DB Name [default: {default_db}]: ").strip()
                        db_name = db_name_input if db_name_input else default_db
                    except (KeyboardInterrupt, EOFError):
                        self.stdout.write("\nOperation cancelled.")
                        return
                else:
                    db_name = default_db

            db_host = options["db_host"] or "localhost"
            if interactive and not options["db_host"]:
                try:
                    db_host_input = input("Enter PostgreSQL DB Host [default: localhost]: ").strip()
                    db_host = db_host_input if db_host_input else "localhost"
                except (KeyboardInterrupt, EOFError):
                    self.stdout.write("\nOperation cancelled.")
                    return

            db_port = options["db_port"] or "5432"
            if interactive and not options["db_port"]:
                try:
                    db_port_input = input("Enter PostgreSQL DB Port [default: 5432]: ").strip()
                    db_port = db_port_input if db_port_input else "5432"
                except (KeyboardInterrupt, EOFError):
                    self.stdout.write("\nOperation cancelled.")
                    return

            db_user = options["db_user"] or ""
            if interactive and not options["db_user"]:
                try:
                    db_user = input("Enter PostgreSQL DB User: ").strip()
                except (KeyboardInterrupt, EOFError):
                    self.stdout.write("\nOperation cancelled.")
                    return

            db_password = options["db_password"] or ""
            if interactive and not options["db_password"]:
                try:
                    import getpass
                    db_password = getpass.getpass("Enter PostgreSQL DB Password: ")
                except (KeyboardInterrupt, EOFError):
                    self.stdout.write("\nOperation cancelled.")
                    return

        # ── Duplicate check ─────────────────────────────────────────────────
        if Tenant.objects.filter(slug=slug).exists():
            raise CommandError(
                f"A tenant with slug '{slug}' already exists. "
                "Use a different --slug."
            )

        # ── Create Tenant record in public DB ───────────────────────────────
        tenant = Tenant.objects.create(
            name=name,
            slug=slug,
            domain=domain,
            db_engine=engine,
            db_name=db_name,
            db_host=db_host,
            db_port=db_port,
            db_user=db_user,
            db_password=db_password,
        )
        self.stdout.write(self.style.SUCCESS(f"✔  Tenant record created: {tenant}"))

        # ── Register DB connection in Django settings ────────────────────────
        alias = tenant.db_alias
        settings.DATABASES[alias] = tenant.get_db_config()

        # ── Pin thread-local so RunPython migrations use the correct DB ─────
        from horilla.horilla_middlewares import _thread_locals
        _thread_locals.tenant_db = alias

        # ── Run all Horilla migrations on the new tenant DB ─────────────────
        self.stdout.write(f"\n⟳  Running migrations on database '{alias}'…\n")
        try:
            call_command("migrate", "--database", alias, verbosity=1)
        except Exception as exc:
            # Roll back the Tenant record if migrations fail
            _thread_locals.tenant_db = None
            tenant.delete()
            raise CommandError(
                f"Migrations failed on '{alias}'. Tenant record removed.\n"
                f"Error: {exc}"
            )
        finally:
            _thread_locals.tenant_db = None

        self.stdout.write(self.style.SUCCESS(f"\n✔  Migrations complete on '{alias}'."))

        # ── Summary ─────────────────────────────────────────────────────────
        self.stdout.write("\n" + "─" * 60)
        self.stdout.write(self.style.SUCCESS("Tenant provisioned successfully!"))
        self.stdout.write(f"  Name      : {tenant.name}")
        self.stdout.write(f"  Slug      : {tenant.slug}")
        self.stdout.write(f"  DB alias  : {alias}")
        self.stdout.write(f"  DB name   : {db_name}")
        self.stdout.write(f"  Login URL : http://localhost:8000/t/{slug}/login")
        self.stdout.write("─" * 60)
        self.stdout.write(
            "\nNext step: create a superuser for this tenant:\n"
            f"  python manage.py createsuperuser --database {alias}\n"
        )
