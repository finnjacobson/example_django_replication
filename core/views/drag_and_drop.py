import json

from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST

from company.models import Employees, Crew, FireCrew
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required


@staff_member_required
def drag_and_drop(request):
    title = "Drag and drop"
    employees = Employees.objects.order_by("-id")[:100]
    crews = Crew.objects.order_by("-id")
    crews_list = [(crew.id, crew.crew_name) for crew in crews]

    # preloaded_employees = {
    #     "zone-1": ["emp-26006", "emp-26007"],
    #     "zone-2": ["emp-26008"],
    #     "zone-3": []
    # }


    preloaded_employees = {
        "1": ["26006", "26007"],
        "2": ["26008"],
        "3": []
    }

    zones = [
        (1, "Zone 1"),
        (2, "Zone 2"),
        (3, "Zone 3")
    ]

    return render(request, "admin/drag_and_drop.html", {
        "employees": employees,
        "zones": crews_list,
        "title": title,
        "preloaded_employees": json.dumps(preloaded_employees)  # <-- тут важно
    })



@csrf_exempt
@login_required
@require_POST
def save_employee_assignment(request):
    employee_id = request.POST.get("employee_id")
    zone_id = request.POST.get("zone_id")

    try:
        fire_crew = FireCrew.objects.get(pk=zone_id)
        employee = Employees.objects.get(pk=employee_id)

        fire_crew.employees.add(employee)

        return JsonResponse({"status": "ok", "employee_id": employee_id, "zone_id": zone_id})
    except (Employees.DoesNotExist, FireCrew.DoesNotExist):
        return JsonResponse({"status": "error", "message": "Employee or FireCrew not found"}, status=404)

@csrf_exempt
@login_required
@require_POST
def remove_employee_assignment(request):
    employee_id = request.POST.get("employee_id")
    zone_id = request.POST.get("zone_id")

    try:
        fire_crew = FireCrew.objects.get(pk=zone_id)
        employee = Employees.objects.get(pk=employee_id)

        fire_crew.employees.remove(employee)

        return JsonResponse({"status": "ok", "employee_id": employee_id, "zone_id": zone_id})
    except (Employees.DoesNotExist, FireCrew.DoesNotExist):
        return JsonResponse({"status": "error", "message": "Employee or FireCrew not found"}, status=404)
