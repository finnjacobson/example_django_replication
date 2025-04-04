import json

from django.db.models import Q, Subquery, OuterRef, CharField, DateField
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from company.models import Employees, FireCrew, DispatchStatus, DispatchingStatus, Student, MSPA, Employees_Parameters
from company.utils.filters_emp import apply_employee_filters_all_str, apply_employee_filters_all_date, apply_employee_filters_all_relative
from company.views.EmployeesParametersAjaxView import get_relation_param_to_annotation, get_employees_all_prefetch_related, get_relations_rows
from core.models import Saved_Filter, Saved_Filter_Order


def get_filters(user):
    saved_order_instance = Saved_Filter_Order.objects.filter(user=user).first()
    if saved_order_instance:
        ids = saved_order_instance.order

        filters_queryset = Saved_Filter.objects.filter(id__in=ids)
        filters_dict = {str(f.id): f for f in filters_queryset}
        default_filter = next(iter(filters_dict.values()), None)
        ordered_filters = [filters_dict.get(str(i), default_filter) for i in ids]
        return (ordered_filters[:4] + [default_filter] * 4)[:4]

    return list(Saved_Filter.objects.all()[:4])


@method_decorator(staff_member_required, name="dispatch")
class CrewsManagementView(View):
    def get(self, request, *args, **kwargs):
        title = "Crews management"
        filters = get_filters(request.user)
        filters_all = list(Saved_Filter.objects.values("id", "name"))
        crews = FireCrew.objects.all()

        context = {
            "filters": filters,
            "filters_all": filters_all,
            "crews": crews,
            "title": title,
        }
        return render(request, "admin/crews_management.html", context)


@method_decorator(staff_member_required, name="dispatch")
class CrewsManagementDataView(View):
    def get(self, request, *args, **kwargs):
        from company.constants import RELATIONS_PARAMS
        filters = get_filters(request.user)
        employees_by_filter = {}
        filter_counts = {}

        relation_map = get_relation_param_to_annotation()

        for filter_obj in filters:
            if not filter_obj:
                continue
            display_fields = filter_obj.columns
            params = filter_obj.params
            search_filters = Q(is_manifested=True) & Q(fire_crew__isnull=True)
            employees_qs = get_employees_all_prefetch_related().filter(search_filters).order_by("-id")

            # аннотируем только нужные поля
            for field in display_fields:
                if field in relation_map and relation_map[field]:
                    alias, annotation = relation_map[field]
                    employees_qs = employees_qs.annotate(**{alias: annotation})


            str_filters = params.get("str", [])
            date_filters = params.get("date", [])
            relative_filters = params.get("relative", [])

            # Фильтрация по указанному полю
            for filter_i in str_filters:
                employees_qs = apply_employee_filters_all_str(employees_qs, filter_i.get("field"), filter_i.get("value"), filter_i.get("operator"))
            for filter_i in date_filters:
                employees_qs = apply_employee_filters_all_date(employees_qs, filter_i.get("field"), filter_i.get("from"), filter_i.get("to"))
            for filter_i in relative_filters:
                employees_qs = apply_employee_filters_all_relative(employees_qs, filter_i.get("field"), filter_i.get("operator"), filter_i.get("days"))

            employees_qs = employees_qs.annotate(
                dispatch_status=Subquery(
                    DispatchingStatus.objects.filter(employee=OuterRef("pk"))
                    .order_by("-updated_at")
                    .values("dispatch_status")[:1],
                    output_field=CharField()
                )
            )
            filter_counts[filter_obj.id] = employees_qs.count()

            employees_by_filter[filter_obj.id] = []
            for emp in employees_qs:
                param_dict = {p.contacts_prop.property_name: p.value for p in getattr(emp, "parameters", [])}
                # relations_data = get_relations_rows(emp)

                row = {
                    "id": emp.id,
                    "status_color": DispatchStatus.get_label_and_color(emp.dispatch_status)[1] or "white",
                }

                for field in display_fields:
                    if field in relation_map and relation_map[field]:
                        alias, _ = relation_map[field]
                        row[field] = getattr(emp, alias, "")
                    # elif field in relations_data:
                    #     row[field] = relations_data[field]
                    elif field in RELATIONS_PARAMS:
                        relations_data = get_relations_rows(emp, field)
                        row[field] = relations_data[field]
                    elif field in param_dict:
                        row[field] = param_dict[field]
                    elif hasattr(emp, field):
                        row[field] = getattr(emp, field, "")
                    else:
                        row[field] = ""

                employees_by_filter[filter_obj.id].append(row)

        crew_data = {
            str(crew.id): {
                "name": crew.name,
                "employees": [
                    {
                        "id": emp.id,
                        "one": emp.first_last_name or emp.email,
                        "two": emp.job_title,
                        "three": emp.student_class_date.strftime("%m/%d/%Y") if emp.student_class_date else None,
                        "four": emp.mspa_expiration_date.strftime("%m/%d/%Y") if emp.mspa_expiration_date else None,
                        "five": emp.emt_value,
                        "status_color": DispatchStatus.get_label_and_color(emp.dispatch_status)[1] or "white",
                    }
                    for emp in Employees.objects
                    # .prefetch_related(
                    #     Prefetch(
                    #         "employees_parameters_entries",
                    #         queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                    #         to_attr="parameters"
                    #     )
                    # )
                    .annotate(
                        dispatch_status=Subquery(
                            DispatchingStatus.objects.filter(employee=OuterRef("pk"))
                            .order_by("-updated_at")
                            .values("dispatch_status")[:1],
                            output_field=CharField()
                        ),
                        student_class_date=Subquery(
                            Student.objects.filter(employee=OuterRef("pk"))
                            .order_by("-updated_at")
                            .values("training_class__date")[:1],
                            output_field=DateField()
                        ),
                        mspa_expiration_date=Subquery(
                            MSPA.objects.filter(employee=OuterRef("pk"))
                            .order_by("-updated_at")
                            .values("expiration_date")[:1],
                            output_field=DateField()
                        ),
                        emt_value=Subquery(
                            Employees_Parameters.objects.filter(
                                employee=OuterRef("pk"),
                                contacts_prop__property_name="EMT"
                            ).order_by("-updated_at").values("value")[:1],
                            output_field=CharField()
                        )
                    ).filter(fire_crew=crew)
                ],
            }
            for crew in FireCrew.objects.all()
        }

        return JsonResponse({
            "employees": employees_by_filter,
            "crews": crew_data,
            "filter_counts": filter_counts
        })


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(staff_member_required, name="dispatch")
class AssignEmployeeToCrewView(View):
    def post(self, request, *args, **kwargs):
        data = json.loads(request.body)
        employee_id = data.get("employee_id")
        crew_id = data.get("crew_id")

        try:
            employee = Employees.objects.get(pk=employee_id)
            crew = FireCrew.objects.get(pk=crew_id)
            employee.fire_crew = crew
            employee.save(update_fields=["fire_crew"])
            return CrewsManagementDataView().get(request)
        except (Employees.DoesNotExist, FireCrew.DoesNotExist):
            return JsonResponse({"status": "error", "message": "Employee or Crew not found"}, status=404)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(staff_member_required, name="dispatch")
class RemoveEmployeeFromCrewView(View):
    def post(self, request, *args, **kwargs):
        data = json.loads(request.body)
        employee_id = data.get("employee_id")

        try:
            employee = Employees.objects.get(pk=employee_id)
            employee.fire_crew = None
            employee.save(update_fields=["fire_crew"])
            return CrewsManagementDataView().get(request)
        except Employees.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Employee not found"}, status=404)
