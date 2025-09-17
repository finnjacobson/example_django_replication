from django.core.management.base import BaseCommand

from company.models import Employees
from core.services.LastFireService import LastFireService


# python manage.py updateLastFireFromFireRunCommand
class Command(BaseCommand):
    help = "Run updateLastFireFromFireRunCommand"

    def handle(self, *args, **options):
        qs = Employees.objects.all().order_by("id").iterator()
        for emp in qs:
            print("id:", emp.id)
            LastFireService.set_employee_latest_fire_run_date(employee=emp)
        self.stdout.write(self.style.SUCCESS("updateLastFireFromFireRunCommand done.\n"))