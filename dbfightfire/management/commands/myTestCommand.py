from django.core.management.base import BaseCommand

from dbfightfire.services.GohighlevelService import GohighlevelService


# python manage.py myTestCommand --from_date="2024-11-21 14:30:00"
class Command(BaseCommand):
    help = "Run UpdateFromEWS"

    def add_arguments(self, parser):
        parser.add_argument(
            '--from_date',
            type=str,
            help='Specify the start date and time in the format YYYY-MM-DD HH:MM:SS',
        )

    def handle(self, *args, **options):
        from_date_str = options.get('from_date')

        service = GohighlevelService()
        service.update_custom_fields_in_db()
        service.get_in_progress_fields_from_contacts_ews_and_update_gohighlevel_db()
        self.stdout.write(self.style.SUCCESS('Done') + '\n')