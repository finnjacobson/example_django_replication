from django.db import transaction
from django.db.models import Q

from core.tasks.sync_tasks import add_sync_to_db_task
from exchange.models.ContactsParameters import Contacts_Parameters as Contacts_Parameters_Exchange
from privser.models.ContactsParameters import Contacts_Parameters as Contacts_Parameters_Privser
from privser.models import Custom_Fields
from privser.services.PrivserService import PrivserService
from synchronization.models import Sync, Sync_Parameters


class SyncService:
    @staticmethod
    def handle_changed_properties_task(
            email: str,
            changed_properties_privser: dict = None,
            changed_properties_exchange: dict = None
    ):
        add_sync_to_db_task.apply_async(
            kwargs={
                "email": email,
                "changed_properties_privser": changed_properties_privser,
                "changed_properties_exchange": changed_properties_exchange
            }
        )

    @staticmethod
    @transaction.atomic
    def handle_changed_properties(
            email: str,
            changed_properties_privser: dict = None,
            changed_properties_exchange: dict = None
    ):
        """
        Handles property changes for privser and exchange.

        :param email: User email
        :param changed_properties_privser: Dictionary of changed privser properties
        :param changed_properties_exchange: Dictionary of changed exchange properties
        """

        changed_properties_privser = changed_properties_privser or {}
        changed_properties_exchange = changed_properties_exchange or {}

        changed_properties_privser.pop('lastActivity', None)
        changed_properties_privser.pop('date_updated', None)
        changed_properties_privser.pop('contactName', None)
        changed_properties_exchange.pop('display_name', None)

        email = email

        sync_obj, created = Sync.objects.get_or_create(
            email=email,
            defaults = {
                "status_code": Sync.StatusCode.NEW
            }
        )

        if changed_properties_privser:
            changed_properties_privser = PrivserService.update_keys_by_mapping(changed_properties_privser)
            for key, value in changed_properties_privser.items():

                custom_fields_obj = Custom_Fields.objects.filter(
                    Q(privser_id=key) | Q(privser_name=key)
                )

                exchange_value_from_db = None
                if not custom_fields_obj.exists():
                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        privser_property_not_found=key,
                        body={"privser": "no values found"},
                        defaults={
                            "privser_value": value,
                        }
                    )
                elif custom_fields_obj.count() > 1:
                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        privser_property_not_found=key,
                        body={"privser": "Many values found"},
                        defaults={
                            "privser_value": value,
                        }
                    )
                else:
                    custom_fields_obj_first = custom_fields_obj.first()
                    try:
                        contacts_parameters_exchange_obj = Contacts_Parameters_Exchange.objects.get(
                            contacts__email=email,
                            name=custom_fields_obj_first.exchange_property.property_name,
                        )
                        exchange_value_from_db = contacts_parameters_exchange_obj.value
                    except Exception as e:
                        exchange_value_from_db = None
                        
                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        privser_custom_fields=custom_fields_obj_first,
                        defaults={"privser_value": value, "exchange_value": exchange_value_from_db}
                    )


                if not created:
                    sync_parameters_obj.exchange_value = exchange_value_from_db
                    sync_parameters_obj.privser_value = value
                    sync_parameters_obj.save(update_fields=["privser_value","exchange_value"])

        if changed_properties_exchange:
            for key, value in changed_properties_exchange.items():
                custom_fields_obj = Custom_Fields.objects.filter(exchange_property__property_name=key)

                privser_value_from_db = None
                if not custom_fields_obj.exists():
                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        exchange_property_not_found=key,
                        body={"exchange": "no values found"},
                        defaults={
                            "exchange_value": value,
                        }
                    )
                elif custom_fields_obj.count() > 1:
                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        exchange_property_not_found=key,
                        body={"exchange": "Many values found"},
                        defaults={
                            "exchange_value": value,
                        }
                    )
                else:
                    custom_fields_obj_first = custom_fields_obj.first()
                    try:
                        contacts_parameters_privser_obj = Contacts_Parameters_Privser.objects.get(
                            contacts__email=email,
                            name__in=[custom_fields_obj_first.privser_name, custom_fields_obj_first.privser_id],
                        )
                        privser_value_from_db = contacts_parameters_privser_obj.value
                    except Exception as e:
                        privser_value_from_db = None

                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        privser_custom_fields=custom_fields_obj_first,
                        defaults={"exchange_value": value, "privser_value": privser_value_from_db}
                    )


                if not created:
                    sync_parameters_obj.privser_value = privser_value_from_db
                    sync_parameters_obj.exchange_value = value
                    sync_parameters_obj.save(update_fields=["exchange_value", "privser_value"])


                if sync_parameters_obj.exchange_value == sync_parameters_obj.privser_value:
                    sync_parameters_obj.delete()

        if changed_properties_exchange or changed_properties_privser:
            sync_obj.status_code = Sync.StatusCode.IN_PROGRESS
            sync_obj.save(update_fields=['status_code'])