import traceback
from datetime import datetime
from django.core.management.base import BaseCommand
import os, time

from core.models import Cron_Logs
from exchange.services.ExchangeUpdatesService import ExchangeUpdatesService


# python manage.py runUpdateFromExchangeCommand --ignore_diff_properties --from_date="2024-11-21 14:30:00"
class Command(BaseCommand):
    help = "Run UpdateFromExchange"

    def add_arguments(self, parser):
        parser.add_argument(
            "--ignore_diff_properties",
            action="store_true",
            help="ignore_diff_properties",
        )

        parser.add_argument(
            "--from_date",
            type=str,
            help="Specify the start date and time in the format YYYY-MM-DD HH:MM:SS",
        )

    def handle(self, *args, **options):
        ignore_diff_properties = options["ignore_diff_properties"]
        from_date_str = options.get("from_date")

        ExchangeUpdatesService.do_update_from_exchange(ignore_diff_properties=ignore_diff_properties, from_date=from_date_str)
        self.stdout.write(self.style.SUCCESS("Done") + "\n")


    def handle_OLD(self, *args, **options):
        ignore_diff_properties = options["ignore_diff_properties"]
        ignore_lock = options["ignore_lock"]
        from_date_str = options.get("from_date")

        lock_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runUpdateFromExchangeCommand.lock")
        formatted_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if os.path.exists(lock_file):
            # If Lock file is older than N seconds. Deleting it...
            file_age_seconds = time.time() - os.path.getmtime(lock_file)
            self.stdout.write(self.style.NOTICE(f"The existence of the lock file is {file_age_seconds} second`s"))
            Cron_Logs.objects.create(body={f"The existence of the lock file is {file_age_seconds} second`s"})
            if file_age_seconds > 3600:
                self.stdout.write(self.style.WARNING("Lock file is older than 1 hour."))
                self.stdout.write(self.style.NOTICE("Removing lock file."))
                os.remove(lock_file)
                return
            if ignore_lock is False:
                self.stdout.write(self.style.WARNING("The command is already running."))
                return
        else:
            with open(lock_file, "w") as f:
                self.stdout.write(self.style.NOTICE("Creating lock file.."))
                f.write(str(os.getpid()) + "\n")

        try:
            # RUN: do_update_from_exchange
            list_of_changed_emails = ExchangeUpdatesService.do_update_from_exchange(ignore_diff_properties=ignore_diff_properties, from_date=from_date_str)
            # RUN: авто проверка на существования юзера и смена статуса
            # ExchangeService.fetch_request_to_exchange_by_status_and_set_not_found()
            self.stdout.write(self.style.NOTICE(str(formatted_datetime)))
            self.stdout.write(self.style.NOTICE(str(list_of_changed_emails)))

            emails = {}
            if list_of_changed_emails:
                emails = {"emails": str(list_of_changed_emails)}

            Cron_Logs.objects.create(body={"date": str(formatted_datetime), **emails})
        except Exception as e:
            self.stdout.write(self.style.ERROR(str(e)))
            self.stdout.write(self.style.ERROR(traceback.format_exc()))
            Cron_Logs.objects.create(body={str(e)})
            # return {"status": Contacts_Prop_Logs.StatusCode.CRITICAL, "error": f"{e} + {traceback.format_exc()}"}

        # RUN: Get in_progress fields from contact Exchange and update Privser
        # privser_service = PrivserService()
        # try:
        #     privser_service.update_custom_fields_in_db()
        # except Exception as e:
        #     self.stdout.write(self.style.ERROR(str(e)))
        #     Cron_Logs.objects.create(body={str(e)})
        #
        # contacts_in_progres = privser_service.get_contacts_in_progres()
        # privser_service.get_in_progress_fields_from_contacts_and_update_privser_db(contacts_in_progres)

        self.stdout.write(self.style.NOTICE("Removing lock file."))
        os.remove(lock_file)
        self.stdout.write(self.style.SUCCESS("Done") + "\n")