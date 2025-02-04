from django.core.management.base import BaseCommand
from exchange.services.ExchangeUpdatesService import ExchangeUpdatesService


# python manage.py updateLastModifiedContactsExchangeCommand
class Command(BaseCommand):
    help = "Run updateLastModifiedContactsExchangeCommand"

    def handle(self, *args, **options):
        ExchangeUpdatesService.do_update_from_exchange_by_last_modified_time_from_db()
        self.stdout.write(self.style.SUCCESS("Done") + "\n")
