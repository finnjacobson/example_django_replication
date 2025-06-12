from django.db import transaction
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from company.models.Employees import *
from company.services.EmployeesService import find_property_name_by_instance, EmployeesService, update_employee_parameters_raw
from exchange.models import Contacts_Prop


@receiver(post_save, sender=FireCrew)
@receiver(post_save, sender=FireCrewHistory)
@receiver(post_save, sender=ContactsExchange)
@receiver(post_save, sender=EmergencyContact)
@receiver(post_save, sender=MSPA)
@receiver(post_save, sender=IdentificationDocuments)
@receiver(post_save, sender=DispatchingStatus)
@receiver(post_save, sender=CompanyManifest)
@receiver(post_save, sender=DrugTest)
@receiver(post_save, sender=NomexCheckOut)
@receiver(post_save, sender=NomexCheckIn)
@receiver(post_save, sender=EmploymentPacket)
@receiver(post_save, sender=IQCCard)
@receiver(post_save, sender=Interaction)
@receiver(post_save, sender=TaskBook)
@receiver(post_save, sender=Availability)
@receiver(post_save, sender=CurrentAssigned)
@receiver(post_save, sender=Notes)
@receiver(post_save, sender=TrainingType)
@receiver(post_save, sender=Course)
@receiver(post_save, sender=TrainingClass)
@receiver(post_save, sender=Student)
@receiver(post_save, sender=RateOfPay)
@receiver(post_save, sender=Fire)
@receiver(post_save, sender=Crew)
@receiver(post_save, sender=FireRun)
@receiver(post_save, sender=CrewTimeReport)
@receiver(post_save, sender=Evaluation)
@receiver(post_save, sender=DayOnFire)
def sync_emp_relations(sender, instance, **kwargs):
    friendly_name, instance_value = find_property_name_by_instance(instance)
    if friendly_name:
        contacts_prop_instance = Contacts_Prop.objects.get(property_name=friendly_name)
        employees_service = EmployeesService()
        employees_service.set_contact(employee_obj=instance.employee)
        employees_service.set_contact_parameters(contacts_prop_instance, instance_value)
        employees_service.do_update_or_create_contact_parameters(modified_by="signals_for_relations")
        # changed_parameters = employees_service.get_all_changed_parameters_obj()

        if sender == CompanyManifest:
            from core.services.ManifestService import ManifestService
            transaction.on_commit(lambda: ManifestService.update_is_manifested_flags_from_all_dates(employee_id=instance.employee.id))

        # отправка в Exchange
        try:
            # ExchangeApiService.update_exc_contact_by_id_with_data(contact_exc_id=instance.employee.contact_id, data={friendly_name: instance_value})
            from core.tasks import update_exc_contact_by_id_with_data_task
            if settings.DEBUG:
                update_exc_contact_by_id_with_data_task.run(contact_exc_id=instance.employee.contact_id, data={friendly_name: instance_value})
            else:
                update_exc_contact_by_id_with_data_task.delay(contact_exc_id=instance.employee.contact_id, data={friendly_name: instance_value})
        except Exception:
            import logging
            print("================ERROR sync_emp_relations================")
            print("User_id: ", instance.employee.contact_id)
            print("data: ", {friendly_name: instance_value})
            logger = logging.getLogger("my_log")
            logger.error(
                "\n================ ERROR sync_emp_relations ================\n"
                f"User_id    : {instance.employee.contact_id}\n"
                f"friendly_name : {friendly_name}\n\n\n"
                f"param_value   : {instance_value}\n\n\n"
            )

