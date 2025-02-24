# import traceback
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from company.services.EmployeesService import EmployeesService
from core.models.UserSettings import User_Settings


@csrf_exempt
def update_user_settings(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user = request.user

        for item in data.get("settings", []):
            contact_prop_id = item.get("id")
            order = item.get("order")
            visible = item.get("visible")

            setting, created = User_Settings.objects.update_or_create(
                user=user, contact_prop_id=contact_prop_id,
                defaults={"order": order, "visible": visible}
            )

        return JsonResponse({"status": "success"})

    return JsonResponse({"status": "error"}, status=400)


# def user_settings_view(request):
#     user = request.user
#     existing_settings = {s.contact_prop.id: s for s in User_Settings.objects.filter(user=user)}
#     all_props = EmployeesService.get_available_params_for_employee(user, force_visible=True)
#
#     user_settings = []
#     for prop in all_props:
#         setting = existing_settings.get(prop.id)
#         if not setting:
#             setting = User_Settings.objects.create(user=user, contact_prop=prop, order=0, visible=True)
#         user_settings.append(setting)
#
#     return render(request, "admin/user_settings.html", {"user_settings": user_settings})

def user_settings_view_json(request):
    user = request.user
    existing_settings = {s.contact_prop.id: s for s in User_Settings.objects.filter(user=user)}
    all_props = EmployeesService.get_available_params_for_employee(user, force_visible=True)

    user_settings = []
    for prop in all_props:
        setting = existing_settings.get(prop.id)
        if not setting:
            setting = User_Settings.objects.create(user=user, contact_prop=prop, order=0, visible=True)
        user_settings.append(setting)

    data = [
        {"id": setting.contact_prop.id, "property_name": setting.contact_prop.property_name, "visible": setting.visible}
        for setting in user_settings
    ]

    return JsonResponse(data, safe=False)
