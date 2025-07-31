from collections import defaultdict

from pwa_crwb.decorators import employee_required

from django.db.models import Subquery, OuterRef, CharField, DateField
from django.shortcuts import render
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

    def annotated_employees_qs(base_qs):
        return base_qs.annotate(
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
        ).select_related("fire_crew").order_by("last_name", "first_name", "middle_name", "email")

    # Всегда включаем свою crew, если есть
    base_qs = Employees.objects.filter(fire_crew=crew) if crew else Employees.objects.none()
    employees_main_qs = annotated_employees_qs(base_qs)

    # Добавляем "On Fire", если это админ
    if employee.id == 49622:
        on_fire_ids = (
            Employees.objects
            .filter(
                fire_crew__visible=True,
                fire_crew__isnull=False,
                employees_parameters_entries__contacts_prop__property_name="Dispatch Call Status",
                employees_parameters_entries__value="On Fire",
            )
            .exclude(fire_crew=crew)
            .values_list("id", flat=True)
        )

        employees_on_fire_qs = annotated_employees_qs(
            Employees.objects.filter(id__in=on_fire_ids)
        )

        combined_qs = list(employees_main_qs) + list(employees_on_fire_qs)
    else:
        combined_qs = list(employees_main_qs)

    crew_dict = defaultdict(list)
    for emp in combined_qs:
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

    main_crew_name = getattr(crew, "name", None)

    crews_list = []

    if main_crew_name and main_crew_name in crew_dict:
        crews_list.append({
            "crew_name": main_crew_name,
            "employees": crew_dict.pop(main_crew_name),
        })

    # Остальные команды в алфавитном порядке
    for name, crew_emps in sorted(crew_dict.items(), key=lambda x: x[0]):
        crews_list.append({
            "crew_name": name,
            "employees": crew_emps,
        })

    context = {
        "employee": employee,
        "crews_list": crews_list,
    }

    return render(request, "pwa_crwb/crwb_front/crew.html", context)
