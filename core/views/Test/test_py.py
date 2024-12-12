from django.http import JsonResponse
from django.views import View

from django.db import connections
from core.models import Cron_Logs


class TestView(View):

    def get(self, request):
        Cron_Logs.objects.create(body={"ggg": f"The existence of the lock file is NNNNNNNNNNNNNNNN second`s"})


        """
        custom_fields = Custom_Fields.objects.all().values("privser_id", "privser_name", "exchange_property_name")
        print(custom_fields)

        name = "Rating2"

        try:
            custom_field = custom_fields.get(exchange_property_name=name)
        except Custom_Fields.DoesNotExist:
            custom_field = None
            print("No match found.")
        except Custom_Fields.MultipleObjectsReturned:
            custom_field = None
            print("Multiple matches found.")

        print(custom_field["privser_id"])
        """

        return JsonResponse({"sssss": "ok"})
