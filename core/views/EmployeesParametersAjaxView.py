import re

from django.http import JsonResponse
from django.shortcuts import render
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Prefetch

from company.models import Employees_Parameters, Employees
from exchange.models import Contacts_Prop


class EmployeesTableView(View):
    def get(self, request, *args, **kwargs):
        return render(request, "admin/employees_table.html")

class EmployeesTableData(View):
    def dispatch(self, request, *args, **kwargs):
        try:
            draw = int(request.POST.get("draw", 1))
            start = int(request.POST.get("start", 0))  # Сдвиг для пагинации
            length = int(request.POST.get("length", 10))  # Кол-во записей на странице
            search_value = request.POST.get("search[value]", "").strip()

            employees_qs = Employees.objects.prefetch_related(
                Prefetch(
                    "employees_parameters_entries",
                    queryset=Employees_Parameters.objects.select_related("contacts_prop"),
                    to_attr="parameters"
                )
            )

            if search_value:
                employees_qs = employees_qs.filter(email__icontains=search_value)

            total_records = Employees.objects.count()
            filtered_records = employees_qs.count()

            employees_qs = employees_qs[start:start + length]

            all_params = list(Contacts_Prop.objects.values_list("property_name", flat=True).filter(visibility=True))

            data = []
            for employee in employees_qs:
                row = {
                    "employee_id": employee.id,
                    "email": employee.email,
                    # "status_code": employee.get_status_code_display(),
                    # "updated_at": employee.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
                    # "created_at": employee.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                }

                param_dict = {p.contacts_prop.property_name: p.value for p in employee.parameters}
                for param in all_params:
                    row[re.sub(r"[.,\s]", "", param)] = param_dict.get(param, "") #TODO придумать ключи правильно!!

                data.append(row)

            response = {
                "draw": draw,
                "recordsTotal": total_records,
                "recordsFiltered": filtered_records,
                "data": data,
                "not_editable_fields": ["employee_id", "email"]
            }

            return JsonResponse(response)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt  # Отключает CSRF для тестов (можно передавать CSRF-токен в `POST`)
def update_employee_parameter(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Метод не разрешен"}, status=405)

    employee_id = request.POST.get("employee_id")
    param_name = request.POST.get("param_name")
    param_value = request.POST.get("param_value")

    try:
        param = Employees_Parameters.objects.select_related("contacts_prop").filter(
            employee_id=employee_id, contacts_prop__property_name=param_name
        ).first()

        if param:
            param.value = param_value
            param.save()
            return JsonResponse({"status": "success", "message": "Параметр обновлен!"})

        return JsonResponse({"status": "error", "message": "Параметр не найден!"})

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)})
