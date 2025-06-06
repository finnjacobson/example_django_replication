import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from company.models.Employees import *
from company.services.EmployeesService import update_employee_parameters_raw
from exchange.models import Contacts_Prop


@receiver(post_save, sender=Employees)
def handle_availability(sender, instance, **kwargs):
    try:
        fire_crew = instance.fire_crew
        if fire_crew:
            # print("fire_crew name:", fire_crew.name, type(fire_crew.name))
            updated_data = {
                Contacts_Prop.objects.get(property_name="Crew"): fire_crew.name,
            }
        else:
            # print("fire_crew name:", "None")
            updated_data = {
                Contacts_Prop.objects.get(property_name="Crew"): None,
            }

        update_employee_parameters_raw(employee=instance, parameters=updated_data)
    except Exception as e:
        logger = logging.getLogger("my_log")
        logger.error(
            "\n================ ERROR handle_availability\n"
            f"file           : signals_for_employees.py\n"
            f"error_message  : {str(e)}\n"
        )
