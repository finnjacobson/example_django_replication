import json
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from company.models import Employees, FireCrew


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
