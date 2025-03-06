from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse, HttpResponseRedirect

from synchronization.models import Sync_Parameters_Logs
from synchronization.services.SyncInstantService import SyncInstantService


@staff_member_required
def sync_parameters_logs_execute(request, sync_parameters_logs_id):
    if not request.user.is_authenticated:
        return JsonResponse({"errors": "You are not authorized to view this page."}, status=403)

    sync_parameters_logs_obj = Sync_Parameters_Logs.objects.get(id=sync_parameters_logs_id)

    sync_parameters_logs_obj.status_code = sync_parameters_logs_obj.StatusCode.IN_PROGRESS
    correct_status = SyncInstantService.get_correct_status(sync_parameters_logs_obj)
    sync_parameters_logs_obj.status_code = correct_status
    sync_parameters_logs_obj.save()


    SyncInstantService.update_remote_contacts(
        [sync_parameters_logs_obj],
        employee_obj=sync_parameters_logs_obj.employee,
        contact_privser_obj=sync_parameters_logs_obj.contact_privser
    )

    referer = request.META.get('HTTP_REFERER')
    return HttpResponseRedirect(referer)
