from django.core.management.base import BaseCommand
from core.services.ChangedParametersService import ChangedParametersService

# python manage.py changeQueueHandleCommandCommand
class Command(BaseCommand):
    help = "Run changeQueueHandleCommandCommand"

    def handle(self, *args, **options):
        ChangedParametersService.send_grouped_changes()