import json
from urllib.parse import parse_qs

from django.db.models import Q
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from company.models import Employees, FireCrew
from company.utils.filters_emp import apply_employee_filters
from core.models import Saved_Filter


@method_decorator(staff_member_required, name="dispatch")
class CrewsManagementView(View):
    def get(self, request, *args, **kwargs):
        title = "Crews management"
        filters = Saved_Filter.objects.all()[:4]
        crews = FireCrew.objects.all()

        context = {
            "filters": filters,
            "crews": crews,
            "title": title,
        }
        return render(request, "admin/crews_management.html", context)


@method_decorator(staff_member_required, name="dispatch")
class CrewsManagementDataView(View):
    def get(self, request, *args, **kwargs):
        filters = Saved_Filter.objects.all()[:4]
        employees_by_filter = {}
        filter_counts = {}

        for filter_obj in filters:
            query_params = parse_qs(filter_obj.params)
            search_filters = Q(fire_crew__isnull=True)
            employees_qs = Employees.objects.filter(search_filters).order_by("-id")

            filter_field = query_params.get("filter_field", [""])[0]
            filter_from = query_params.get("filter_from", [""])[0]
            filter_to = query_params.get("filter_to", [""])[0]

            if filter_field:
                employees_qs = apply_employee_filters(employees_qs, filter_field, filter_from, filter_to)
                # employees_qs = employees_qs[:10]

            filter_counts[filter_obj.id] = employees_qs.count()

            employees_by_filter[filter_obj.id] = [
                {
                    "id": emp.id,
                    "name": emp.name,
                    "email": emp.email[:36],
                    "job_title": emp.job_title,
                    # "status_color": "#00ff9712",
                    "status_color": "#ffffff",
                }
                for emp in employees_qs
            ]

        crews = FireCrew.objects.all()
        crew_data = {
            str(crew.id): {
                "name": crew.name,
                "employees": [
                    {"id": emp.id, "name": emp.name or emp.email, "email": emp.email[:36], "job_title": emp.job_title}
                    for emp in Employees.objects.filter(fire_crew=crew)
                ],
            }
            for crew in crews
        }

        return JsonResponse({"employees": employees_by_filter, "crews": crew_data, "filter_counts": filter_counts})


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
