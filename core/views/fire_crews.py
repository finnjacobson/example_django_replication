import json
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from company.models import Employees, FireCrew
from core.models import Saved_Filter


def fetch_employees_by_filter():
    """Общая функция для получения сотрудников по фильтрам"""
    filters = Saved_Filter.objects.all()
    employees_by_filter = {}

    for filter_obj in filters:
        query = Employees.objects.filter(fire_crew__isnull=True).order_by("-id")[:500]  # Ограничение

        employees_by_filter[filter_obj.id] = [
            {
                "id": emp.id,
                "email": emp.email[:30],
                "name": emp.first_name,
                "position": emp.job_title,
                "status_color": emp.type,
                "values": [emp.id, emp.email[:30], emp.first_name, emp.job_title, emp.type],
            }
            for emp in query
        ]

    return filters, employees_by_filter


@staff_member_required
def employees_table_view(request):
    title = "Fire Crews"
    """Рендерит страницу с таблицами"""
    filters, employees_by_filter = fetch_employees_by_filter()
    crews = FireCrew.objects.all()

    context = {
        "title": title,
        "filters": filters[:4],  # Берем первые 4 фильтра
        "columns": ["ID", "Email", "first_name", "job_title", "Status"],
        "employees_by_filter": employees_by_filter,
        "all_filters": filters,
        "crews": crews,
    }
    return render(request, "admin/fire_crews_new.html", context)


@staff_member_required
def get_employees_data(request):
    filters, employees_by_filter = fetch_employees_by_filter()
    crews = FireCrew.objects.all()

    crew_data = {
        str(crew.id): {
            "name": crew.name,
            "employees": [
                {"id": emp.id, "name": emp.first_name}
                for emp in Employees.objects.filter(fire_crew=crew)
            ],
        }
        for crew in crews
    }

    return JsonResponse({"employees": employees_by_filter, "crews": crew_data})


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
        return get_employees_data(request)  # Возвращаем обновлённые данные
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
        return get_employees_data(request)  # Возвращаем обновлённые данные
    except Employees.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Employee not found"}, status=404)
