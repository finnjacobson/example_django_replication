import logging

from django.db.models.signals import pre_save
from django.dispatch import receiver

from company.models.Employees import *
from core.tasks import update_exc_contact_by_id_with_data_task


@receiver(pre_save, sender=Employees)
def handle_crew(sender, instance, update_fields=None, **kwargs):
    # if not (update_fields and len(update_fields) == 1 and "fire_crew" in update_fields):
    #     return
    # if not getattr(instance, "_from_fire_crew_update", False):
    #     return
    try:
        old = Employees.objects.get(pk=instance.pk)
        if old.fire_crew_id == instance.fire_crew_id:
            return  # не изменилось — выходим
        try:
            fire_crew = instance.fire_crew
            if fire_crew:
                param_value = fire_crew.name
            else:
                param_value = None
            update_exc_contact_by_id_with_data_task.delay(contact_exc_id=instance.contact_id, data={"Crew": param_value})
        except Exception as e:
            logger = logging.getLogger("my_log")
            logger.error(
                "\n================ ERROR handle_availability\n"
                f"file           : signals_for_employees.py\n"
                f"error_message  : {str(e)}\n"
            )
    except Employees.DoesNotExist:
        pass  # новый объект, можно продолжать
