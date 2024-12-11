import traceback

from datetime import datetime
from privser.models import Privser_Custom_Fields, Exchange_Contacts_To_Privser_Logs
from exchange.models import Exchange_Contacts
from exchange.services.ContactsService import ContactsService
from privser.services.PrivserAPIService import PrivserAPIService

class PrivserService:
    def __init__(self):
        self.privser_api_service = PrivserAPIService()
        self.contacts_service = ContactsService()
        self.privser_custom_fields = None

    def load_custom_fields(self):
        if self.privser_custom_fields is None:
            self.privser_custom_fields = list(
                Privser_Custom_Fields.objects.all().values('privser_id', 'privser_name', 'exchange_property_name', 'main_field', 'date_time_format')
            )

    # update Privser_Custom_Fields in db from Privser
    def update_custom_fields_in_db(self):
        custom_fields_arr = self.privser_api_service.get_custom_fields()

        for custom_field in custom_fields_arr['customFields']:
            obj, created = Privser_Custom_Fields.objects.get_or_create(
                privser_id = custom_field['id'],
                privser_name = custom_field['name'],
            )

            obj.privser_id = custom_field['id']
            obj.privser_name = custom_field['name']
            obj.privser_fieldKey = custom_field['fieldKey']
            obj.privser_placeholder = custom_field['placeholder']
            obj.privser_dataType = custom_field['dataType']
            obj.privser_position = custom_field['position']
            obj.save()
        self.load_custom_fields()

    def get_contacts_in_progres(self):
        return Exchange_Contacts.objects.filter(status_code=Exchange_Contacts.StatusCode.IN_PROGRESS)

    # select fields with the status “in progress” and send them to PrivserAPI.
    def get_in_progress_fields_from_exchange_contacts_and_update_privser_db(self, contacts_in_progres):
        self.load_custom_fields()
        # data = data.values('email', 'changed_properties')

        for exchange_contacts_i in contacts_in_progres:
            changed_properties_mem = exchange_contacts_i.changed_properties
            success, main_fields, custom_fields = self.get_new_data_for_privser_update_contacts_fields(exchange_contacts_i)
            if not success:
                continue
            del success

            try:
                # Send data and receive a response to verify and generate logs
                contact_id = self.privser_api_service.get_contact_id_from_email(exchange_contacts_i.email)
            except Exception as e:
                # Exchange_Contacts_To_Privser_Logs save
                Exchange_Contacts_To_Privser_Logs.objects.create(
                    exchange_contacts_id=exchange_contacts_i.id,
                    changed_properties=changed_properties_mem,
                    status_code=Exchange_Contacts_To_Privser_Logs.StatusCode.ERROR,
                    errors={'error': f'{e} + {traceback.format_exc()}'},
                    response_privser={}
                )
                return {'status': 'error', 'error': f'{e} + {traceback.format_exc()}'}

            status, response_privser, errors = self.privser_api_service.update_contacts_fields(contact_id, main_fields=main_fields, custom_fields=custom_fields)

            if status == Exchange_Contacts_To_Privser_Logs.StatusCode.ERROR:
                exchange_contacts_i.status_code = Exchange_Contacts.StatusCode.ERROR
            else:
                exchange_contacts_i.changed_properties = {}
                exchange_contacts_i.status_code = Exchange_Contacts.StatusCode.COMPLETED
            exchange_contacts_i.save()

            # Exchange_Contacts_To_Privser_Logs save
            Exchange_Contacts_To_Privser_Logs.objects.create(
                exchange_contacts_id=exchange_contacts_i.id,
                changed_properties=changed_properties_mem,
                status_code=status,
                errors=errors,
                response_privser = response_privser
            )

    def get_new_data_for_privser_update_contacts_fields(self, exchange_contacts):
        main_fields = {}
        custom_fields = {}
        errors = None
        for name, value in exchange_contacts.changed_properties.items():
            privser_custom_fields_i = next((item for item in self.privser_custom_fields if item['exchange_property_name'] == name), None)

            if privser_custom_fields_i:
                sanitized_value = self.contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(value)
                if privser_custom_fields_i['date_time_format'] and sanitized_value:
                    sanitized_value = datetime.strptime(sanitized_value, '%Y-%m-%d %H:%M:%S')
                    sanitized_value = sanitized_value.strftime(privser_custom_fields_i['date_time_format'])

                if privser_custom_fields_i['main_field'] is True:
                    main_fields[privser_custom_fields_i['privser_name']] = sanitized_value
                else:
                    custom_fields[privser_custom_fields_i['privser_id']] = sanitized_value
            else:
                errors = f"Custom field for {name} does not exist."
                Exchange_Contacts_To_Privser_Logs.objects.create(
                    exchange_contacts_id=exchange_contacts.id,
                    changed_properties=exchange_contacts.changed_properties,
                    status_code=Exchange_Contacts_To_Privser_Logs.StatusCode.ERROR,
                    errors={'errors': errors}
                )
        if errors:
            return False, {}, {}

        return True, main_fields, custom_fields
