from datetime import datetime
from django.core.management.base import BaseCommand

from privser.services.PrivserUpdatesService import PrivserUpdatesService


# python manage.py runUpdateFromPrivserCommand --refresh [1733418393723, 'NCebHd54oUoRTyTqcvYm']
# python manage.py runUpdateFromPrivserCommand --refresh --query="startAfter=1678922881588&startAfterId=pvrye2Mpm6kv6EWCmqL6" тест последних пару страниц
# python manage.py runUpdateFromPrivserCommand --refresh - если падает, то смотрим в консоли query и стартуем с него
# 'total': 44099,
class Command(BaseCommand):
    help = "Run UpdateFromPrivserCommand"

    def add_arguments(self, parser):
        parser.add_argument(
            "--refresh",
            action="store_true",
            help="Refresh all contacts",
        )

        parser.add_argument(
            "--param1",
            type=str,
            help="param1",
        )

        parser.add_argument(
            "--param2",
            type=str,
            help="param2",
        )

    def handle(self, *args, **options):
        refresh_all_contacts = options["refresh"]
        param1 = options.get("param1")
        param2 = options.get("param2")

        formatted_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.stdout.write(self.style.NOTICE(str(formatted_datetime)))

        PrivserUpdatesService.get_and_update_all_fields_for_all_contacts(param1=param1, param2=param2, ignore_diff_properties=refresh_all_contacts)

        formatted_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.stdout.write(self.style.NOTICE(str(formatted_datetime)))
        # self.stdout.write(self.style.NOTICE(str(list_of_changed_emails)))

        self.stdout.write(self.style.SUCCESS("Done") + "\n")
