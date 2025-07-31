from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404

from company.models import DispatchStatus
from company.services.EmployeesService import EmployeesService
from core.tasks import handle_sync_delivery_log_task
from dispatch.models import Dispatch
from django.db import transaction

from dispatch.models.Dispatch import Status
from exchange.models import Contacts_Prop
from synchronization.models import Sync_Delivery_Logs
from synchronization.services.SyncDeliveryService import SyncDeliveryService


@staff_member_required
def dispatch_set_global_status(request, status, obj_id):
    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    dispatch = get_object_or_404(Dispatch, id=obj_id)
    dispatch_status = None
    employee_status = None
    if status == "Not On Fire":
        dispatch_status = Status.NOT_ON_FIRE
        employee_status = DispatchStatus.NOT_ON_FIRE.value[0]
    if status == "On Fire":
        dispatch_status = Status.ON_FIRE
        employee_status = DispatchStatus.ON_FIRE.value[0]
    # print("status:", status)
    # print("obj_id:", dispatch.id)

    # exit()

    username = request.user.username if request.user.is_authenticated else "django"

    with transaction.atomic():
        if dispatch_status:
            dispatch.status = dispatch_status
            dispatch.save()

        # if dispatch.crew:
        #     dispatch.crew.visible = False  # или false — зависит от твоей логики
        #     dispatch.crew.save(update_fields=["visible"])  # нет статуса у FireCrew, если нужно — добавляй

        if dispatch.equipment_group:
            eg = dispatch.equipment_group
            eg.status = dispatch_status
            # print("eg", eg)
            eg.save(update_fields=["status"])

            for itemset in [
                eg.nomex_entries.all(),
                eg.saws_entries.all(),
                eg.truck_entries.all(),
                eg.radio_entries.all(),
                eg.phone_entries.all()
            ]:
                for item in itemset:
                    item.status = status
                    # print("item", item)
                    item.save(update_fields=["status"])

        if dispatch.crew:
            employees = dispatch.crew.employees.all()
            for employee in employees:
                if employee_status:
                    # print("emp", employee.email)

                    param_name = "Dispatch Call Status"

                    contacts_prop_obj = Contacts_Prop.objects.get(property_name=param_name)
                    param_value = employee_status
                    # print("param_value", param_value)

                    employee.last_modified_name = username
                    employee.save()


                    employees_service = EmployeesService()
                    employees_service.set_contact(employee_obj=employee)

                    employees_service.set_contact_parameters(contacts_prop_obj, param_value)

                    employees_service.do_update_or_create_contact_parameters(modified_by=username)
                    changed_parameters = employees_service.get_all_changed_parameters_obj()
                    old_parameters = employees_service.get_old_parameters_obj()

                    # print("changed_parameters:", changed_parameters)
                    # print("old_parameters:", old_parameters)

                    sync_delivery_log_ids = SyncDeliveryService.add_sync_delivery_log(
                        employee=employee,
                        changed_parameters=changed_parameters,
                        old_parameters=old_parameters,
                        target_system=Sync_Delivery_Logs.TargetSystemChoices.PRIVSER,
                        modified_by=username
                    )
                    for sync_delivery_log_id in sync_delivery_log_ids:
                        if settings.DEBUG:
                            handle_sync_delivery_log_task.run(sync_delivery_log_id)
                        else:
                            transaction.on_commit(lambda sync_id=sync_delivery_log_id: handle_sync_delivery_log_task.delay(sync_id))
                            # handle_sync_delivery_log_task.delay(sync_delivery_log_id)

                    sync_delivery_log_ids = SyncDeliveryService.add_sync_delivery_log(
                        employee=employee,
                        changed_parameters=changed_parameters,
                        old_parameters=old_parameters,
                        target_system=Sync_Delivery_Logs.TargetSystemChoices.EXCHANGE,
                        modified_by=username
                    )
                    for sync_delivery_log_id in sync_delivery_log_ids:
                        if settings.DEBUG:
                            handle_sync_delivery_log_task.run(sync_delivery_log_id)
                        else:
                            transaction.on_commit(lambda sync_id=sync_delivery_log_id: handle_sync_delivery_log_task.delay(sync_id))

    referer = request.META.get("HTTP_REFERER", "/admin/")
    return HttpResponseRedirect(referer)
