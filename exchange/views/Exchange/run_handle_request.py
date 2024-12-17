from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse

from exchange.models import Request_To_Exchange
from exchange.services.ExchangeService import ExchangeService

@staff_member_required
def run_handle_request(request, id):

    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    exchange_service = ExchangeService()
    request_to_exchange = Request_To_Exchange.objects.get(
        id=id
    )
    status_code, errors = exchange_service.handle_request_to_exchange(request_to_exchange)
    response_data = {
        "id": id,
        "status_code": status_code,
        "errors": errors
    }
    return JsonResponse(response_data)