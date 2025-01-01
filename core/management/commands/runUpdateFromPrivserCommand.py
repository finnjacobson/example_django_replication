from datetime import datetime
from django.core.management.base import BaseCommand

from privser.services.PrivserUpdatesService import PrivserUpdatesService


# python manage.py runUpdateFromPrivserCommand --refresh
class Command(BaseCommand):
    help = "Run UpdateFromPrivserCommand"

    def add_arguments(self, parser):
        parser.add_argument(
            "--refresh",
            action="store_true",
            help="Refresh all contacts",
        )

    def handle(self, *args, **options):
        refresh_all_contacts = options["refresh"]

        formatted_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        PrivserUpdatesService.get_and_update_all_fields_for_all_contacts(ignore_diff_properties=refresh_all_contacts)

        self.stdout.write(self.style.NOTICE(str(formatted_datetime)))
        # self.stdout.write(self.style.NOTICE(str(list_of_changed_emails)))

        self.stdout.write(self.style.SUCCESS("Done") + "\n")
