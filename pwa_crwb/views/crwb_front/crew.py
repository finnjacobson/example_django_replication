from collections import defaultdict

from pwa_crwb.decorators import employee_required

from django.db.models import Subquery, OuterRef, CharField, DateField
from django.shortcuts import render
from django.db.models import Q
from company.models import (
    Employees,
    DispatchStatus,
    DispatchingStatus,
    Student,
    MSPA,
    Employees_Parameters,
)


@employee_required
def crew_view(request):
    employee = Employees.objects.get(id=request.session["employee_id"])

    job_title = employee.get_param_value("job_title") or ""
    if "crwb" not in job_title.lower():
        context = {
            "employee": employee,
            "crews_list": [],
        }
        return render(request, "pwa_crwb/crwb_front/crew.html", context)

    crew = employee.fire_crew

    # Шаг 1: получить ID сотрудников с "On Fire"
    on_fire_employee_ids = (
        Employees.objects
        .filter(
            fire_crew__visible=True,
            fire_crew__isnull=False,
            employees_parameters_entries__contacts_prop__property_name="Dispatch Call Status",
            employees_parameters_entries__value="On Fire",
        )
        .values_list("id", flat=True)
    )

    # Шаг 2: получить аннотированные объекты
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
        .filter(id__in=on_fire_employee_ids)
    )

    # Ограничение для обычных пользователей
    if employee.id != 49622 and crew:
        employees_qs = employees_qs.filter(fire_crew=crew)

    # Группировка по fire_crew
    crew_dict = defaultdict(list)
    for emp in employees_qs:
        crew_name = emp.fire_crew.name if emp.fire_crew else "No Crew"
        crew_dict[crew_name].append({
            "id": emp.id,
            "one": emp.file_as,
            "two": emp.job_title,
            "three": emp.student_class_date.strftime("%m/%d/%Y") if emp.student_class_date else None,
            "four": emp.mspa_expiration_date.strftime("%m/%d/%Y") if emp.mspa_expiration_date else None,
            "five": emp.emt_value,
            "status_color": DispatchStatus.get_color_by_label(emp.get_param_value("Dispatch Call Status")) or "RED",
        })

    crews_list = [
        {"crew_name": name, "employees": crew_emps}
        for name, crew_emps in sorted(crew_dict.items(), key=lambda x: x[0])
    ]

    context = {
        "employee": employee,
        "crews_list": crews_list,
    }

    return render(request, "pwa_crwb/crwb_front/crew.html", context)
