from pwa_crwb.decorators import employee_required

from django.db.models import Subquery, OuterRef, CharField, DateField
from django.shortcuts import render
from company.models import Employees, DispatchStatus, DispatchingStatus, Student, MSPA, Employees_Parameters


@employee_required
def crew_view(request):
    employee = Employees.objects.get(id=request.session["employee_id"])

    job_title = employee.get_param_value("job_title") or ""
    if "crwb" not in job_title.lower():
        context = {
            "employee": employee,
            "crew_map": [],
        }

        return render(request, "pwa_crwb/crwb_front/crew.html", context)

    # crew_employees = Employees.objects.filter(fire_crew=employee.fire_crew)

    crew = employee.fire_crew
    if crew:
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
            .filter(fire_crew=crew)
        )
    else:
        employees_qs = ()

    crew_map = []
    for emp in employees_qs:
        crew_map.append({
            "id": emp.id,
            "one": emp.file_as,
            "two": emp.job_title,
            "three": emp.student_class_date.strftime("%m/%d/%Y") if emp.student_class_date else None,
            "four": emp.mspa_expiration_date.strftime("%m/%d/%Y") if emp.mspa_expiration_date else None,
            "five": emp.emt_value,
            "status_color": DispatchStatus.get_color_by_label(emp.get_param_value("Dispatch Call Status")) or "RED",
        })

    context = {
        "employee": employee,
        "crew_map": crew_map,
    }

    return render(request, "pwa_crwb/crwb_front/crew.html", context)
