from dbfightfire.models import GHL_Custom_Fields, Contacts_EWS, Contacts_EWS_to_GHL_Logs
from dbfightfire.services.ContactsService import ContactsService
from dbfightfire.services.GohighlevelAPIService import GohighlevelAPIService

class GohighlevelService:
    def __init__(self):
        self.gohighlevel_api_service = GohighlevelAPIService()
        self.contacts_service = ContactsService()
        self.ghl_custom_fields = None

    def load_custom_fields(self):
        if self.ghl_custom_fields is None:
            self.ghl_custom_fields = list(
                GHL_Custom_Fields.objects.all().values('ghl_id', 'ghl_name', 'aws_property_name', 'main_field', 'date_time_format')
            )

    # update GHL_Custom_Fields in db from Gohighlevel
    def update_custom_fields_in_db(self):
        custom_fields_arr = self.gohighlevel_api_service.get_custom_fields()

        for custom_field in custom_fields_arr['customFields']:
            obj, created = GHL_Custom_Fields.objects.get_or_create(
                ghl_id = custom_field['id'],
                ghl_name = custom_field['name'],
            )

            obj.ghl_id = custom_field['id']
            obj.ghl_name = custom_field['name']
            obj.ghl_fieldKey = custom_field['fieldKey']
            obj.ghl_placeholder = custom_field['placeholder']
            obj.ghl_dataType = custom_field['dataType']
            obj.ghl_position = custom_field['position']
            obj.save()
        self.load_custom_fields()

    # select fields with the status “in progress” and send them to GohighlevelAPI.
    def get_in_progress_fields_from_contacts_ews_and_update_gohighlevel_db(self):
        self.load_custom_fields()
        contacts_in_progress = Contacts_EWS.objects.filter(status_code=Contacts_EWS.StatusCode.IN_PROGRESS)
        # data = data.values('email', 'changed_properties')

        for contacts_ews_i in contacts_in_progress:
            changed_properties_mem = contacts_ews_i.changed_properties
            success, main_fields, custom_fields = self.get_new_data_for_gohighlevel_update_contacts_fields(contacts_ews_i)
            if not success:
                continue
            del success

            # Send data and receive a response to verify and generate logs
            contact_id = self.gohighlevel_api_service.get_contact_id_from_email(contacts_ews_i.email)
            error, res = self.gohighlevel_api_service.update_contacts_fields(contact_id, main_fields=main_fields, custom_fields=custom_fields)

            # Update Contacts_EWS
            if error:
                contacts_ews_i.status_code = Contacts_EWS.StatusCode.ERROR
            else:
                contacts_ews_i.changed_properties = {}
                contacts_ews_i.status_code = Contacts_EWS.StatusCode.COMPLETED
            contacts_ews_i.save()

            # Contacts_EWS_to_GHL_Logs save
            Contacts_EWS_to_GHL_Logs.objects.create(
                contacts_ews_id=contacts_ews_i.id,
                changed_properties=changed_properties_mem,
                status_code=contacts_ews_i.status_code,
                body=res
            )

    def get_new_data_for_gohighlevel_update_contacts_fields(self, contacts_ews):
        main_fields = {}
        custom_fields = {}
        error = None
        for name, value in contacts_ews.changed_properties.items():
            ghl_custom_fields_i = next((item for item in self.ghl_custom_fields if item['aws_property_name'] == name), None)

            if ghl_custom_fields_i:
                sanitized_value = self.contacts_service.sanitize_value(value, ghl_custom_fields_i['date_time_format'])
                if ghl_custom_fields_i['main_field'] is True:
                    main_fields[ghl_custom_fields_i['ghl_name']] = sanitized_value
                else:
                    custom_fields[ghl_custom_fields_i['ghl_id']] = sanitized_value
            else:
                error = f"Custom field for {name} does not exist."
                Contacts_EWS_to_GHL_Logs.objects.create(
                    contacts_ews_id=contacts_ews.id,
                    changed_properties=contacts_ews.changed_properties,
                    status_code=Contacts_EWS.StatusCode.ERROR,
                    body={},
                    errors={'error': error}
                )
        if error:
            return False, {}, {}

        return True, main_fields, custom_fields
