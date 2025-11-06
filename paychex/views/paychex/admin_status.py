from collections import defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.shortcuts import render

from paychex.models import TimePunch, CompanyWorkers


def employees_status_view(request):
    tz = ZoneInfo("America/Los_Angeles")
    today = datetime.now(tz).date()
    # today = (datetime.now(tz) - timedelta(days=1)).date()

    # 1) все панчи только за сегодня (два порядка: по сотруднику, затем по времени)
    punches_qs = TimePunch.objects.filter(apply_to_date=today).order_by("emp_identifier", "in_time")

    # 2) список employee_id, чтобы получить CompanyWorkers PK для ссылок (distinct)
    emp_ids = list(punches_qs.values_list("emp_identifier", flat=True).distinct())

    print("today:", today)
    print("emp_ids:", emp_ids)

    if not emp_ids:
        return render(request, "admin/paychex/employees_status.html", {
            "title": "Employees time status (today only)",
            "rows": [],
        })

    # 3) map employee_id -> CompanyWorkers.pk (если есть)
    cw_map = dict(CompanyWorkers.objects.filter(employee_id__in=emp_ids).values_list("employee_id", "pk"))

    # 4) группируем панчи по сотруднику (в памяти, уже отфильтровано по today)
    grouped = defaultdict(list)
    for p in punches_qs:
        grouped[p.emp_identifier].append(p)

    # 5) собираем строки для шаблона (минимум полей)
    rows = []
    for emp_id, items in grouped.items():
        latest = items[-1]
        is_online = latest.out_time is None
        # краткий список панчей: in/out строками
        punches_short = [
            {"in": x.in_time, "out": x.out_time, "in_slice": x.in_time_slice_preid, "out_slice": x.out_time_slice_preid}
            for x in items
        ]
        cw_pk = cw_map.get(emp_id)
        cw_url = f"/admin/company/companyworkers/{cw_pk}/change/" if cw_pk else None

        rows.append({
            "emp_identifier": emp_id,
            "name": f"{latest.first_name or ''} {latest.last_name or ''}".strip(),
            # "latest_in": latest.in_time,
            # "latest_out": latest.out_time,
            "is_online": is_online,
            "punches": punches_short,
            "companyworker_url": cw_url,
        })

    # сортировать по имени или emp_id — как хочешь
    rows.sort(key=lambda r: r["name"] or r["emp_identifier"])

    return render(request, "admin/paychex/employees_status.html", {
        "title": "Employees time status (today only)",
        "rows": rows,
    })
