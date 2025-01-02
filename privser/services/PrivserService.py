import traceback

from datetime import datetime

from core.services.SanitazerService import SanitazerService
from privser.models import Custom_Fields, Request_To_Privser
from exchange.models import Contacts
from privser.services.PrivserAPIService import PrivserAPIService

class PrivserService:
    key_mapping = {
        "contactName": "contact_name",
        "firstName": "first_name",
        "lastName": "last_name",
        "dateOfBirth": "date_of_birth",
    }
    inverted_key_mapping = {value: key for key, value in key_mapping.items()}

    privser_api_service = PrivserAPIService()
    sanitazer_service = SanitazerService()

    def get_custom_fields_from_db(self):
        return Custom_Fields.objects.select_related("exchange_property").values(
            "privser_id",
            "privser_name",
            "exchange_property__property_name",
            "main_field",
            "date_time_format",
            "exchange_property__visibility",
        )

    # update Custom_Fields in db from Privser
    def update_custom_fields_in_db(self):
        custom_fields_arr = PrivserService.privser_api_service.get_custom_fields()

        for custom_field in custom_fields_arr["customFields"]:
            obj, created = Custom_Fields.objects.get_or_create(
                privser_id = custom_field["id"],
                privser_name = custom_field["name"],
            )

            obj.privser_id = custom_field["id"]
            obj.privser_name = custom_field["name"]
            obj.privser_fieldKey = custom_field["fieldKey"]
            obj.privser_placeholder = custom_field["placeholder"]
            obj.privser_dataType = custom_field["dataType"]
            obj.privser_position = custom_field["position"]
            obj.save()

    def get_contacts_in_progres(self):
        return Contacts.objects.filter(status_code=Contacts.StatusCode.IN_PROGRESS)

    def get_in_progress_fields_from_contacts_and_update_privser_db(self, contacts_in_progres):
        for contacts_i in contacts_in_progres:
            request_to_privser = self.create_request_to_privser_from_contact(contacts_i)
            self.handle_request_to_privser(request_to_privser)


    def create_request_to_privser_from_contact(self, contact):
        request_to_privser = Request_To_Privser.objects.create(
            contacts=contact,
            changed_properties=contact.changed_properties,
            status_code=Request_To_Privser.StatusCode.IN_PROGRESS,
            errors=None
        )

        contact.changed_properties = {}
        contact.status_code = Contacts.StatusCode.COMPLETED
        contact.save()

        return request_to_privser

    def handle_request_to_privser(self, request_to_privser):
        status = None
        response_privser = None
        errors = None

        main_fields_privser, custom_fields_privser, errors = self.get_new_data_for_privser_update_contacts_fields(request_to_privser)

        if errors:
            request_to_privser.errors = errors
            request_to_privser.status_code = Request_To_Privser.StatusCode.ERROR
            request_to_privser.save()

        if errors:
            return request_to_privser.status_code, response_privser, request_to_privser.errors

        try:
            contact_id = PrivserService.privser_api_service.get_contact_id_from_email(request_to_privser.contacts.email)
        except Exception as e:
            request_to_privser.errors = {"error": f"{e} + {traceback.format_exc()}"}
            request_to_privser.status_code = Request_To_Privser.StatusCode.EMAIL_ERRORS
            request_to_privser.save()
            return request_to_privser.status_code, response_privser, request_to_privser.errors

        status, response_privser, errors = PrivserService.privser_api_service.update_contacts_fields(contact_id, main_fields=main_fields_privser, custom_fields=custom_fields_privser)

        # if status == Request_To_Privser.StatusCode.COMPLETED:
        #     request_to_privser.contacts.changed_properties = {}
        #     request_to_privser.contacts.status_code = Contacts.StatusCode.COMPLETED
        # else:
        #     request_to_privser.contacts.status_code = Contacts.StatusCode.ERROR
        # request_to_privser.contacts.save()

        request_to_privser.errors = errors
        request_to_privser.status_code = status
        request_to_privser.response_privser = response_privser
        request_to_privser.save()

        return request_to_privser.status_code, response_privser, request_to_privser.errors

    def get_new_data_for_privser_update_contacts_fields(self, request_to_privser):
        custom_fields_from_db = self.get_custom_fields_from_db()
        main_fields_privser = {}
        custom_fields_privser = {}
        errors = []

        for property_name, property_value in request_to_privser.changed_properties.items():
            match = next(
                (field for field in custom_fields_from_db
                 if field.get("exchange_property__property_name") == property_name),
                None
            )

            if match:
                sanitized_value = PrivserService.sanitazer_service.normalize_to_str_or_none(property_value)
                if sanitized_value is not None:
                    if match.get("date_time_format") and sanitized_value:
                        sanitized_value = datetime.strptime(sanitized_value, "%Y-%m-%d %H:%M:%S")
                        sanitized_value = sanitized_value.strftime(match.get("date_time_format"))

                    if match.get("main_field") is True:
                        main_fields_privser[match.get("privser_name")] = sanitized_value
                    else:
                        custom_fields_privser[match.get("privser_id")] = sanitized_value
            else:
                errors.append(f"Custom privser field '{property_name}' does not exist.")

        if "contactName" in main_fields_privser:
            main_fields_privser.pop("contactName", None) #just delete as unnecessary
        if "first_name" in main_fields_privser:
            main_fields_privser["firstName"] = main_fields_privser.pop("first_name")
        if "last_name" in main_fields_privser:
            main_fields_privser["lastName"] = main_fields_privser.pop("last_name")
        if "date_of_birth" in main_fields_privser:
            main_fields_privser["dateOfBirth"] = main_fields_privser.pop("date_of_birth")

        return main_fields_privser, custom_fields_privser, errors


    @staticmethod
    def get_all_fields_from_contact(contact):
        fields_arr = {}
        # contact = contact.get("contacts")[0]

        timestamp_in_seconds = contact.get("lastActivity", 946684800000) / 1000
        last_activity_date = datetime.fromtimestamp(timestamp_in_seconds).astimezone()

        fields_arr["id"] = contact.pop("id")
        fields_arr["email"] = contact.pop("email")
        fields_arr["last_activity_date"] = last_activity_date
        fields_arr["date_updated"] = contact.get("dateUpdated")
        contact.pop("contactName") #just delete as unnecessary

        custom_field = contact.pop("customField")

        for key, value in contact.items():
            fields_arr[key] = value

        for item_cf in custom_field:
            fields_arr[item_cf.get("id")] = item_cf.get("value")

        return fields_arr

    @staticmethod
    def update_keys_by_mapping(data):
        updated_dict = {}
        for key, value in data.items():
            new_key = PrivserService.key_mapping.get(key, key)
            updated_dict[new_key] = value
        return updated_dict

    @staticmethod
    def update_keys_by_mapping_inverted(data):
        updated_dict = {}
        for key, value in data.items():
            new_key = PrivserService.inverted_key_mapping.get(key, key)
            updated_dict[new_key] = value
        return updated_dict

