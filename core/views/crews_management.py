import json
from urllib.parse import parse_qs

from django.db.models import Q
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from company.models import Employees, FireCrew
from company.utils.filters_emp import apply_employee_filters
from core.models import Saved_Filter


@staff_member_required
def crews_management_view(request):
    title = "Crews management"
    filters = Saved_Filter.objects.all()[:4]
    crews = FireCrew.objects.all()

    context = {
        "filters": filters,
        "crews": crews,
        "title": title,
    }
    return render(request, "admin/crews_management.html", context)


@staff_member_required
def get_crews_management_data(request):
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
                {"id": emp.id, "name": emp.name or emp.email, "email": emp.email[:36], "job_title": emp.job_title,}
                for emp in Employees.objects.filter(fire_crew=crew)
            ],
        }
        for crew in crews
    }

    return JsonResponse({"employees": employees_by_filter, "crews": crew_data, "filter_counts": filter_counts})


@csrf_exempt
@staff_member_required
def assign_employee_to_crew(request):
    data = json.loads(request.body)
    employee_id = data.get("employee_id")
    crew_id = data.get("crew_id")

    try:
        employee = Employees.objects.get(pk=employee_id)
        crew = FireCrew.objects.get(pk=crew_id)
        employee.fire_crew = crew
        employee.save(update_fields=["fire_crew"])
        return get_crews_management_data(request)  # Возвращаем обновлённые данные
    except (Employees.DoesNotExist, FireCrew.DoesNotExist):
        return JsonResponse({"status": "error", "message": "Employee or Crew not found"}, status=404)


@csrf_exempt
@staff_member_required
def remove_employee_from_crew(request):
    data = json.loads(request.body)
    employee_id = data.get("employee_id")

    try:
        employee = Employees.objects.get(pk=employee_id)
        employee.fire_crew = None
        employee.save(update_fields=["fire_crew"])
        return get_crews_management_data(request)  # Возвращаем обновлённые данные
    except Employees.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Employee not found"}, status=404)
