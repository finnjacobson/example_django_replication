from datetime import datetime

from django.core.management.base import BaseCommand

from company.models import Employees_Parameters

from django.db import transaction


# python manage.py valueToDateForSystemTimeCommand
class Command(BaseCommand):
    help = "Run valueToDateForSystemTimeCommand"

    def handle(self, *args, **options):

        with transaction.atomic():
            params = Employees_Parameters.objects.select_related("contacts_prop").all()

            for param in params:
                if param.contacts_prop.property_type == "SystemTime" and param.value and not param.value_date:
                    try:
                        datetime_format = param.contacts_prop.datetime_format
                        param.value_date = datetime.strptime(param.value, datetime_format)
                    except (ValueError, TypeError):
                        param.value_date = None  # Если формат неправильный или значение пустое

                    param.save(update_fields=["value_date"])

        print("END")
        exit()

"""
SELECT cp.property_name,
       COUNT(ep.id)         AS total_with_value,
       COUNT(ep.value_date) AS total_with_value_date
FROM company_employees_parameters ep
         JOIN exchange_contacts_prop cp ON ep.contacts_prop_id = cp.id
WHERE cp.property_type = 'SystemTime'
  AND ep.value IS NOT NULL
  AND ep.value != ''
GROUP BY cp.property_name
ORDER BY total_with_value DESC;
"""
