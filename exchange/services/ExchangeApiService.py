from operator import attrgetter

from exchangelib import HTMLBody
from exchangelib.indexed_properties import PhoneNumber, EmailAddress
from core.services.SanitazerService import SanitazerService
from exchange.services.ExchangeService import ExchangeService


class ExchangeApiService(ExchangeService):
    @staticmethod
    def update_exc_contact_by_id_with_data(contact_exc_id: str, data, ignore_diff_properties: bool = False):
        if not isinstance(data, dict):
            return

        property_name_list = list(data.keys())
        ExchangeService.contact_register_and_get_all_properties(property_name_list=property_name_list)

        contact_exc, _ = ExchangeService.find_user_by_email_or_id(contact_exc_id=contact_exc_id)
        ExchangeApiService.__update_exc_contact(contact_item=contact_exc, data=data)

        ExchangeService.contact_deregister_properties(property_name_list)

    @staticmethod
    def update_exc_contact_by_email_with_data(email_exc: str, data):
        """
        Только метод для тествов. В коде пользуем ТОЛЬКО ПО ID
        :param email_exc:
        :param data:
        :return:
        """
        if not isinstance(data, dict):
            return

        property_name_list = list(data.keys())
        ExchangeService.contact_register_and_get_all_properties(property_name_list=property_name_list)

        contact_exc, _ = ExchangeService.find_user_by_email_or_id(contact_exc_email=email_exc)
        ExchangeApiService.__update_exc_contact(contact_item=contact_exc, data=data)

        print("contact_exc", contact_exc)
        print("contact_exc_id", contact_exc.id)
        print("data", data)
        print("property_name_list", property_name_list)
        ExchangeService.contact_deregister_properties(property_name_list)

    @staticmethod
    def __update_exc_contact(contact_item, data):
        from exchange.models import Contacts_Prop
        for property_name, new_property_value in data.items():
            contacts_prop_obj = Contacts_Prop.objects.get(property_name=property_name)

            if property_name == "MobilePhone":
                property_name = "phone_numbers"
                old_value_from_exchange = getattr(contact_item, property_name, None) or []
                old_value_exclude_current_phone = [phone for phone in old_value_from_exchange if phone.label != "MobilePhone"]
                if new_property_value:
                    new_property_value = [
                        PhoneNumber(label="MobilePhone", phone_number=new_property_value),
                    ]
                    new_property_value = old_value_exclude_current_phone + new_property_value
                    new_property_value.sort(key=attrgetter('label'))
                else:
                    new_property_value = old_value_exclude_current_phone
                    new_property_value.sort(key=attrgetter('label'))

            elif property_name == "Email":
                property_name = "email_addresses"
                old_value_from_exchange = getattr(contact_item, property_name, None) or []
                old_value_exclude_current_email = [email for email in old_value_from_exchange if email.label != "EmailAddress1"]
                if new_property_value:
                    new_property_value = [
                        EmailAddress(label="EmailAddress1", email=new_property_value),
                    ]
                    new_property_value = old_value_exclude_current_email + new_property_value
                    new_property_value.sort(key=attrgetter('label'))
                else:
                    new_property_value = old_value_exclude_current_email
                    new_property_value.sort(key=attrgetter('label'))

            elif property_name == "text_body":
                property_name = "body"
                new_property_value = HTMLBody(f"<html><body><pre>{new_property_value}</pre></body></html>")

            # Если в названии поля есть phone, то редактируем значение
            # if "phone" in property_name:
            #     old_value_from_exchange = SanitazerService.format_phone_sanitize_to_str(old_value_from_exchange)
            #     new_property_value = SanitazerService.format_phone_sanitize_to_str(new_property_value)

            new_property_value = SanitazerService.normalize_to_str_by_property_type_for_exchange(
                value=new_property_value,
                property_type=contacts_prop_obj.property_type
            )

            try:
                setattr(contact_item, property_name, new_property_value)
                if property_name != "body":
                    contact_item.save(update_fields=[property_name])
            except Exception as e:
                import logging
                logger = logging.getLogger("my_log")
                logger.error(
                    "\n================ ERROR __update_exc_contact\n"
                    f"User_exc    : {contact_item.file_as}\n"
                    f"model_field   : {property_name}\n"
                    f"value         : {new_property_value}\n"
                    f"error         : {str(e)}\n"
                )
