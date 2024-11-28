from dbfightfire.models import GHL_Custom_Fields, Contacts_EWS, Contacts_EWS_to_GHL_Logs
from dbfightfire.services.ContactsService import ContactsService
from dbfightfire.services.GohighlevelAPIService import GohighlevelAPIService

class GohighlevelService:

    # update GHL_Custom_Fields in db from Gohighlevel
    def update_custom_fields_in_db(self):
        gohighlevel_api_service = GohighlevelAPIService()
        custom_fields_arr = gohighlevel_api_service.get_custom_fields()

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

    # select fields with the status “in progress” and send them to GohighlevelAPI.
    def get_in_progress_fields_from_contacts_ews_and_update_gohighlevel_db(self):
        contacts_service = ContactsService()
        contacts_in_progress = Contacts_EWS.objects.filter(status_code=Contacts_EWS.StatusCode.IN_PROGRESS)
        # data = data.values('email', 'changed_properties')

        ghl_custom_fields = GHL_Custom_Fields.objects.all().values('ghl_id', 'ghl_name', 'aws_property_name')
        # print(ghl_custom_fields)
        # exit()

        gohighlevel_api_service = GohighlevelAPIService()
        for contacts_ews_i in contacts_in_progress:
            changed_properties = contacts_ews_i.changed_properties
            contact_id = gohighlevel_api_service.get_contact_id_from_email(contacts_ews_i.email)

            new_data = {}
            for name, value in changed_properties.items():
                try:
                    custom_field = ghl_custom_fields.get(aws_property_name=name)
                    value = contacts_service.sanitize_value(value)
                    new_data[custom_field['ghl_id']] = value
                except GHL_Custom_Fields.DoesNotExist:
                    print(f"Custom field for {name} does not exist.")
                    continue
                except GHL_Custom_Fields.MultipleObjectsReturned:
                    print(f"Multiple custom fields found for {name}.")
                    continue

            # Send data and receive a response to verify and generate logs
            res = gohighlevel_api_service.update_custom_fields(contact_id, new_data)
            changed_properties_mem = contacts_ews_i.changed_properties
            if res['success']:
                status_code_new = Contacts_EWS.StatusCode.COMPLETED
                contacts_ews_i.changed_properties = {}
                contacts_ews_i.status_code = status_code_new
            else:
                status_code_new = Contacts_EWS.StatusCode.CANCELED
                contacts_ews_i.status_code = status_code_new

            contacts_ews_i.save()

            #Contacts_EWS_to_GHL_Logs save
            Contacts_EWS_to_GHL_Logs.objects.create(
                contacts_ews_id=contacts_ews_i.id,
                changed_properties=changed_properties_mem,
                status_code=status_code_new,
                body=res
            )
