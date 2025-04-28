from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse, HttpResponseRedirect

from company.models import Employees
# from exchange.models import Request_To_Exchange
# from exchange.models.Contacts import Contacts
# from exchange.services.ExchangeService import ExchangeService
from exchange.services.ExchangeUpdatesService import ExchangeUpdatesService


# @staff_member_required
# def request_to_exchange(request, request_to_exchange_id, operation):
#     if operation == 'execute':
#         referer = request.META.get('HTTP_REFERER', '/admin/exchange/request_to_exchange/')
#         get_changes_without_saving = False
#     elif operation == 'preview':
#         referer = None
#         get_changes_without_saving = True
#     else:
#         return JsonResponse({"errors": "Operation not defined."}, status=403)
#
#     if not request.user.is_authenticated:
#         return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)
#
#     exchange_service = ExchangeService()
#     request_to_exchange_db = Request_To_Exchange.objects.get(
#         id=request_to_exchange_id
#     )
#     status_code, errors, body = exchange_service.handle_request_to_exchange(request_to_exchange_db)
#     response_data = {
#         "request_to_exchange_id": request_to_exchange_db.id,
#         "body": body,
#         "status_code": status_code.label,
#         "errors": errors
#     }
#     if referer:
#         return HttpResponseRedirect(referer)
#     return JsonResponse(response_data)

# @staff_member_required
# def request_to_exchange_update_statuses_user_not_found(request):
#
#     if not request.user.is_authenticated:
#         return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)
#
#     ExchangeService.fetch_request_to_exchange_by_status_and_set_not_found()
#
#     response_data = {
#         "status": "ok"
#     }
#     return JsonResponse(response_data)

@staff_member_required
def update_contact_from_exchange_by_id(request, obj_id):
    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    ExchangeUpdatesService.do_update_from_exchange_by_id(contact_exc_id=Employees.objects.get(id=obj_id).contact_id, ignore_diff_properties=False)

    referer = request.META.get('HTTP_REFERER')
    return HttpResponseRedirect(referer)