@receiver(post_delete, sender=FireCrew)
@receiver(post_delete, sender=FireCrewHistory)
@receiver(post_delete, sender=ContactsExchange)
@receiver(post_delete, sender=EmergencyContact)
@receiver(post_delete, sender=MSPA)
@receiver(post_delete, sender=IdentificationDocuments)
@receiver(post_delete, sender=DispatchingStatus)
@receiver(post_delete, sender=CompanyManifest)
@receiver(post_delete, sender=DrugTest)
@receiver(post_delete, sender=NomexCheckOut)
@receiver(post_delete, sender=NomexCheckIn)
@receiver(post_delete, sender=EmploymentPacket)
@receiver(post_delete, sender=IQCCard)
@receiver(post_delete, sender=Interaction)
@receiver(post_delete, sender=TaskBook)
@receiver(post_delete, sender=Availability)
@receiver(post_delete, sender=CurrentAssigned)
@receiver(post_delete, sender=Notes)
@receiver(post_delete, sender=TrainingType)
@receiver(post_delete, sender=Course)
@receiver(post_delete, sender=TrainingClass)
@receiver(post_delete, sender=Student)
@receiver(post_delete, sender=RateOfPay)
@receiver(post_delete, sender=Fire)
@receiver(post_delete, sender=Crew)
@receiver(post_delete, sender=FireRun)
@receiver(post_delete, sender=CrewTimeReport)
@receiver(post_delete, sender=Evaluation)
@receiver(post_delete, sender=DayOnFire)
def delete_emp_relations(sender, instance, **kwargs):
    result = find_property_name_by_instance(instance)
    if not result:
        return

    friendly_name, _ = result
    if not friendly_name:
        return


    contacts_prop_instance = Contacts_Prop.objects.get(property_name=friendly_name)
    employees_service = EmployeesService()
    employees_service.set_contact(employee_obj=instance.employee)
    employees_service.set_contact_parameters(contacts_prop_instance, None)
    employees_service.do_update_or_create_contact_parameters(modified_by="signals_for_relations")
    # changed_parameters = employees_service.get_all_changed_parameters_obj()

    if sender == CompanyManifest:
        from core.services.ManifestService import ManifestService
        transaction.on_commit(lambda: ManifestService.update_is_manifested_flags_from_all_dates(employee_id=instance.employee.id))

    # отправка в Exchange
    try:
        # ExchangeApiService.update_exc_contact_by_id_with_data(contact_exc_id=instance.employee.contact_id, data={friendly_name: None})
        from core.tasks import update_exc_contact_by_id_with_data_task
        if settings.DEBUG:
            update_exc_contact_by_id_with_data_task.run(contact_exc_id=instance.employee.contact_id, data={friendly_name: None})
        else:
            update_exc_contact_by_id_with_data_task.delay(contact_exc_id=instance.employee.contact_id, data={friendly_name: None})
    except Exception:
        import logging
        print("================ERROR delete_emp_relations================")
        print("User_id: ", instance.employee.contact_id)
        print("data: ", {friendly_name: friendly_name})
        logger = logging.getLogger("my_log")
        logger.error(
            "\n================ ERROR delete_emp_relations ================\n"
            f"User_id    : {instance.employee.contact_id}\n"
            f"friendly_name : {friendly_name}\n\n\n"
            f"param_value   : {None}\n\n\n"
        )


@receiver(post_save, sender=Availability)
def handle_availability(sender, instance, **kwargs):
    # logic for Availabilty Object
    # we dont always sync every field into the object
    # depending on the item selected we sync different fields
    #
    # for all items on list:
    # date of change is always today
    #
    # if not currently available
    # sync "Date of Expected Future Change Field" -> Available for Dispatch
    # -sync "Current Location" -> Current State Dispatching From
    # =sync:  date of change = today
    # -sync Travel Time
    #
    # If changed to
    # Available
    # -Sync ready date = today in excange, djanga and privser -> Ready
    # -sync "Current Location" -> Current State Dispatching From
    # =sync:  date of change = today
    # -sync Travel Time
    #
    # Injured
    # -sync "Date of Expected Future Change Field" -> Available for Dispatch
    # -sync "Current Location" -> Current State Dispatching From
    # =sync:  date of change = today
    # -sync Travel Time
    #
    # All other selection on list
    # =sync:  date of change = today
    if instance.availability_status in ("Not Currently Available", "Injured"):
        updated_data = {
            Contacts_Prop.objects.get(property_name="Available for Dispatch"): instance.date_of_expected_future_change,
            Contacts_Prop.objects.get(property_name="Ready"): None
        }
        update_employee_parameters_raw(employee=instance.employee, parameters=updated_data)
        # print("Available for Dispatch::::::::::::::::", instance.date_of_expected_future_change)
    if instance.availability_status in ("Available",):
        updated_data = {
            Contacts_Prop.objects.get(property_name="Available for Dispatch"): None,
            Contacts_Prop.objects.get(property_name="Ready"): instance.date_of_expected_future_change
        }
        update_employee_parameters_raw(employee=instance.employee, parameters=updated_data)
        # print("Ready::::::::::::::::", instance.date_of_expected_future_change)