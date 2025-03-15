"""
import traceback
from decimal import Decimal
from operator import attrgetter
from exchangelib.indexed_properties import PhoneNumber, EmailAddress
from core.services.SanitazerService import SanitazerService
from exchange.models import Contacts_Prop, Request_To_Exchange
from exchange.services.ExchangeService import ExchangeService
from privser.models import Custom_Fields

class ExchangeRequestService(ExchangeService):
    sanitazer_service = SanitazerService()
    get_changes_without_saving = False
    body = {}

    def __init__(self, get_changes_without_saving = False):
        self.sanitazer_service = SanitazerService()
        self.get_changes_without_saving = get_changes_without_saving
        self.body = {}


    def handle_request_to_exchange(self, request_to_exchange: Request_To_Exchange):
        try:
            status_code, errors = self.handle_request_to_exchange_sub(request_to_exchange)
            if not self.get_changes_without_saving:
                request_to_exchange.errors = errors
                request_to_exchange.critical = None
                request_to_exchange.status_code = status_code
                request_to_exchange.save()
        except Exception as e:
            ExchangeService.contact_deregister_all_properties()

            status_code = Request_To_Exchange.StatusCode.ERROR
            errors = str(e)
            if not self.get_changes_without_saving:
                request_to_exchange.errors = errors
                request_to_exchange.critical = {"traceback": traceback.format_exc()}
                request_to_exchange.status_code = status_code
                request_to_exchange.save()

        return status_code, errors, self.body




    def handle_request_to_exchange_sub(self, request_to_exchange: Request_To_Exchange):

        data = request_to_exchange.request
        # email = data.get('email')
        email = request_to_exchange.email

        # custom_fields_values = Custom_Fields.objects.all().values("privser_name", "exchange_property__property_name")
        # custom_fields_values = Custom_Fields.objects.select_related("exchange_property").values("privser_name", "exchange_property__property_name")
        custom_fields_values = Custom_Fields.objects.select_related("exchange_property").values(
            "privser_name",
            "exchange_property__property_name",
            "exchange_property__property_type",
            "exchange_property__visibility",
            # "date_time_format",
        )

        lookup = {}
        register_properties_arr = {}
        for field in custom_fields_values:
            if any(field.get("privser_name") in item for item in data):
                if field["exchange_property__visibility"]:
                    lookup[field.get("privser_name")] = {
                        "exchange_property__property_name": field["exchange_property__property_name"],
                        "exchange_property__property_type": field["exchange_property__property_type"],
                        # "date_time_format": field["date_time_format"],
                        "new_value": data.get(field["privser_name"]),
                    }
                    if field.get("exchange_property__property_name") not in ExchangeService.ignore_register_property_list:
                        register_properties_arr[field.get("privser_name")] = {
                            "exchange_property__property_name": field["exchange_property__property_name"],
                            "exchange_property__property_type": field["exchange_property__property_type"],
                        }

        # formatted_json = json.dumps(lookup, indent=4)
        # print(formatted_json)
        # exit()


        for data_key, val in register_properties_arr.items():
            ExchangeService.contact_register_property(val.get("exchange_property__property_name"), val.get("exchange_property__property_type"))

        folder = ExchangeService.get_exchange_folder()

        try:
            # contact_item = account.contacts.filter(email_addresses=email)
            # contact_item = folder.filter(display_name = email)
            contact_item = folder.get(email_addresses=email)
        except Exception as e:
            errors = {"Email not found": email}
            status_code = Request_To_Exchange.StatusCode.USER_NOT_FOUND
            return status_code, errors

        # RUN
        status_return_arr = self.handle_lookup(contact_item, lookup, request_to_exchange, email)


        for data_key, val in register_properties_arr.items():
            self.contact_deregister_properties([val.get("exchange_property__property_name")])

        if Contacts_Prop_Logs.StatusCode.CRITICAL in status_return_arr:
            return Request_To_Exchange.StatusCode.ERROR, {}
        elif Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED in status_return_arr:
            return Request_To_Exchange.StatusCode.ERROR, {}
        elif Contacts_Prop_Logs.StatusCode.SAVE in status_return_arr:
            return Request_To_Exchange.StatusCode.COMPLETED, {}
        elif Contacts_Prop_Logs.StatusCode.IGNORE in status_return_arr:
            return Request_To_Exchange.StatusCode.IGNORE, {}

    @staticmethod
    def request_to_exchange_find_and_set_status_user_not_found(self, request_to_exchange: Request_To_Exchange) -> None:
        data = request_to_exchange.request
        # email = data.get('email')
        email = request_to_exchange.email
        folder = ExchangeService.get_exchange_folder()

        try:
            folder.get(email_addresses=email)
            request_to_exchange.critical = None
            request_to_exchange.status_code = Request_To_Exchange.StatusCode.IN_PROGRESS
            request_to_exchange.save()
        except Exception as e:
            errors = {"Email not found": email}
            request_to_exchange.errors = errors
            request_to_exchange.critical = None
            request_to_exchange.status_code = Request_To_Exchange.StatusCode.USER_NOT_FOUND
            request_to_exchange.save()


    def handle_lookup(self, contact_item, lookup, request_to_exchange, email):
    # Вроде как не используем этот метод уже
        status_return_arr = []
        for data_key, val in lookup.items():
            force_ignore = False
            exchange_property__property_name = val.get("exchange_property__property_name")
            new_value = val.get("new_value")



            if exchange_property__property_name == "MobilePhone":
                exchange_property__property_name = "phone_numbers"
                old_value_from_exchange = getattr(contact_item, exchange_property__property_name, None)
                old_value_exclude_current_phone = [phone for phone in old_value_from_exchange if phone.label != "MobilePhone"]
                if new_value:
                    new_value = [
                        PhoneNumber(label="MobilePhone", phone_number=new_value),
                    ]
                    new_value = old_value_exclude_current_phone + new_value
                    new_value.sort(key=attrgetter('label'))
                else:
                    new_value = old_value_exclude_current_phone
                    new_value.sort(key=attrgetter('label'))

            elif exchange_property__property_name == "Email":
                exchange_property__property_name = "email_addresses"
                old_value_from_exchange = getattr(contact_item, exchange_property__property_name, None)
                old_value_exclude_current_email = [email for email in old_value_from_exchange if email.label != "EmailAddress1"]
                if new_value:
                    new_value = [
                        EmailAddress(label="EmailAddress1", email=new_value),
                    ]
                    new_value = old_value_exclude_current_email + new_value
                    new_value.sort(key=attrgetter('label'))
                else:
                    new_value = old_value_exclude_current_email
                    new_value.sort(key=attrgetter('label'))




            # Если в названии поля есть phone, то редактируем значение
            # if "phone" in exchange_property__property_name:
            #     old_value_from_exchange = self.sanitazer_service.format_phone_sanitize_to_str(old_value_from_exchange)
            #     new_value = self.sanitazer_service.format_phone_sanitize_to_str(new_value)


            else:
                old_value_from_exchange = getattr(contact_item, exchange_property__property_name, None)

            old_value_from_exchange_sanitized = self.sanitazer_service.normalize_to_str_or_none(old_value_from_exchange)
            new_value_sanitized = self.sanitazer_service.normalize_to_str_or_none(new_value)

            if exchange_property__property_name == "phone_numbers":
                old_phone = next(
                    (phone.phone_number for phone in old_value_from_exchange if phone.label == 'MobilePhone'),
                    None
                )
                force_ignore = self.sanitazer_service.contains_phone(old_phone, val.get("new_value"))

            old_value_from_exchange_sanitized_compare = self.sanitazer_service.normalize_to_str_or_none(old_value_from_exchange, output_format="%Y-%m-%d")
            new_value_sanitized_compare = self.sanitazer_service.normalize_to_str_or_none(new_value, output_format="%Y-%m-%d")


            if str(old_value_from_exchange_sanitized_compare) != str(new_value_sanitized_compare) and new_value_sanitized_compare is not None and force_ignore == False:

                try:
                    if val.get("exchange_property__property_type") == Contacts_Prop.TypeChoices.SYSTEM_TIME:
                        new_value_sanitized_for_save_to_exchange = self.sanitazer_service.datetime_str_to_ewsdatetime(new_value_sanitized)
                    elif val.get("exchange_property__property_type") == Contacts_Prop.TypeChoices.DOUBLE:
                        new_value_sanitized_for_save_to_exchange = Decimal(new_value_sanitized)
                    elif val.get("exchange_property__property_type") == Contacts_Prop.TypeChoices.STRING:
                        new_value_sanitized_for_save_to_exchange = str(new_value_sanitized)
                    else:
                        new_value_sanitized_for_save_to_exchange = new_value_sanitized

                    if not self.get_changes_without_saving:
                        # contact_item.phone_numbers.clear()
                        setattr(contact_item, exchange_property__property_name, new_value_sanitized_for_save_to_exchange)
                        contact_item.save(update_fields=[exchange_property__property_name])
                        Contacts_Prop_Logs(
                            email=email,
                            body=
                            {
                                exchange_property__property_name: {
                                    "old__": str(old_value_from_exchange_sanitized),
                                    "new__": str(new_value_sanitized),
                                }
                            },
                            request_to_exchange = request_to_exchange,
                            status_code=Contacts_Prop_Logs.StatusCode.SAVE,
                        ).save()
                    self.body[exchange_property__property_name] = {
                        "old__": str(old_value_from_exchange_sanitized),
                        "new__": str(new_value_sanitized),
                        "status": Contacts_Prop_Logs.StatusCode.SAVE.label,
                    }
                    status_return_arr.append(Contacts_Prop_Logs.StatusCode.SAVE)
                except Exception as e:
                    if not self.get_changes_without_saving:
                        Contacts_Prop_Logs(
                            email=email,
                            body=
                            {
                                exchange_property__property_name: str(e)
                            },
                            critical={"traceback": traceback.format_exc()},
                            request_to_exchange=request_to_exchange,
                            status_code=Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED,
                        ).save()
                    self.body[exchange_property__property_name] = {
                        "error": str(e),
                        "status": Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED.label,
                    }
                    status_return_arr.append(Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED)
            else:
                if not self.get_changes_without_saving:
                    Contacts_Prop_Logs(
                        email=email,
                        body=
                        {
                            exchange_property__property_name: {
                                "old__": str(old_value_from_exchange_sanitized),
                                "new__": str(new_value_sanitized),
                            }
                        },
                        request_to_exchange=request_to_exchange,
                        status_code=Contacts_Prop_Logs.StatusCode.IGNORE,
                    ).save()
                # self.body[exchange_property__property_name] = {
                #     "old__": str(old_value_from_exchange_sanitized),
                #     "new__": str(new_value_sanitized),
                #     "status": Contacts_Prop_Logs.StatusCode.IGNORE.label,
                # }
                status_return_arr.append(Contacts_Prop_Logs.StatusCode.IGNORE)
        return status_return_arr

    @staticmethod
    def fetch_request_to_exchange_by_status_and_set_not_found():
        request_to_exchange_db = Request_To_Exchange.objects.filter(status_code__in=[0])
        for request_to_exchange_i in request_to_exchange_db:
            ExchangeRequestService.request_to_exchange_update_statuses_to_user_not_found(request_to_exchange_i.id)

    @staticmethod
    # @background(schedule=5)
    def request_to_exchange_update_statuses_to_user_not_found(request_to_exchange_id):
        request_to_exchange_db = Request_To_Exchange.objects.get(id=request_to_exchange_id)

        ExchangeRequestService.request_to_exchange_find_and_set_status_user_not_found(request_to_exchange_db)

        print(f"Request {request_to_exchange_db.id} done.")
"""
