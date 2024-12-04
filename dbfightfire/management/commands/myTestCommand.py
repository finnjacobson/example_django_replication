from django.core.management.base import BaseCommand

from dbfightfire.services.PrivserService import PrivserService


# python manage.py myTestCommand --from_date="2024-11-21 14:30:00"
class Command(BaseCommand):
    help = "Run UpdateFromExchange"

    def add_arguments(self, parser):
        parser.add_argument(
            '--from_date',
            type=str,
            help='Specify the start date and time in the format YYYY-MM-DD HH:MM:SS',
        )

    def handle(self, *args, **options):
        from_date_str = options.get('from_date')

        # service = PrivserService()
        # service.update_custom_fields_in_db()
        # service.get_in_progress_fields_from_exchange_contacts_and_update_privser_db()
        self.stdout.write(self.style.SUCCESS('Done') + '\n')