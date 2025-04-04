import json

from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.db import IntegrityError
from django.views.decorators.csrf import csrf_exempt

from company.views.EmployeesParametersAjaxView import get_date_filters, get_str_filters, get_relative_filters
from core.models import Saved_Filter, Saved_Filter_Order


@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(staff_member_required, name="dispatch")
class FilterManagementView(View):
    def get(self, request, *args, **kwargs):
        """ Get saved filters with querystring-ready params """
        filters = Saved_Filter.objects.all()
        data = [
            {
                "id": f.id,
                "name": f.name,
                "params": f.get_query_string(),
            }
            for f in filters
        ]
        return JsonResponse(data, safe=False)

    def post(self, request, *args, **kwargs):
        """ Save new filter """
        try:
            filter_name = request.POST.get("name")

            field_str = request.POST.getlist("field_str")
            filter_str = request.POST.getlist("filter_str")
            filter_operators = request.POST.getlist("filter_operator")

            field_date = request.POST.getlist("field_date")
            filter_from = request.POST.getlist("filter_from")
            filter_to = request.POST.getlist("filter_to")

            field_relative = request.POST.getlist("field_relative_date")
            relative_operators = request.POST.getlist("relative_operator")
            relative_days = request.POST.getlist("relative_days")


            str_filters = get_str_filters(field_str, filter_str, filter_operators)
            date_filters = get_date_filters(field_date, filter_from, filter_to)
            relative_filters = get_relative_filters(field_relative, relative_operators, relative_days)

            params = {"str": str_filters, "date": date_filters, "relative": relative_filters}


            if not filter_name or not params:
                return JsonResponse({"status": "error", "message": "Filter name and parameters are required"}, status=400)

            if Saved_Filter.objects.filter(name=filter_name).exists():
                return JsonResponse({"status": "error", "message": "A filter with this name already exists"}, status=400)

            Saved_Filter.objects.create(name=filter_name, params=params)
            return JsonResponse({"status": "success"})

        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "JSON processing error"}, status=400)
        except IntegrityError:
            return JsonResponse({"status": "error", "message": "Filter save error"}, status=500)

    def delete(self, request, *args, **kwargs):
        """ Delete filter """
        try:
            data = json.loads(request.body)
            filter_id = data.get("id")

            if not filter_id:
                return JsonResponse({"status": "error", "message": "Filter ID is required"}, status=400)

            deleted, _ = Saved_Filter.objects.filter(id=filter_id).delete()
            if deleted:
                return JsonResponse({"status": "success"})
            return JsonResponse({"status": "error", "message": "Filter not found"}, status=404)

        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "JSON processing error"}, status=400)

@method_decorator(csrf_exempt, name="dispatch")
@method_decorator(staff_member_required, name="dispatch")
class FilterManagementOrderView(View):
    def post(self, request, *args, **kwargs):
        if request.method == "POST":
            data = json.loads(request.body)
            user = request.user

            obj, created = Saved_Filter_Order.objects.get_or_create(
                user=user,
                defaults={"order": data}
            )

            if not created:
                obj.order = data
                obj.save()
            return JsonResponse({"status": "ok"})
        return JsonResponse({"status": "error"}, status=400)
