from django.core.management.base import BaseCommand

from company.models import Employees_Parameters, Employees


from exchange.models import Contacts_Prop

# Проверка на совпадение Contacts_Prop и Employee свойств прямо в этой таблице
def sync_employees_fields():
    FIELDS_MAP = {
        "MobilePhone": "phone",
        # "Email": "email",
        "given_name": "first_name",
        "middle_name": "middle_name",
        "surname": "last_name",
        "job_title": "job_title",
    }

    # Получаем property_name -> id
    props = Contacts_Prop.objects.filter(property_name__in=FIELDS_MAP.keys())
    props_dict = {p.property_name: p.id for p in props}

    employees = Employees.objects.all().prefetch_related("employees_parameters_entries")

    for employee in employees:
        params_map = {
            p.contacts_prop.property_name: p for p in employee.employees_parameters_entries.all()
            if p.contacts_prop.property_name in FIELDS_MAP
        }

        for prop_name, model_field in FIELDS_MAP.items():
            param_obj = params_map.get(prop_name)
            employee_val = getattr(employee, model_field, "")
            param_val = param_obj.value if param_obj else ""

            if employee_val and param_val:
                if str(employee_val).strip() != str(param_val).strip():
                    print(f"Desync at employee {employee.id} field '{model_field}': '{employee_val}' != '{param_val}'")
                    break
                    # raise Exception(f"Desync at employee {employee.id} field '{model_field}': '{employee_val}' != '{param_val}'")

            elif employee_val and not param_val:
                Employees_Parameters.objects.create(
                    employee=employee,
                    contacts_prop_id=props_dict[prop_name],
                    value=employee_val,
                )

            elif not employee_val and param_val:
                setattr(employee, model_field, param_val)
                employee.save(update_fields=[model_field])


# python manage.py empParamsToEmpCommand
class Command(BaseCommand):
    help = "Run empParamsToEmpCommand"

    def handle(self, *args, **options):
        sync_employees_fields()
        print("END")
        exit()

"""
SELECT e.id AS employee_id,
       e.phone AS emp_phone,
       ep_phone.value AS param_phone,
#        e.email AS emp_email,
#        ep_email.value AS param_email,
       e.first_name AS emp_first_name,
       ep_first.value AS param_first_name,
       e.middle_name AS emp_middle_name,
       ep_middle.value AS param_middle_name,
       e.last_name AS emp_last_name,
       ep_last.value AS param_last_name,
       e.job_title AS emp_job_title,
       ep_job.value AS param_job_title
FROM company_employees e
LEFT JOIN company_employees_parameters ep_phone
  ON ep_phone.employees_id = e.id AND ep_phone.contacts_prop_id = (
      SELECT id FROM exchange_contacts_prop WHERE property_name = 'MobilePhone' LIMIT 1
)
# LEFT JOIN company_employees_parameters ep_email
#   ON ep_email.employees_id = e.id AND ep_email.contacts_prop_id = (
#       SELECT id FROM exchange_contacts_prop WHERE property_name = 'Email' LIMIT 1
# )
LEFT JOIN company_employees_parameters ep_first
  ON ep_first.employees_id = e.id AND ep_first.contacts_prop_id = (
      SELECT id FROM exchange_contacts_prop WHERE property_name = 'given_name' LIMIT 1
)
LEFT JOIN company_employees_parameters ep_middle
  ON ep_middle.employees_id = e.id AND ep_middle.contacts_prop_id = (
      SELECT id FROM exchange_contacts_prop WHERE property_name = 'middle_name' LIMIT 1
)
LEFT JOIN company_employees_parameters ep_last
  ON ep_last.employees_id = e.id AND ep_last.contacts_prop_id = (
      SELECT id FROM exchange_contacts_prop WHERE property_name = 'surname' LIMIT 1
)
LEFT JOIN company_employees_parameters ep_job
  ON ep_job.employees_id = e.id AND ep_job.contacts_prop_id = (
      SELECT id FROM exchange_contacts_prop WHERE property_name = 'job_title' LIMIT 1
)
WHERE
    COALESCE(e.phone, '')     <> COALESCE(ep_phone.value, '')
#  OR COALESCE(e.email, '')     <> COALESCE(ep_email.value, '')
 OR COALESCE(e.first_name, '')<> COALESCE(ep_first.value, '')
 OR COALESCE(e.middle_name, '')<> COALESCE(ep_middle.value, '')
 OR COALESCE(e.last_name, '') <> COALESCE(ep_last.value, '')
 OR COALESCE(e.job_title, '') <> COALESCE(ep_job.value, '');
"""
