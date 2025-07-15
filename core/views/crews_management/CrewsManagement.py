import json

from django.db.models import Subquery, OuterRef, CharField, DateField, Prefetch
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.http import JsonResponse, HttpResponseRedirect
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from company.models import Employees, FireCrew, DispatchStatus, DispatchingStatus, Student, MSPA, Employees_Parameters
from company.utils.filters_emp import apply_all_filters_with_or
from company.views.EmployeesParametersAjaxView import get_relation_param_to_annotation, get_employees_all_prefetch_related, get_relations_rows, \
    parse_or_filter_groups
from core.models import Saved_Filter, Saved_Filter_Order


def get_filters(user):
    saved_order_instance = Saved_Filter_Order.objects.filter(user=user).first()
    if saved_order_instance:
        ids = saved_order_instance.order
        filters_queryset = Saved_Filter.objects.filter(id__in=ids)
        filters_dict = {str(f.id): f for f in filters_queryset}

        ordered_filters = [filters_dict[str(i)] for i in ids if str(i) in filters_dict]

        if len(ordered_filters) < 4:
            missing = 4 - len(ordered_filters)
            extra_filters = list(
                Saved_Filter.objects.exclude(id__in=[int(i) for i in ids])
                .order_by("-id")[:missing]
            )
            ordered_filters.extend(extra_filters)

            if ordered_filters:
                last = ordered_filters[-1]
                while len(ordered_filters) < 4:
                    ordered_filters.append(last)

        return ordered_filters[:4]

    base = list(Saved_Filter.objects.order_by("-id")[:4])
    if not base:
        return []
    while len(base) < 4:
        base.append(base[-1])
    return base


@method_decorator(staff_member_required, name="dispatch")
class CrewsManagementView(View):
    def get(self, request, *args, **kwargs):
        title = "Crews management"
        filters = get_filters(request.user)
        filters_all = list(Saved_Filter.objects.values("id", "name"))

        groups_qs = (
            FireCrew.objects
            .filter(visible=True)
            .exclude(group__isnull=True)
            .exclude(group__exact="")
            .values_list("group", flat=True)
            .distinct()
        )

        selected_groups = request.GET.getlist("group")
        crews = FireCrew.objects.filter(visible=True)
        if selected_groups:
            crews = crews.filter(group__in=selected_groups)

        context = {
            "groups": groups_qs,
            "selected_groups": selected_groups,
            "filters": filters,
            "filters_all": filters_all,
            "crews": crews,
            "title": title,
        }
        return render(request, "admin/crews_management.html", context)


