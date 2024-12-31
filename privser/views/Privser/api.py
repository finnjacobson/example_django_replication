from django.http import JsonResponse
import json

from privser.models import Request_From_Privser

def handle_requested_data(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        contact_email = data.get("email", "ERROR.NOT.FOUND")
        request_from_privser = Request_From_Privser.objects.create(
            request=data,
            email=contact_email,
            status_code=Request_From_Privser.StatusCode.NEW
        )

    # TODO background задача обработки запросов из таблицы созданной выше

    # exchange_service = ExchangeService()
    # exchange_service.handle_request_to_exchange(request_to_exchange)

    return JsonResponse({'status': 'ok'}, status=200)
