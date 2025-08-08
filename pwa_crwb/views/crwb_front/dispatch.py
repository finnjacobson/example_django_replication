from dispatch.models.Dispatch import Dispatch, Status
from pwa_crwb.decorators import employee_required

from django.shortcuts import render
from company.models import Employees


@employee_required
def dispatch_view(request):
    employee = Employees.objects.get(id=request.session["employee_id"])

    # crew_employees = Employees.objects.filter(fire_crew=employee.fire_crew)

    dispatches = (
        Dispatch.objects.select_related("equipment_group")
        .filter(crew=employee.fire_crew, status__in=[Status.ON_FIRE, Status.SCHEDULED])
        .all()
    )

    dispatch_data = []
    for dispatch in dispatches:
        eq_group = dispatch.equipment_group
        dispatch_data.append({
            "dispatch": dispatch,
            "trucks": eq_group.truck_entries.all() if eq_group else [],
            "saws": eq_group.saws_entries.all() if eq_group else [],
            "radios": eq_group.radio_entries.all() if eq_group else [],
            "phones": eq_group.phone_entries.all() if eq_group else [],
        })

    context = {
        "employee": employee,
        "dispatch_data": dispatch_data,
    }

    return render(request, "pwa_crwb/crwb_front/dispatch.html", context)
