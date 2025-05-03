from django.core.management.base import BaseCommand

from synchronization.models import Sync_Parameters_Logs
from synchronization.services.SyncInstantService import SyncInstantService


class Command(BaseCommand):
    help = "repeatSyncParametersLogsCommand"


    def handle(self, *args, **options):
        print("-=start=-")
        ids = list(Sync_Parameters_Logs.objects.filter(
            status_code__in = (Sync_Parameters_Logs.StatusCode.ERROR_API, Sync_Parameters_Logs.StatusCode.IN_PROGRESS)
        ).values_list("id", flat=True))

        for sync_parameters_logs_id in ids:
            print("sync_parameters_logs_id: ", sync_parameters_logs_id)
            SyncInstantService.repeat_update_remote_contacts(sync_parameters_logs_id=sync_parameters_logs_id)

        print("-=end=-")
