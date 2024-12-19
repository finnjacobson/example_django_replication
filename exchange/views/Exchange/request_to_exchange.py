from background_task import background
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse, HttpResponseRedirect

from exchange.models import Request_To_Exchange
from exchange.services.ExchangeService import ExchangeService

@staff_member_required
def request_to_exchange(request, request_to_exchange_id, operation):
    if operation == 'execute':
        referer = request.META.get('HTTP_REFERER', '/admin/exchange/request_to_exchange/')
        get_changes_without_saving = False
    elif operation == 'preview':
        referer = None
        get_changes_without_saving = True
    else:
        return JsonResponse({"errors": "Operation not defined."}, status=403)

    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    exchange_service = ExchangeService(get_changes_without_saving)
    request_to_exchange_db = Request_To_Exchange.objects.get(
        id=request_to_exchange_id
    )
    status_code, errors, body = exchange_service.handle_request_to_exchange(request_to_exchange_db)
    response_data = {
        "request_to_exchange_id": request_to_exchange_db.id,
        "body": body,
        "status_code": status_code.label,
        "errors": errors
    }
    if referer:
        return HttpResponseRedirect(referer)
    return JsonResponse(response_data)

@staff_member_required
def request_to_exchange_update_statuses_user_not_found(request):

    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    request_to_exchange_db = Request_To_Exchange.objects.filter(status_code__in=[0])

    for request_to_exchange_i in request_to_exchange_db:
        request_to_exchange_update_statuses_user_not_found_sub(request_to_exchange_i.id)

    response_data = {
        "status": "ok"
    }
    return JsonResponse(response_data)

@background(schedule=5)
def request_to_exchange_update_statuses_user_not_found_sub(request_to_exchange_id):
    request_to_exchange_db = Request_To_Exchange.objects.get(id=request_to_exchange_id)

    exchange_service = ExchangeService()
    exchange_service.request_to_exchange_find_and_set_status_user_not_found(request_to_exchange_db)

    print(f"Request {request_to_exchange_db.id} done.")