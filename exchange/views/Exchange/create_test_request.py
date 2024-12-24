from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse

from core.services.TestAllFieldsService import TestAllFieldsService


@staff_member_required
def create_test_request_to_exchange(request):
    taf_service = TestAllFieldsService()
    response_data = taf_service.test_exchange()

    return JsonResponse(response_data)

def create_test_request_to_privser(request):
    taf_service = TestAllFieldsService()
    response_data = taf_service.test_privser()

    return JsonResponse(response_data)
