from exchange.models.ContactsParameters import Contacts_Parameters as Contacts_Parameters_Exchange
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
        from core.tasks.sync_tasks import add_sync_to_db_task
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
        from core.services.SanitazerService import SanitazerService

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
            from django.db.models import Q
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
                            contacts_parameters=custom_fields_obj_first.exchange_property,
                        )
                        exchange_value_from_db = contacts_parameters_exchange_obj.value
                        exchange_datetime_from_db = contacts_parameters_exchange_obj.updated_at
                    except Exception as e:
                        error.append(str(e))
                        exchange_value_from_db = None
                        exchange_datetime_from_db = None

                    try:
                        contacts_parameters_privser_obj = Contacts_Parameters_Privser.objects.get(
                            contacts__email=email,
                            name__in=[custom_fields_obj_first.privser_name, custom_fields_obj_first.privser_id],
                        )
                        privser_value_from_db = SanitazerService.normalize_to_str_by_property_type_for_privser(
                            value=contacts_parameters_privser_obj.value,
                            property_type=custom_fields_obj_first.privser_dataType,
                            output_format="%Y-%m-%d"
                        )
                        privser_datetime_from_db = contacts_parameters_privser_obj.updated_at
                    except Exception as e:
                        error.append(str(e))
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
                            contacts_parameters=custom_fields_obj_first.exchange_property,
                        )
                        exchange_value_from_db = contacts_parameters_exchange_obj.value
                        exchange_datetime_from_db = contacts_parameters_exchange_obj.updated_at
                    except Exception as e:
                        error.append(str(e))
                        exchange_value_from_db = None
                        exchange_datetime_from_db = None

                    try:
                        contacts_parameters_privser_obj = Contacts_Parameters_Privser.objects.get(
                            contacts__email=email,
                            name__in=[custom_fields_obj_first.privser_name, custom_fields_obj_first.privser_id],
                        )
                        privser_value_from_db = SanitazerService.normalize_to_str_by_property_type_for_privser(
                            value=contacts_parameters_privser_obj.value,
                            property_type=custom_fields_obj_first.privser_dataType,
                            output_format="%Y-%m-%d"
                        )
                        privser_datetime_from_db = contacts_parameters_privser_obj.updated_at
                    except Exception as e:
                        error.append(str(e))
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

        from exchange.services.ExchangeService import ExchangeService
        _, status = ExchangeService.find_user_by_email_or_id(contact_exc_email=sync_obj.email)

        if not status:
            return Sync.StatusCode.USER_NOT_FOUND

        try:
            if sync_obj.sync_parameters.exists():
                return Sync.StatusCode.IN_PROGRESS
            else:
                return Sync.StatusCode.NO_CHANGES
        except Exception as e:
            return Sync.StatusCode.ERROR

    @staticmethod
    def update_remote_contacts(sync_obj: Sync):
        if not isinstance(sync_obj, Sync):
            raise TypeError(f"Invalid object type: {type(sync_obj).__name__}")
        from privser.services.PrivserService import PrivserService

        sync_main_fields_privser_dict = {}
        sync_custom_fields_privser_dict = {}
        sync_parameters_exchange_dict = {}
        for sync_parameters_i in sync_obj.get_active_parameters():
            # Skip if both conditions are true
            if sync_parameters_i.privser_apply and sync_parameters_i.exchange_apply:
                continue

            # Skip if both conditions are false
            if not sync_parameters_i.privser_apply and not sync_parameters_i.exchange_apply:
                continue

            if sync_parameters_i.exchange_apply:
                if sync_parameters_i.privser_custom_fields.main_field:
                    sync_main_fields_privser_dict[sync_parameters_i.privser_custom_fields.privser_name] = sync_parameters_i.exchange_value
                else:
                    sync_custom_fields_privser_dict[sync_parameters_i.privser_custom_fields.privser_id] = sync_parameters_i.exchange_value

            if sync_parameters_i.privser_apply:
                sync_parameters_exchange_dict[sync_parameters_i.privser_custom_fields.exchange_property.property_name] = sync_parameters_i.privser_value
                continue


        # UPDATE IN PRIVSER:
        contact_id = PrivserService.privser_api_service.get_contact_id_from_email(sync_obj.email)

        # sync_main_fields_privser_dict = {'dateOfBirth': '2011-01-11 11:00:00', 'firstName': 'Test-8fn'}
        # sync_custom_fields_privser_dict = {'04rXHtJ3rctIgAXu39aM': 'Test-114', 'PQQjv7xlRat4kyGjGZlc': 'Test-8444', '7uSOnJcfst4XQski7gGU': '1'}
        response_privser = PrivserService.privser_api_service.update_contacts_fields(
            contact_id,
            main_fields=sync_main_fields_privser_dict,
            custom_fields=sync_custom_fields_privser_dict
        )

        response_main_fields = response_privser.get("contact")
        for key, value in sync_main_fields_privser_dict.items():
            result = response_main_fields.get(key)
            if result == value:
                sync_parameters_object = Sync_Parameters.objects.get(sync=sync_obj, privser_custom_fields__privser_name=key)
                sync_parameters_object.removed = True
                sync_parameters_object.body = {"removed": "from_privser"}
                sync_parameters_object.save()
                print("REMOVE-main: ", key)

        response_custom_field = response_privser.get("contact").get("customField")
        for key, value in sync_custom_fields_privser_dict.items():
            result = next((item["value"] for item in response_custom_field if item["id"] == key), None)
            if result == value:
                sync_parameters_object = Sync_Parameters.objects.get(sync=sync_obj, privser_custom_fields__privser_id=key)
                sync_parameters_object.removed = True
                sync_parameters_object.body = {"removed": "from_privser"}
                sync_parameters_object.save()
                print("REMOVE-custom: ", key)

        if sync_main_fields_privser_dict or sync_custom_fields_privser_dict:
            from privser.services.PrivserUpdatesService import PrivserUpdatesService
            # print(response_main_fields)
            # exit()

            #{'id': 'olV8ESTkIxjTCdPD9peS', 'customField': [{'id': 'av2V1BswRE3OTEkhgkXl', 'value': '2008-01-14'}, {'id': 'PQQjv7xlRat4kyGjGZlc', 'value': 'Test-8444'}, {'id': 'HQ6wROTWYZhoXjucpQMx', 'value': '2008-01-14'}, {'id': 'CYOHsc5h5Uj0LzgTuE4A', 'value': '2008-01-14'}, {'id': 'SY1NoC9xu6wrhBweehkY', 'value': '0008-01-01'}, {'id': 'mTFGa6c5TJR2NI8toH1n', 'value': 'Test-8p'}, {'id': '04rXHtJ3rctIgAXu39aM', 'value': 'Test-114'}, {'id': '7uSOnJcfst4XQski7gGU', 'value': '5'}, {'id': 'qO55mCzbPo4JIJSxjJ1D', 'value': '2008-01-14'}, {'id': 'o7uVrVIkplYR9x5qgrVJ', 'value': '2008-01-14'}, {'id': '7IqrnV9HzPusQ4V7wvlA', 'value': '2008-01-14'}, {'id': '3V0WKqUoQWpmRVxk22Aj', 'value': '2008-01-14'}, {'id': 'MAgYPm1JpjAGMljU3Ors', 'value': '2008-01-14'}, {'id': 'Z2Qmxxi9aXTnop12UbQf', 'value': '2008-01-14'}, {'id': 'mZJGsMEbif9YzSVLEICl', 'value': '2008-01-14'}, {'id': '1pFn5QQKFCbR4UiC2ysC', 'value': '2008-01-14'}, {'id': 'd5r6UOOKJgzUOX5973ms', 'value': '2008-01-14'}, {'id': 'ADdO9wSMQhJrkoPJCauP', 'value': '2008-01-14'}, {'id': '3p5fBPus6y8cHplr8EAS', 'value': '2008-01-14'}, {'id': 'H39wKaOL9jiah8ZUvk1j', 'value': '2008-01-14'}, {'id': 'hGyjzjeHrJnJYRHNoaTJ', 'value': '2008-01-14'}, {'id': 'WoV8yMXrNOwBgbnQFCfX', 'value': '2008-01-14'}, {'id': 'r5HgiqUQyKAHYQNps1Is', 'value': '2008-01-14'}, {'id': 'qkEA5LI53NtGF2vk22LK', 'value': '2008-01-14'}, {'id': 'hSOoIA4zEhwoVvVsr95i', 'value': '2008-01-14'}, {'id': 'ds5zBgH8ksu0oYSRcf61', 'value': '2008-01-14'}, {'id': 'TyiuTJjGkL2HTODMqyJt', 'value': '2008-01-14'}, {'id': 'VpFZZBwPGUAiaX8WcDBt', 'value': '2008-01-14'}, {'id': 'aafTPWCAgZ0uh7W0gayv', 'value': '2008-01-14'}, {'id': 's0dFY10H6Y3Tpo5mPZsG', 'value': '2008-01-14'}, {'id': 'u4ESg1KnAfvdwRNoC42O', 'value': '2008-01-14'}, {'id': 'D84JSMkrnUw1jHqwm264', 'value': '2008-01-14'}, {'id': 'vQy8jKokVV1b3vDrK74L', 'value': '2008-01-14'}, {'id': 'rFfIJqx3T2prE6GtWEhv', 'value': '2008-01-14'}, {'id': 'N2XGnWDwy60WLJXKCdZb', 'value': '2008-01-14'}, {'id': 'hTRASf3yPwuzmnx6tqJZ', 'value': '2008-01-14'}, {'id': 'o8VjNMK08RCHbQsxLjsy', 'value': '2008-01-14'}, {'id': '2yah4I5XjQzvrlLwHHFf', 'value': '2008-01-14'}, {'id': 'xDvLnQen4S6droyxyg5g', 'value': 'Test-8'}, {'id': 'G5SsW76vqOL7w1jX0jSN', 'value': 'Test-8'}, {'id': '0hbMYxmLfHaKTgTZGajS', 'value': 'Test-8'}, {'id': '0j80kfR1eLjswVdsWYej', 'value': 'Test-8'}, {'id': '6RfwRaUqFzoJcqnb2WuZ', 'value': 'Test-8'}, {'id': 'mOucgDoTqv0PBLlPeoFn', 'value': 'Test-8'}, {'id': '8TJEU9VQkm6JGjifyWPK', 'value': 'Test-8'}, {'id': 'OZ8LrbZPEL0OHapc6OOW', 'value': 'Test-8'}, {'id': 'BjXuXLoOaTPqWJPeh9Kx', 'value': 'Test-8'}, {'id': 'fLvjQ0ySoDaJN2PpxxBX', 'value': 'Test-8'}, {'id': 'mylXAEjqLkCtbWdWTV1I', 'value': 'Test-8'}, {'id': 'Atg8EXNxpIPEgJ1q8mSx', 'value': 'Test-8'}, {'id': 'ku5w02dMRKQoGeimT3xd', 'value': 'Test-8'}, {'id': 'YsPqqx5PKsJ7mm4t9pvz', 'value': 'Test-8'}, {'id': 'INTJvPgL1Szo6Mpv7CWB', 'value': 'Test-8'}, {'id': 'SsEeU0sZ7mxUNz0WN4dZ', 'value': 'Test-8'}, {'id': 'VCADmKiPTQKspSEeSuja', 'value': 'Test-8'}, {'id': 'jRM6IWVj6jOWbtdEHUO8', 'value': 'Test-8'}, {'id': '90ljiAKT3fE2BVayB1lg', 'value': 'Test-8'}, {'id': 'Nh3k5dCDoLQrx5gCgDQp', 'value': 'Test-8'}, {'id': 'SVQp3GLdl2vJBhRTyHx5', 'value': 'Test-8'}, {'id': 'TCPAAiA5MgpGxScl8kY7', 'value': 'Test-11'}, {'id': 'hOkf3yK2Ivvgk8Jz1jhF', 'value': 'Test-8'}, {'id': '65vjp0QM7IzktB1DpZuo', 'value': 'Test-8'}, {'id': 'wda6XQhA7FV9bg5tMxS6', 'value': 'Test-8'}, {'id': 'qVwsx3Frtew760WrtKRy', 'value': 'Test-8'}, {'id': 'omERogcuVLfW1x5jsuGJ', 'value': 'Test-8'}, {'id': 'HPqgtiImMH8bhslqAnvI', 'value': 'Test-8'}, {'id': 'smnHvIZnHoc49KvnC1kC', 'value': 'Test-8'}, {'id': 'vidKraGmTXWlVkZFHa63', 'value': 'Test-8'}, {'id': 'eSjLZ2SJPlWozgz8ViEh', 'value': 'Test-8'}, {'id': 'g5owdYBnPOXLvUxuDn3m', 'value': 'Test-8'}, {'id': 'xHxUYch3LjSRFFXNozMn', 'value': 'Test-8'}, {'id': '5Yp8IH88UEYiL1J05rGU', 'value': 'Test-8'}, {'id': 'HB2eX4g6JNpTXpF63kQW', 'value': 8}, {'id': 'SOF9OuxEiy2tRSehOprR', 'value': 'Test-8'}, {'id': 'gUrIzyXMEYDCUWGKBw0a', 'value': 'Test-8'}, {'id': '79mquCMiNg6bxWLlwMV1', 'value': 8}, {'id': 'aSYWe6jkeopJJoHnUZ10', 'value': 'Test-8'}, {'id': 'ec1ZnFUfwBA6dgXGK3Vz', 'value': 'Test-8'}, {'id': 'rLVyofvDdBB9JYesGIof', 'value': 'Test-8'}, {'id': 'oPspwpIccg9WS2WYCFJx', 'value': 'Test-8'}, {'id': 'vFXuEfH8wM6pRCS3sPBf', 'value': 'Test-8'}, {'id': 'HbQhrEobGjnx7cihVTEc', 'value': 'Test-8'}, {'id': 'H06KAmcuSIj1DIui3N5f', 'value': 8}, {'id': 'rKjeCXohfsP43llNBB23', 'value': '2008-01-14 15:00:00'}, {'id': '1ZfBSwfshHOF6ZUYMpkg', 'value': '2008-01-14 15:00:00'}, {'id': 'XN6lu00ZcdJSFmJ5Ma6s', 'value': '2008-01-14 15:00:00'}, {'id': 'VqYfJ9Kc8EwRJrCOb83W', 'value': 'Test-8'}, {'id': 'trFpsJ96xtEDHligE7lz', 'value': '2008-01-15'}, {'id': 'ta1NZ20M89rOLlGucd19', 'value': '0008-01-01'}, {'id': 'oK1fsQKY9iT9hfNu4Rlu', 'value': '2008-01-14'}, {'id': '95VrM0Uf4dku8s5OaiVI', 'value': '2008-01-14'}, {'id': 'kxSPAdc2wZpRCxLC79SE', 'value': '0008-01-01'}, {'id': 'XTDGPCYKOVfwFiKWXlzo', 'value': '0008-01-01'}, {'id': 'WQnFngSJ7ObFTTD0Zn7k', 'value': '0008-01-01'}, {'id': 'pqEz57amznOR2hnGHavL', 'value': '2008-01-14'}, {'id': 'ndembB0odlkBYDCVThuD', 'value': '0008-01-01'}, {'id': 'wgYrfUdWKVWAfHY0p1c8', 'value': '2008-01-14'}, {'id': 'IwNHG2Dy13Ny142UlzNd', 'value': '2008-01-14'}, {'id': 'uVKLtVWTnaEpnWR8QvkC', 'value': '0008-01-01'}, {'id': 'jy02XWUXAwEpCSDhytPl', 'value': '0008-01-01'}, {'id': 'OCE8W5Fv5ghitFDkEei9', 'value': '2008-01-14'}, {'id': 'uWYQvRS6Umgn2TBiyLEk', 'value': '2008-01-14'}, {'id': 'bqdJFUkB5TOZoXrYb5Th', 'value': '2008-01-14'}, {'id': 'SNo84AHg1td62sCGgN35', 'value': '2008-01-14'}, {'id': 'rwtNp49NpFt6DiwgPxaX', 'value': '2008-01-14'}, {'id': 'pAnpuWnNTauFZWeEU3iY', 'value': '2008-01-14'}, {'id': 'uJS9UOn5zj7FdguYucvC', 'value': '2008-01-14'}], 'dateAdded': '2024-10-23T00:01:51.634Z', 'type': 'lead', 'locationId': 'oCupZJEoKndmFk1XDVio', 'email': 'test10@automation.com', 'emailLowerCase': 'test10@automation.com', 'dnd': True, 'dndSettings': {'Call': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'Email': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'SMS': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'FB': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'WhatsApp': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}}, 'tags': ['instagram applicant - no privser'], 'state': 'Test-state', 'country': 'UG', 'city': 'PrivCity555', 'postalCode': 'Test-pcode555', 'lastName': 'Test-8p', 'lastNameLowerCase': 'test-8p', 'dateOfBirth': '2011-01-11', 'fullNameLowerCase': 'test-8fn test-8p', 'firstName': 'Test-8fn', 'firstNameLowerCase': 'test-8fn', 'phone': '+18888888888'}

            # fields_arr = PrivserService.get_all_fields_from_contact_response(response_main_fields)
            # PrivserUpdatesService.save_or_update_contacts_from_arr(fields_arr, ignore_diff_properties=False)
            # PrivserUpdatesService.update_all_fields_from_contact_email(sync_obj.email, ignore_diff_properties=False)


        print("sync_main_fields_privser_dict:", sync_main_fields_privser_dict)
        print("sync_custom_fields_privser_dict:", sync_custom_fields_privser_dict)
        print("sync_parameters_exchange_dict:", sync_parameters_exchange_dict)

        # UPDATE IN EXCHANGE:
        from exchange.services.ExchangeApiService import ExchangeApiService
        from exchange.services.ExchangeUpdatesService import ExchangeUpdatesService
        ExchangeApiService.update_exc_contact_by_email_with_data(email_exc=sync_obj.email, data=sync_parameters_exchange_dict)
        ExchangeUpdatesService.do_update_from_exchange_by_email(email_exc=sync_obj.email, ignore_diff_properties=False)
