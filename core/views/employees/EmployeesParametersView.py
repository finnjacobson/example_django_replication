import json

from django.conf import settings
from django.http import JsonResponse, HttpResponseBadRequest

from company.models import Employees
from company.services.EmployeesService import EmployeesService
from exchange.models import Contacts_Prop


def update_employee_parameters(request):
    if request.method != "POST":
        return HttpResponseBadRequest("Only POST allowed")

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return HttpResponseBadRequest("Invalid JSON")


    employee_id = data.pop("employee_id")
    csrfmiddlewaretoken = data.pop("csrfmiddlewaretoken", None)

    employee = Employees.objects.get(id=employee_id)
    # employee.last_modified_time = datetime.now().astimezone()
    employee.last_modified_name = request.user.username
    employee.save()

    employees_service = EmployeesService()
    employees_service.set_contact(employee_obj=employee)

    updated_data = {}
    for param_id, param_value in data.items():
        contacts_prop_obj = Contacts_Prop.objects.get(id=param_id)
        employees_service.set_contact_parameters(contacts_prop_obj, param_value)
        updated_data[contacts_prop_obj.property_name] = param_value


    employees_service.do_update_or_create_contact_parameters(modified_by=request.user.username)
    changed_parameters = employees_service.get_all_changed_parameters_obj()

    # отправка в Exchange
    if updated_data:
        # ExchangeApiService.update_exc_contact_by_id_with_data(contact_exc_id=employee.contact_id, data=updated_data)
        from core.tasks import update_exc_contact_by_id_with_data_task
        if settings.DEBUG:
            update_exc_contact_by_id_with_data_task.run(contact_exc_id=employee.contact_id, data=updated_data)
        else:
            update_exc_contact_by_id_with_data_task.delay(contact_exc_id=employee.contact_id, data=updated_data)

    if changed_parameters and len(changed_parameters) > 0:
        from synchronization.services.SyncInstantService import SyncInstantService
        SyncInstantService.handle_changed_properties_exchange(employee_obj=employee, changed_properties_exchange=changed_parameters)

    return JsonResponse({"status": "ok"})
