# import traceback
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from company.services.EmployeesService import EmployeesService
from core.models import Fields_Settings


@csrf_exempt
def update_user_settings(request):
    if request.method == "POST":
        data = json.loads(request.body)
        user = request.user

        user_settings = data.get("user_settings", [])
        if user_settings:
            Fields_Settings.objects.update_or_create(
                user=user,
                defaults={"fields": user_settings}
            )
            return JsonResponse({"status": "success"})

    return JsonResponse({"status": "error"}, status=400)


def user_settings_view_json(request):
    user_fields = EmployeesService.get_fields_for_employee_table(user=request.user)
    all_fields = EmployeesService.get_all_fields_for_employee_table()


    final_fields = []

    for field in user_fields:
        if field in all_fields:
            final_fields.append({"field_name": field, "visible": True})

    for field in all_fields:
        if field not in user_fields:
            final_fields.append({"field_name": field, "visible": False})

    return JsonResponse(final_fields, safe=False)
