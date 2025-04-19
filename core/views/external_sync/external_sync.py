from django.views import View
from django.shortcuts import render
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.contrib.admin.views.decorators import staff_member_required

from company.models import Employees_Parameters
from core.models import Saved_Filter
from privser.models import Custom_Fields, Contacts_Parameters
from privser.models import Contacts as ContactsPrivser
from synchronization.services.SyncInstantService import SyncInstantService


def get_employees_by_filter(filter_id: int):
    from company.views.EmployeesParametersAjaxView import (
        get_relation_param_to_annotation,
        get_employees_all_prefetch_related,
        parse_or_filter_groups,
        apply_all_filters_with_or
    )

    filter_obj = Saved_Filter.objects.get(id=filter_id)
    display_fields = filter_obj.columns
    params = filter_obj.params

    relation_map = get_relation_param_to_annotation()

    employees_qs = get_employees_all_prefetch_related().order_by("-updated_at")

    for field in display_fields:
        if field in relation_map and relation_map[field]:
            alias, annotation = relation_map[field]
            employees_qs = employees_qs.annotate(**{alias: annotation})

    or_filter_groups = parse_or_filter_groups(params.items())
    employees_qs = apply_all_filters_with_or(employees_qs, or_filter_groups)

    return employees_qs


@method_decorator(staff_member_required, name="dispatch")
class ExternalSyncView(View):
    template_name = "admin/external_sync/external_sync.html"

    def get(self, request, *args, **kwargs):
        title = "External Sync"

        filters = list(Saved_Filter.objects.values("id", "name"))

        custom_fields_instance = Custom_Fields.objects.filter(
            privser_name__isnull=False,
            exchange_property__isnull=False,
            no_sync=False
        ).order_by("privser_name")

        context = {
            "title": title,
            "filters": filters,
            "custom_fields": custom_fields_instance,
        }
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        direction = request.POST.get("direction")
        employee_filter_id = request.POST.get("employee_filter")
        selected_fields = request.POST.getlist("fields")

        print("Direction:", direction)
        print("Filter:", employee_filter_id)
        print("Selected fields:", selected_fields)

        employees_qs = get_employees_by_filter(employee_filter_id)
        
        if direction == "exc_to_privser":
            for emp in employees_qs:
                changed_properties_new = {}
                contact_privser_obj = ContactsPrivser.objects.filter(email=emp.email).first()
                if contact_privser_obj:
                    for custom_fields_id in selected_fields:
                        custom_fields_instance = Custom_Fields.objects.filter(id=custom_fields_id).first()

                        if custom_fields_instance:
                            # print("contact_privser_obj.id", contact_privser_obj.id)
                            # print("custom_fields_instance.privser_name", custom_fields_instance.privser_name)
                            contacts_parameters_instance = Contacts_Parameters.objects.filter(
                                name__in=[custom_fields_instance.privser_id, custom_fields_instance.privser_name],
                                contacts=contact_privser_obj).first()
                            if contacts_parameters_instance:
                                contacts_prop_instance = custom_fields_instance.exchange_property
                                changed_properties_new[contacts_prop_instance] = contacts_parameters_instance.value
                                # changed_properties_new[contacts_prop_instance.property_name] = contacts_parameters_instance.value


                    # print(changed_properties_new)
                    SyncInstantService.handle_changed_properties_exchange(employee_obj=emp, changed_properties_exchange=changed_properties_new)



        if direction == "privser_to_exc":
            for emp in employees_qs:
                changed_properties_new = {}
                contact_privser_obj = ContactsPrivser.objects.filter(email=emp.email).first()
                if contact_privser_obj:
                    for custom_fields_id in selected_fields:
                        custom_fields_instance = Custom_Fields.objects.filter(id=custom_fields_id).first()

                        if custom_fields_instance:
                            # print("custom_fields_instance_privser_name", custom_fields_instance.privser_name)
                            # print("custom_fields_instance_privser_id", custom_fields_instance.privser_id)
                            contacts_prop_instance = custom_fields_instance.exchange_property
                            contacts_parameters_instance = Employees_Parameters.objects.filter(contacts_prop=contacts_prop_instance, employee=emp).first()

                            if contacts_parameters_instance:
                                changed_properties_new[custom_fields_instance.privser_name] = contacts_parameters_instance.value

                    # print(changed_properties_new)
                    SyncInstantService.handle_changed_properties_privser(contact_privser_obj=contact_privser_obj, changed_properties_privser=changed_properties_new)

                    
        return JsonResponse({"status": "ok"})
