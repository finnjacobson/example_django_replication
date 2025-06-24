from django.core.management.base import BaseCommand

from company.models import Employees
from company.services.EmployeesService import EmployeesService
from exchange.models import Contacts_Prop

# python manage.py testChangeParamCommand
class Command(BaseCommand):
    help = "Run testChangeParamCommand"

    def add_arguments(self, parser):
        parser.add_argument(
            "--param",
            type=str,
            help="Param",
        )

    def handle(self, *args, **options):

        param = options.get("param")

        email = "Test12@Automation.com"

        employee = Employees.objects.get(email=email)

        employees_service = EmployeesService()
        employees_service.set_contact(employee_obj=employee)

        data = {
            "123": "JT-new-113",
            "140": "FN-new-112",
        }

        updated_data = {}
        for param_id, param_value in data.items():
            contacts_prop_obj = Contacts_Prop.objects.get(id=param_id)
            employees_service.set_contact_parameters(contacts_prop_obj, param_value)
            updated_data[contacts_prop_obj.property_name] = param_value

        employees_service.do_update_or_create_contact_parameters(modified_by="Test_new")
        changed_parameters = employees_service.get_all_changed_parameters_obj()
        old_parameters = employees_service.get_old_parameters_obj()



        print("updated_data", updated_data)
        print("changed_parameters", changed_parameters)
        print("old_parameters", old_parameters)