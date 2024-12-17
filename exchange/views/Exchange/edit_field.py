from django.template.defaultfilters import random
from django.views import View
from django.http import JsonResponse
import json
import random

from exchange.models import Request_To_Exchange
from exchange.services.ExchangeService import ExchangeService

class ApiView(View):

    def get(self, request):
        # with open("responsesPOSTnew.txt", "w", encoding="utf-8") as file:
        #     file.write(str(request.body))
        # request.GET.get("val", None)

        json_string =  {
            "status" : "ok-tests: "+str(random.randint(1000, 9999))
        }

        # property_name_to_set = "Test 333"
        # # property_type_to_set = "String"
        # field_value_to_set = "t-334"
        # contact_email = "test10@automation.com"

        # property_name_to_set = "Driver's License Expiration Date"
        # # property_type_to_set = "SystemTime"
        # # property_type_to_set = "String"
        # field_value_to_set = "Driver's License Expiration Date"
        # contact_email = "dmytro.svietnoi@gmail.com"

        property_name_to_set = "phone_numbers"
        # property_type_to_set = "SystemTime"
        # property_type_to_set = "String"
        field_value_to_set = "+33444556"
        contact_email = "Test10@Automation.com"

        property_name_to_set = "job_title"
        # property_type_to_set = "SystemTime"
        # property_type_to_set = "String"
        field_value_to_set = "Job test title24"
        contact_email = "Test10@Automation.com"

        property_name_to_set = "Last Login LD"
        field_value_to_set = "10-22-2024 00:00:00"
        contact_email = "Test10@Automation.com"

        property_name_to_set = "Manifest Date, 2024"
        field_value_to_set = "2022-11-22 00:00:00"
        contact_email = "Test10@Automation.com"

        # property_name_to_set = "phone_numbers"
        # # property_type_to_set = "SystemTime"
        # # property_type_to_set = "String"
        # field_value_to_set = "987654321"
        # contact_email = "Test10@Automation.com"

        # exchange_service.edit_field(property_name_to_set, field_value_to_set, contact_email)

        return JsonResponse(json_string)

    def post(self, request) -> JsonResponse:
        data = json.loads(request.body)
        response = handle_requested_data(data)

        return JsonResponse(response)

def handle_requested_data(data):

    contact_email = data.get("email", "ERROR.NOT.FOUND")
    request_to_exchange = Request_To_Exchange.objects.create(
        request=data,
        email=contact_email,
        status_code=Request_To_Exchange.StatusCode.NEW
    )

    # TODO background задача обработки запросов из таблицы созданной выше

    # exchange_service = ExchangeService()
    # exchange_service.handle_request_to_exchange(request_to_exchange)

    return JsonResponse({'status': 'ok'}, status=200)
