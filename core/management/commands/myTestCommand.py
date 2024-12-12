from django.core.management.base import BaseCommand

from exchange.models import Request_To_Exchange
from exchange.services.ExchangeEditFieldsService import ExchangeEditFieldsService
from privser.services.PrivserAPIService import PrivserAPIService
from privser.services.PrivserService import PrivserService


# python manage.py myTestCommand --from_date="2024-11-21 14:30:00"
class Command(BaseCommand):
    help = "Run UpdateFromExchange"

    def add_arguments(self, parser):
        parser.add_argument(
            "--from_date",
            type=str,
            help="Specify the start date and time in the format YYYY-MM-DD HH:MM:SS",
        )

    def handle(self, *args, **options):
        exchange_edit_fields_service = ExchangeEditFieldsService()

        data = Request_To_Exchange.objects.get(
            id=20
        ).request


        res = exchange_edit_fields_service.handle_data(data=data)
        print(res)
        exit()

        # ___
        from_date_str = options.get("from_date")

        privser_service = PrivserService()
        privser_api_service = PrivserAPIService()

        # user_id = "sZmDH4ccGYCrYZiIYDf5"
        # user_email = "test9@automation.com"

        # data = privser_api_service.get_contacts()
        # data = privser_api_service.update_contact()
        # data = privser_api_service.get_custom_fields()
        # data = privser_api_service.get_custom_fields_by_user("vgMeNhfdYnH0tNPHHc8y")
        # data = privser_api_service.get_contacts_by_query("dmnoi@gmail.com")
        # data = privser_api_service.get_contact_id_from_email("dmoi@gmail.com") #vgMeNhfdYnH0tNPHHc8y

        # formatted_response = json.dumps(data, indent=4, ensure_ascii=False)
        # print(data)
        # print(formatted_response)
        # exit()

        contacts_in_progres = privser_service.get_contacts_in_progres()
        privser_service.get_in_progress_fields_from_contacts_and_update_privser_db(contacts_in_progres)

        self.stdout.write(self.style.SUCCESS("Done") + "\n")