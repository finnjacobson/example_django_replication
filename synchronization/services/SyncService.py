from django.db import transaction
from django.db.models import Q

from core.tasks.sync_tasks import add_sync_to_db_task
from exchange.models.ContactsParameters import Contacts_Parameters as Contacts_Parameters_Exchange
from exchange.services.ExchangeService import ExchangeService
from privser.models.ContactsParameters import Contacts_Parameters as Contacts_Parameters_Privser
from privser.models.CustomFields import Custom_Fields
from synchronization.models.Sync import Sync
from synchronization.models.SyncParameters import Sync_Parameters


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
    # @transaction.atomic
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

        sync_obj, created = Sync.objects.get_or_create(
            email=email,
            defaults={
                "status_code": Sync.StatusCode.NEW
            }
        )
        if not created:
            sync_obj.save()

        if changed_properties_privser:
            # changed_properties_privser = PrivserService.update_keys_by_mapping(changed_properties_privser)
            for key, value in changed_properties_privser.items():

                custom_fields_obj = Custom_Fields.objects.filter(
                    Q(privser_id=key) | Q(privser_name=key)
                )

                error = []
                exchange_value_from_db = None
                exchange_datetime_from_db = None
                privser_value_from_db = None
                privser_datetime_from_db = None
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
                        exchange_datetime_from_db = contacts_parameters_exchange_obj.updated_at
                    except Exception as e:
                        # error.append(str(e))
                        exchange_value_from_db = None
                        exchange_datetime_from_db = None

                    try:
                        contacts_parameters_privser_obj = Contacts_Parameters_Privser.objects.get(
                            contacts__email=email,
                            name__in=[custom_fields_obj_first.privser_name, custom_fields_obj_first.privser_id],
                        )
                        privser_value_from_db = contacts_parameters_privser_obj.value
                        privser_datetime_from_db = contacts_parameters_privser_obj.updated_at
                    except Exception as e:
                        # error.append(str(e))
                        privser_value_from_db = None
                        privser_datetime_from_db = None

                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        privser_custom_fields=custom_fields_obj_first,
                        defaults={
                            "privser_value": privser_value_from_db,
                            "privser_datetime": privser_datetime_from_db,
                            "exchange_value": exchange_value_from_db,
                            "exchange_datetime": exchange_datetime_from_db,
                            "body": error
                        }
                    )

                if not created:
                    sync_parameters_obj.exchange_value = exchange_value_from_db
                    sync_parameters_obj.exchange_datetime = exchange_datetime_from_db
                    sync_parameters_obj.privser_value = privser_value_from_db
                    sync_parameters_obj.privser_datetime = privser_datetime_from_db
                    sync_parameters_obj.body = error

                sync_parameters_obj.removed = sync_parameters_obj.exchange_value == sync_parameters_obj.privser_value
                sync_parameters_obj.save()


        if changed_properties_exchange:
            for key, value in changed_properties_exchange.items():

                custom_fields_obj = Custom_Fields.objects.filter(exchange_property__property_name=key)

                error = []
                exchange_value_from_db = None
                exchange_datetime_from_db = None
                privser_value_from_db = None
                privser_datetime_from_db = None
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
                        contacts_parameters_exchange_obj = Contacts_Parameters_Exchange.objects.get(
                            contacts__email=email,
                            name=custom_fields_obj_first.exchange_property.property_name,
                        )
                        exchange_value_from_db = contacts_parameters_exchange_obj.value
                        exchange_datetime_from_db = contacts_parameters_exchange_obj.updated_at
                    except Exception as e:
                        # error.append(str(e))
                        exchange_value_from_db = None
                        exchange_datetime_from_db = None

                    try:
                        contacts_parameters_privser_obj = Contacts_Parameters_Privser.objects.get(
                            contacts__email=email,
                            name__in=[custom_fields_obj_first.privser_name, custom_fields_obj_first.privser_id],
                        )
                        privser_value_from_db = contacts_parameters_privser_obj.value
                        privser_datetime_from_db = contacts_parameters_privser_obj.updated_at
                    except Exception as e:
                        # error.append(str(e))
                        privser_value_from_db = None
                        privser_datetime_from_db = None

                    sync_parameters_obj, created = Sync_Parameters.objects.get_or_create(
                        sync=sync_obj,
                        privser_custom_fields=custom_fields_obj_first,
                        defaults={
                            "privser_value": privser_value_from_db,
                            "privser_datetime": privser_datetime_from_db,
                            "exchange_value": exchange_value_from_db,
                            "exchange_datetime": exchange_datetime_from_db,
                            "body": error
                        }
                    )

                if not created:
                    sync_parameters_obj.exchange_value = exchange_value_from_db
                    sync_parameters_obj.exchange_datetime = exchange_datetime_from_db
                    sync_parameters_obj.privser_value = privser_value_from_db
                    sync_parameters_obj.privser_datetime = privser_datetime_from_db
                    sync_parameters_obj.body = error

                sync_parameters_obj.removed = sync_parameters_obj.exchange_value == sync_parameters_obj.privser_value
                sync_parameters_obj.save()

        status_code = SyncService.get_correct_status(sync_obj)
        sync_obj.status_code = status_code
        sync_obj.save()

    @staticmethod
    def get_correct_status(sync_obj: Sync):
        if not isinstance(sync_obj, Sync):
            raise TypeError(f"Invalid object type: {type(sync_obj).__name__}")

        _, status = ExchangeService.find_user_by_email_or_id(contact_exc_email=sync_obj.email)
        if not status:
            return Sync.StatusCode.USER_NOT_FOUND

        if sync_obj.sync_parameters.exists():
            return Sync.StatusCode.IN_PROGRESS
        else:
            return Sync.StatusCode.NO_CHANGES