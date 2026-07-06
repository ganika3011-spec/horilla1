import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'horilla.settings')
django.setup()

from employee.models import Employee

try:
    emp = Employee(
        employee_first_name="Test",
        employee_last_name="User",
        email="testemployee@horilla.com",
        phone="Test@1234",
        is_active=True
    )
    emp.save()
    print("Employee created successfully!")
    print("Username: testemployee@horilla.com")
    print("Password: Test@1234")
except Exception as e:
    print(f"Failed to create employee: {e}")