@method_decorator(staff_member_required, name="dispatch")
class CrewsManagementDataView(View):
    def get(self, request, *args, **kwargs):
        from company.views.EmployeesParametersAjaxView import get_relations_params
        filters = get_filters(request.user)
        employees_by_filter = {}
        filter_counts = {}

        relation_map = get_relation_param_to_annotation()

        for filter_obj in filters:
            if not filter_obj:
                continue
            display_fields = filter_obj.columns
            params = filter_obj.params
            employees_qs = (get_employees_all_prefetch_related().filter(
                is_manifested=True, fire_crew__isnull=True
            ).exclude(
                employees_parameters_entries__contacts_prop__property_name="Not Eligible to Work (Button)",
                employees_parameters_entries__value_bool=True
            ).order_by("-updated_at"))

            # аннотируем только нужные поля
            for field in display_fields:
                if field in relation_map and relation_map[field]:
                    alias, annotation = relation_map[field]
                    employees_qs = employees_qs.annotate(**{alias: annotation})

            or_filter_groups, group_logic_map = parse_or_filter_groups(params.items())

            # Фильтрация по указанному полю
            employees_qs = apply_all_filters_with_or(employees_qs, or_filter_groups, group_logic_map)

            employees_qs = employees_qs.prefetch_related(
                Prefetch(
                    "dispatching_status_entries",  # ← вот правильное имя
                    queryset=DispatchingStatus.objects.order_by("-updated_at"),
                    to_attr="prefetched_dispatch"
                )
            )
            # дорого по ресурсам считать. Перенёс подсчёт на фронт через JS
            # filter_counts[filter_obj.id] = employees_qs.order_by().values("id").count()
            filter_counts[filter_obj.id] = "-"

            employees_by_filter[filter_obj.id] = []
            relations_param_set = get_relations_params()
            for emp in employees_qs:
                param_dict = {p.contacts_prop.property_name: p.value for p in getattr(emp, "parameters", [])}
                # relations_data = get_relations_rows(emp)

                row = {
                    "id": emp.id,
                    "status_color": DispatchStatus.get_label_and_color(
                        emp.prefetched_dispatch[0].dispatch_status if emp.prefetched_dispatch else None
                    )[1] or "white",
                }

                for field in display_fields:
                    if field in relation_map and relation_map[field]:
                        alias, _ = relation_map[field]
                        row[field] = getattr(emp, alias, "")
                    # elif field in relations_data:
                    #     row[field] = relations_data[field]
                    elif field in relations_param_set:
                        relations_data = get_relations_rows(emp, field)
                        row[field] = relations_data[field]
                    elif field in param_dict:
                        row[field] = param_dict[field]
                    elif hasattr(emp, field):
                        row[field] = getattr(emp, field, "")
                    else:
                        row[field] = ""

                employees_by_filter[filter_obj.id].append(row)

        from collections import defaultdict

        employees_qs = (
            Employees.objects
            .select_related("fire_crew")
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
            )
            .filter(fire_crew__isnull=False, fire_crew__visible=True)
        )

        crew_map = defaultdict(list)
        for emp in employees_qs:
            crew_map[str(emp.fire_crew_id)].append({
                "id": emp.id,
                "one": emp.first_last_name or emp.email,
                "two": emp.job_title,
                "three": emp.student_class_date.strftime("%m/%d/%Y") if emp.student_class_date else None,
                "four": emp.mspa_expiration_date.strftime("%m/%d/%Y") if emp.mspa_expiration_date else None,
                "five": emp.emt_value,
                "status_color": DispatchStatus.get_label_and_color(emp.dispatch_status)[1] or "white",
                "is_boss": emp.id == emp.fire_crew.crew_boss_id if emp.fire_crew and emp.fire_crew.crew_boss_id else False,
            })

        # old variant
        # crew_data = {
        #     str(crew.id): {
        #         "name": crew.name,
        #         "employees": crew_map.get(str(crew.id), [])
        #     }
        #     for crew in FireCrew.objects.all()
        # }
        crew_data = {
            crew_id: {
                "employees": crew_employees
            }
            for crew_id, crew_employees in crew_map.items()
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
            crew = employee.fire_crew

            # если он был crwb, обнуляем у команды
            if crew and crew.crew_boss_id == employee.id:
                crew.crew_boss = None
                crew.save(update_fields=["crew_boss"])

            employee.fire_crew = None
            employee.save(update_fields=["fire_crew"])

            return CrewsManagementDataView().get(request)
        except Employees.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Employee not found"}, status=404)


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(staff_member_required, name="dispatch")
class AssignCrewBossView(View):
    def post(self, request, *args, **kwargs):
        data = json.loads(request.body)
        employee_id = data.get("employee_id")
        crew_id = data.get("crew_id")

        try:
            crew = FireCrew.objects.get(pk=crew_id)
            if employee_id is not None:
                employee = Employees.objects.get(pk=employee_id)
                # safety check: работник должен быть в этой команде
                if employee.fire_crew_id != crew.id:
                    return JsonResponse({"status": "error", "message": "Employee not in this crew"}, status=400)
            else:
                employee = None

            crew.crew_boss = employee
            crew.save(update_fields=["crew_boss"])

            return JsonResponse({"status": "success"})

        except (Employees.DoesNotExist, FireCrew.DoesNotExist):
            return JsonResponse({"status": "error", "message": "Employee or Crew not found"}, status=404)

@staff_member_required
def firecrew_visible_disable(request, crew_id):
    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    FireCrew.objects.filter(id=crew_id).update(visible=False)
    return JsonResponse({"status": "ok"})
