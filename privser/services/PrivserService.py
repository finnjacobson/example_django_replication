import traceback

from datetime import datetime
from privser.models import Custom_Fields, Contacts_To_Privser_Logs
from exchange.models import Contacts
from exchange.services.ContactsService import ContactsService
from privser.services.PrivserAPIService import PrivserAPIService

class PrivserService:
    def __init__(self):
        self.privser_api_service = PrivserAPIService()
        self.contacts_service = ContactsService()
        self.custom_fields = None

    def load_custom_fields(self):
        if self.custom_fields is None:
            self.custom_fields = list(
                Custom_Fields.objects.all().values("privser_id", "privser_name", "exchange_property_name", "main_field", "date_time_format")
            )

    # update Custom_Fields in db from Privser
    def update_custom_fields_in_db(self):
        custom_fields_arr = self.privser_api_service.get_custom_fields()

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
        self.load_custom_fields()

    def get_contacts_in_progres(self):
        return Contacts.objects.filter(status_code=Contacts.StatusCode.IN_PROGRESS)

    # select fields with the status “in progress” and send them to PrivserAPI.
    def get_in_progress_fields_from_contacts_and_update_privser_db(self, contacts_in_progres):
        self.load_custom_fields()
        # data = data.values("email", "changed_properties")

        for contacts_i in contacts_in_progres:
            changed_properties_mem = contacts_i.changed_properties
            success, main_fields, custom_fields = self.get_new_data_for_privser_update_contacts_fields(contacts_i)
            if not success:
                continue
            del success

            try:
                # Send data and receive a response to verify and generate logs
                contact_id = self.privser_api_service.get_contact_id_from_email(contacts_i.email)
            except Exception as e:
                # Contacts_To_Privser_Logs save
                Contacts_To_Privser_Logs.objects.create(
                    contacts_id=contacts_i.id,
                    changed_properties=changed_properties_mem,
                    status_code=Contacts_To_Privser_Logs.StatusCode.EMAIL_ERRORS,
                    errors={"error": f"{e} + {traceback.format_exc()}"},
                    response_privser={}
                )
                return {"status": "error", "error": f"{e} + {traceback.format_exc()}"}

            status, response_privser, errors = self.privser_api_service.update_contacts_fields(contact_id, main_fields=main_fields, custom_fields=custom_fields)

            if status == Contacts_To_Privser_Logs.StatusCode.COMPLETED:
                contacts_i.changed_properties = {}
                contacts_i.status_code = Contacts.StatusCode.COMPLETED
            else:
                contacts_i.status_code = Contacts.StatusCode.ERROR
            contacts_i.save()

            # Contacts_To_Privser_Logs save
            Contacts_To_Privser_Logs.objects.create(
                contacts_id=contacts_i.id,
                changed_properties=changed_properties_mem,
                status_code=status,
                errors=errors,
                response_privser = response_privser
            )

    def get_new_data_for_privser_update_contacts_fields(self, contacts):
        main_fields = {}
        custom_fields = {}
        errors = None
        for name, value in contacts.changed_properties.items():
            custom_fields_i = next((item for item in self.custom_fields if item["exchange_property_name"] == name), None)

            if custom_fields_i:
                sanitized_value = self.contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(value)
                if custom_fields_i["date_time_format"] and sanitized_value:
                    sanitized_value = datetime.strptime(sanitized_value, "%Y-%m-%d %H:%M:%S")
                    sanitized_value = sanitized_value.strftime(custom_fields_i["date_time_format"])

                if custom_fields_i["main_field"] is True:
                    main_fields[custom_fields_i["privser_name"]] = sanitized_value
                else:
                    custom_fields[custom_fields_i["privser_id"]] = sanitized_value
            else:
                errors = f"Custom field for '{name}' does not exist."
                Contacts_To_Privser_Logs.objects.create(
                    contacts_id=contacts.id,
                    changed_properties=contacts.changed_properties,
                    status_code=Contacts_To_Privser_Logs.StatusCode.ERROR,
                    errors={"errors": errors}
                )
        if errors:
            return False, {}, {}

        return True, main_fields, custom_fields
