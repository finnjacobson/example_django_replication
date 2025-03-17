from datetime import datetime
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from company.models import Employees_Parameters, Employees
from exchange.models import Contacts_Prop

@receiver(post_save, sender=Employees_Parameters)
def sync_employees_parameters(sender, instance, **kwargs):
    employees_to_update = {}

    if instance.contacts_prop.property_name == "MobilePhone":
        employees_to_update["phone"] = instance.value
    if instance.contacts_prop.property_name == "Email":
        employees_to_update["email"] = instance.value
    elif instance.contacts_prop.property_name == "given_name":
        employees_to_update["first_name"] = instance.value
    elif instance.contacts_prop.property_name == "middle_name":
        employees_to_update["middle_name"] = instance.value
    elif instance.contacts_prop.property_name == "surname":
        employees_to_update["last_name"] = instance.value
    elif instance.contacts_prop.property_name == "job_title":
        employees_to_update["job_title"] = instance.value

    if employees_to_update:
        Employees.objects.filter(pk=instance.employee.id).update(**employees_to_update)

@receiver(pre_save, sender=Employees_Parameters)
def process_value_date(sender, instance, **kwargs):
    if instance.contacts_prop.property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME and instance.value:
        try:
            instance.value_date = datetime.strptime(instance.value, instance.contacts_prop.datetime_format)
        except (ValueError, TypeError):
            instance.value_date = None
    else:
        instance.value_date = None



# @receiver(post_save, sender=Employees_Parameters)
# def update_related_tables(sender, instance, **kwargs):
#     # created = kwargs.get('created', False)
#     # if created:
#     #     print("Новая запись Employees_Parameters была создана")
#     # else:
#     #     print("Существующая запись Employees_Parameters была обновлена")
#
#     print("employees_parameters_id", instance.employees_parameters_id)
#
#     if instance.employees_parameters.property_name == 'MSPA Number':
#         mspa = MSPA.objects.filter(employee=instance.employee).last()
#         if mspa:
#             mspa.MSPA_number = instance.value
#             # mspa.modified_by = instance.modified_by
#             mspa.save()
#         else:
#             MSPA.objects.create(
#                 employee=instance.employee,
#                 MSPA_number=instance.value,
#             )
#
#     elif instance.employees_parameters_id == 'Identification_type':
#         # Подобная логика для IdentificationDocuments
#         id_doc = IdentificationDocuments.objects.filter(contact=instance.employee).first()
#         if id_doc:
#             id_doc.type = instance.value
#             id_doc.modified_by = instance.modified_by
#             id_doc.save()
