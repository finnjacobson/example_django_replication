from datetime import datetime

from django.db import transaction
from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from company.models import Employees_Parameters, Employee_Change_Queue
from core.services.ManifestService import ManifestService
from exchange.models import Contacts_Prop
import logging

PROP_MAP = {
    "MobilePhone": "phone",
    "Email": "email",
    "given_name": "first_name",
    "middle_name": "middle_name",
    "surname": "last_name",
    "job_title": "job_title",
}


def sync_employee_core_fields_from_param(instance: Employees_Parameters):
    logger = logging.getLogger("my_log")

    try:
        prop_name = instance.contacts_prop.property_name
        model_field = PROP_MAP.get(prop_name)
        if not model_field:
            return

        employee = instance.employee
        # if not employee or not employee.id or not Employees.objects.filter(id=employee.id).exists():
        #     return

        updated_fields = []

        # Проверяем, остался ли параметр в БД
        param_exists = Employees_Parameters.objects.filter(
            employee=employee,
            contacts_prop=instance.contacts_prop
        ).exists()

        if not param_exists:
            setattr(employee, model_field, None)
            updated_fields.append(model_field)
        else:
            param_value = (instance.value or "").strip()
            current_value = (getattr(employee, model_field) or "").strip()

            # if prop_name == "Email" and param_value:
            #     param_value = get_unique_email(param_value, employee.contact_id, exclude_employee_id=employee.id)

            if param_value != current_value:
                setattr(employee, model_field, param_value)
                updated_fields.append(model_field)

        if updated_fields:
            try:
                employee.save(update_fields=updated_fields)
            except Exception as e:
                logger.error(f"[sync_param] save failed: employee_id={employee.id}, fields={updated_fields}, error={e}")
    except Exception as e:
        logger.error(f"[sync_param] general error: {e}")


@receiver(post_save, sender=Employees_Parameters)
def sync_employees_parameters_on_save(sender, instance, created, **kwargs):
    sync_employee_core_fields_from_param(instance)
    try_send_employee_to_paychex_if_training_completed(instance)


    if instance.contacts_prop.property_name in ("Manifest Date, 2025", "Manifest Date"):
        transaction.on_commit(lambda: ManifestService.update_is_manifested_flags_from_all_dates(employee_id=instance.employee_id))


    if created:
        create_change_queue(instance)
    else:
        old_value = Employees_Parameters.objects.filter(pk=instance.pk).values_list("value", flat=True).first()
        if old_value != instance.value:
            create_change_queue(instance)


@receiver(post_delete, sender=Employees_Parameters)
def sync_employees_parameters_on_delete(sender, instance, **kwargs):
    sync_employee_core_fields_from_param(instance)


@receiver(pre_save, sender=Employees_Parameters)
def process_value_date(sender, instance, **kwargs):
    if instance.contacts_prop.property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME and instance.value:
        if isinstance(instance.value, datetime):
            instance.value_date = instance.value
            return
        try:
            from core.services.SanitazerService import SanitazerService
            parsed = SanitazerService.normalize_from_str_by_property_type(
                value=instance.value,
                property_type=instance.contacts_prop.property_type,
                output_format=instance.contacts_prop.datetime_format
            )
            if isinstance(parsed, datetime):
                instance.value_date = parsed
            else:
                instance.value_date = None
        except Exception:
            instance.value_date = None
    else:
        instance.value_date = None

def try_send_employee_to_paychex_if_training_completed(instance: Employees_Parameters):
    if instance.contacts_prop.property_name == "Rating" and instance.value == "E":
        print("Rating = E")
        from core.tasks.check_and_send_employee_to_paychex import check_and_send_employee_to_paychex
        check_and_send_employee_to_paychex.apply_async(
            args=[instance.employee.id],
            countdown=60  # 1 минута задержки
        )
        # check_and_send_employee_to_paychex(instance.employee.id)

def create_change_queue(instance: Employees_Parameters):
    Employee_Change_Queue.objects.create(
        employee=instance.employee,
        contacts_prop=instance.contacts_prop,
        new_value=instance.value
    )
