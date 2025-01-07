import traceback
from core.tasks.privser_tasks import update_from_privser_by_email_task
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

        try:

            update_from_privser_by_email_task.apply_async(
                kwargs={
                    'contact_email': contact_email,
                    'ignore_diff_properties': False
                },
                countdown=30
            )
            # PrivserUpdatesService.update_all_fields_from_contact(contact_response=contact)
        except Exception as e:
            request_from_privser.status = Request_From_Privser.StatusCode.ERROR
            request_from_privser.errors = str(e)
            request_from_privser.critical = {"traceback": traceback.format_exc()}
            request_from_privser.save()

    return JsonResponse({'status': 'ok'}, status=200)
