from datetime import datetime
from django.core.management.base import BaseCommand

from privser.services.PrivserUpdatesService import PrivserUpdatesService


# python manage.py runUpdateFromPrivserCommand --refresh --query="startAfter=1678602334911&startAfterId=7FSfXokcMSYsBjGOqjxc"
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
            "--query",
            type=str,
            help="query",
        )

    def handle(self, *args, **options):
        refresh_all_contacts = options["refresh"]
        query = options.get("query")

        formatted_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        PrivserUpdatesService.get_and_update_all_fields_for_all_contacts(query=query, ignore_diff_properties=refresh_all_contacts)

        self.stdout.write(self.style.NOTICE(str(formatted_datetime)))
        # self.stdout.write(self.style.NOTICE(str(list_of_changed_emails)))

        self.stdout.write(self.style.SUCCESS("Done") + "\n")
