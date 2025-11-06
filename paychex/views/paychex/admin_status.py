from itertools import groupby
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from django.shortcuts import render

from core.views.Test.test_py import get_admins_companyworker_employee_ids
from paychex.models import TimePunch, CompanyWorkers
from paychex.services.punch_upsert import upsert_timepunch_rows_and_sync


def employees_status_view(request):
    timedelta_days = int(request.GET.get("delta", "0"))

    ids = get_admins_companyworker_employee_ids()  # [2171, 2175]
    res = upsert_timepunch_rows_and_sync(ids, sync=True, timedelta_days=timedelta_days)



    tz = ZoneInfo("America/Los_Angeles")
    if timedelta_days != 0:
        today = datetime.now(tz) + timedelta(days=timedelta_days)
    else:
        today = datetime.now(tz).date()

    punches = list(
        TimePunch.objects
        .filter(apply_to_date=today)
        .order_by("emp_identifier", "in_time")
        .values(
            "emp_identifier", "first_name", "last_name",
            "in_time", "out_time", "in_time_slice_preid", "out_time_slice_preid"
        )
    )

    # get companyworker map
    # emp_ids = {p["emp_identifier"] for p in punches}
    # cw_map = {str(eid): pk for eid, pk in CompanyWorkers.objects.filter(employee_id__in=list(emp_ids)).values_list("employee_id", "pk")}

    rows = []
    for emp_id, group in groupby(punches, key=lambda x: x["emp_identifier"]):
        items = list(group)
        latest = items[-1]
        is_online = (latest["out_time"] is None)
        rows.append({
            "emp_identifier": emp_id,
            "name": f"{latest.get('first_name') or ''} {latest.get('last_name') or ''}".strip(),
            "is_online": is_online,
            "punches": [{"in": x["in_time"].strftime("%H:%M"), "out": x["out_time"].strftime("%H:%M")} for x in items],
            # "companyworker_url": f"/admin/company/companyworkers/{cw_map.get(str(emp_id))}/change/" if cw_map.get(str(emp_id)) else None,
        })

    rows.sort(key=lambda r: r["name"] or r["emp_identifier"])
    title = f"Employees time status {today.strftime("%m/%d/%Y")}"
    return render(request, "admin/paychex/employees_status.html", {"title": title, "rows": rows})
