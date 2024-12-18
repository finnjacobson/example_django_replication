from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse, HttpResponseRedirect

from exchange.models import Contacts
from privser.services.PrivserService import PrivserService


@staff_member_required
def create_request_to_privser_from_contact(request, contact_id):
    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    privser_service = PrivserService()

    contact_db = Contacts.objects.get(
        id=contact_id
    )

    privser_service.create_request_to_privser_from_contact(contact_db)


    referer = request.META.get('HTTP_REFERER', '/admin/exchange/contacts/')
    return HttpResponseRedirect(referer)
