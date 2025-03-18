import json
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from company.models import Employees, FireCrew
from core.models import Saved_Filter


@staff_member_required
def fire_crews_drop(request):
    title = "Fire Crews"
    employees = Employees.objects.filter(fire_crew__isnull=True).order_by("-id")[:100]
    crews = FireCrew.objects.order_by("-id")

    crews_list = [(crew.id, crew.name) for crew in crews]

    preloaded_employees = {}
    for crew in crews:
        preloaded_employees[str(crew.id)] = [
            {
                "id": str(emp.id),
                "email": emp.email,
                "name": "",
                "position": ""
            } for emp in Employees.objects.filter(fire_crew=crew)
        ]

    return render(request, "admin/fire_crews.html", {
        "employees": employees,
        "zones": crews_list,
        "title": title,
        "preloaded_employees": json.dumps(preloaded_employees)
    })


@staff_member_required
def search_employees(request):
    query = request.GET.get("query", "").strip()
    if len(query) < 2:
        return JsonResponse({"employees": []})

    employees = Employees.objects.filter(email__icontains=query, fire_crew__isnull=True).order_by("-id")[:100]
    data = [{
        "id": emp.id,
        "email": emp.email,
        "name": "",
        "position": ""
    } for emp in employees]

    return JsonResponse({"employees": data})


@csrf_exempt
@login_required
@require_POST
def save_employee_assignment(request):
    employee_id = request.POST.get("employee_id")
    zone_id = request.POST.get("zone_id")

    try:
        crew = FireCrew.objects.get(pk=zone_id)
        employee = Employees.objects.get(pk=employee_id)

        employee.fire_crew = crew
        employee.save(update_fields=["fire_crew"])

        return JsonResponse({"status": "ok", "employee_id": employee_id, "zone_id": zone_id})
    except (Employees.DoesNotExist, FireCrew.DoesNotExist):
        return JsonResponse({"status": "error", "message": "Employee or FireCrew not found"}, status=404)


@csrf_exempt
@login_required
@require_POST
def remove_employee_assignment(request):
    employee_id = request.POST.get("employee_id")
    try:
        employee = Employees.objects.get(pk=employee_id)

        employee.fire_crew = None
        employee.save(update_fields=["fire_crew"])

        return JsonResponse({"status": "ok", "employee_id": employee_id})
    except Employees.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Employee not found"}, status=404)


def employees_table_view(request):
    filters = Saved_Filter.objects.all()[:4]  # Берем первые 4 фильтра
    columns = ["ID", "Email", "first_name", "job_title", "Status"]  # Гибкая настройка столбцов
    crews = FireCrew.objects.all()

    employees_by_filter = {}
    for filter in filters:
        employees = Employees.objects.filter(fire_crew__isnull=True).order_by("-id")[:100]
        employees_by_filter[filter.id] = [
            {
                "id": emp.id,
                "email": emp.email[:32],
                "name": emp.first_name,
                "position": emp.job_title,
                "status_color": emp.type,
                "values": [emp.id, emp.email[:32], emp.first_name, emp.job_title, emp.type]
            } for emp in employees
        ]

    context = {
        "filters": filters,
        "columns": columns,
        "employees_by_filter": employees_by_filter,
        "all_filters": filters,  # Для выпадающего списка
        "crews": crews  # Для выпадающего списка
    }
    return render(request, "admin/fire_crews_new.html", context)


@staff_member_required
def get_employees_data(request):
    filters = Saved_Filter.objects.all()
    employees_by_filter = {}

    for filter_obj in filters:
        query = Employees.objects.filter(fire_crew__isnull=True)
        # if params["filter_to"]:
        #     query = query.filter(**{params["filter_field"] + "__range": (params["filter_from"], params["filter_to"])})
        # else:
        #     query = query.filter(**{params["filter_field"]: params["filter_from"]})

        employees_by_filter[filter_obj.id] = [
            {
                "id": emp.id,
                "email": emp.email[:30],
                "name": emp.first_name,
                "position": emp.job_title,
                "status_color": emp.type,
                "values": [emp.id, emp.email[:30], emp.first_name, emp.job_title, emp.type],
            }
            for emp in query[:100]  # Ограничение для оптимизации
        ]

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
