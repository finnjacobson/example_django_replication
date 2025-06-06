from company.models import Employees
from privser.models import Custom_Fields, Request_To_Privser


class PrivserService:
    key_mapping = {
        "contactName": "contact_name",
        "firstName": "first_name",
        "lastName": "last_name",
        "dateOfBirth": "date_of_birth",
    }
    inverted_key_mapping = {value: key for key, value in key_mapping.items()}

    def get_custom_fields_from_db(self):
        return Custom_Fields.objects.select_related("exchange_property").values(
            "privser_id",
            "privser_name",
            "exchange_property__property_name",
            "main_field",
            # "date_time_format",
            "exchange_property__visibility",
        )

    # update Custom_Fields in db from Privser
    def update_custom_fields_in_db(self):
        from privser.services.PrivserAPI2Service import PrivserAPI2Service
        custom_fields_dict = PrivserAPI2Service().get_custom_fields()

        for custom_field in custom_fields_dict.get("customFields"):
            obj, created = Custom_Fields.objects.get_or_create(
                privser_id=custom_field.get("id"),
                # privser_name=custom_field.get("name"),
            )

            # obj.privser_id = custom_field.get("id")
            obj.privser_name = custom_field.get("name")
            obj.privser_fieldKey = custom_field.get("fieldKey")
            obj.privser_placeholder = custom_field.get("placeholder")
            obj.privser_dataType = custom_field.get("dataType")
            obj.save()

    def get_contacts_in_progres(self):
        return Employees.objects.filter(status_code=Employees.StatusCode.IN_PROGRESS)

    "Not used anywhere yet"
    # def get_in_progress_fields_from_contacts_and_update_privser_db(self, contacts_in_progres):
    #     for contacts_i in contacts_in_progres:
    #         request_to_privser = self.create_request_to_privser_from_contact(contacts_i)
    #         self.handle_request_to_privser(request_to_privser)

    def create_request_to_privser_from_contact(self, contact):
        request_to_privser = Request_To_Privser.objects.create(
            contacts=contact,
            changed_properties=contact.changed_properties,
            status_code=Request_To_Privser.StatusCode.IN_PROGRESS,
            errors=None
        )

        contact.changed_properties = {}
        contact.status_code = Employees.StatusCode.COMPLETED
        contact.save()

        return request_to_privser

    # def handle_request_to_privser(self, request_to_privser):
    #     status = None
    #     response_privser = None
    #     errors = None
    #
    #     main_fields_privser, custom_fields_privser, errors = self.get_new_data_for_privser_update_contacts_fields(request_to_privser)
    #
    #     if errors:
    #         request_to_privser.errors = errors
    #         request_to_privser.status_code = Request_To_Privser.StatusCode.ERROR
    #         request_to_privser.save()
    #
    #     if errors:
    #         return request_to_privser.status_code, response_privser, request_to_privser.errors
    #
    #     try:
    #         contact_id = PrivserService.privser_api_service.get_contact_id_from_email(request_to_privser.contacts.email)
    #     except Exception as e:
    #         request_to_privser.errors = {"error": f"{e} + {traceback.format_exc()}"}
    #         request_to_privser.status_code = Request_To_Privser.StatusCode.EMAIL_ERRORS
    #         request_to_privser.save()
    #         return request_to_privser.status_code, response_privser, request_to_privser.errors
    #
    #     response_privser = PrivserService.privser_api_service.update_contacts_fields(contact_id, main_fields=main_fields_privser,
    #                                                                                  custom_fields=custom_fields_privser)
    #     status, response_privser, errors = PrivserService.process_response_privser(response_privser=response_privser, main_fields=main_fields_privser,
    #                                                                                custom_fields=custom_fields_privser)
    #
    #     # if status == Request_To_Privser.StatusCode.COMPLETED:
    #     #     request_to_privser.contacts.changed_properties = {}
    #     #     request_to_privser.contacts.status_code = Employees.StatusCode.COMPLETED
    #     # else:
    #     #     request_to_privser.contacts.status_code = Employees.StatusCode.ERROR
    #     # request_to_privser.contacts.save()
    #
    #     request_to_privser.errors = errors
    #     request_to_privser.status_code = status
    #     request_to_privser.response_privser = response_privser
    #     request_to_privser.save()
    #
    #     return request_to_privser.status_code, response_privser, request_to_privser.errors

    # @staticmethod
    # def process_response_privser(response_privser, main_fields=None, custom_fields=None):
    #     status = Request_To_Privser.StatusCode.COMPLETED
    #     updated_main_fields = response_privser["contact"]
    #     updated_custom_fields = {field["id"]: field["value"] for field in
    #                              response_privser["contact"]["customField"]}
    #
    #     errors = {}
    #     for field_id, field_value in custom_fields.items():
    #         updated_custom_fields_sanitized = SanitazerService.normalize_to_str_or_none(updated_custom_fields.get(field_id))
    #         field_value_sanitized = SanitazerService.normalize_to_str_or_none(field_value)
    #         if updated_custom_fields_sanitized != field_value_sanitized:
    #             errors[field_id] = {"Requested": field_value_sanitized, "Received": updated_custom_fields_sanitized}
    #             status = Request_To_Privser.StatusCode.ERROR
    #
    #     for field_id, field_value in main_fields.items():
    #         updated_main_fields_sanitized = SanitazerService.normalize_to_str_or_none(updated_main_fields.get(field_id))
    #         field_value_sanitized = SanitazerService.normalize_to_str_or_none(field_value)
    #
    #         error_bool = True
    #         if "phone" in field_id:
    #             updated_main_fields_sanitized = SanitazerService.format_phone_sanitize_to_str(updated_main_fields_sanitized)
    #             field_value_sanitized = SanitazerService.format_phone_sanitize_to_str(field_value_sanitized)
    #             if field_value_sanitized in updated_main_fields_sanitized:
    #                 error_bool = False
    #
    #         if error_bool and str(updated_main_fields_sanitized) != str(field_value_sanitized):
    #             errors[field_id] = {"Requested": field_value_sanitized, "Received": updated_main_fields_sanitized}
    #             status = Request_To_Privser.StatusCode.ERROR
    #
    #     return status, response_privser, errors

    # def get_new_data_for_privser_update_contacts_fields(self, request_to_privser):
    #     custom_fields_from_db = self.get_custom_fields_from_db()
    #     main_fields_privser = {}
    #     custom_fields_privser = {}
    #     errors = []
    #
    #     for property_name, property_value in request_to_privser.changed_properties.items():
    #         match = next(
    #             (field for field in custom_fields_from_db
    #              if field.get("exchange_property__property_name") == property_name),
    #             None
    #         )
    #
    #         if match:
    #             sanitized_value = PrivserService.sanitazer_service.normalize_to_str_or_none(property_value)
    #             if sanitized_value is not None:
    #                 # date_time_format - удалил из таблицы Custom_Fields
    #                 # if match.get("date_time_format") and sanitized_value:
    #                 #     sanitized_value = datetime.strptime(sanitized_value, "%Y-%m-%d %H:%M:%S")
    #                 #     sanitized_value = sanitized_value.strftime(match.get("date_time_format"))
    #
    #                 if match.get("main_field") is True:
    #                     main_fields_privser[match.get("privser_name")] = sanitized_value
    #                 else:
    #                     custom_fields_privser[match.get("privser_id")] = sanitized_value
    #         else:
    #             errors.append(f"Custom privser field '{property_name}' does not exist.")
    #
    #     if "contactName" in main_fields_privser:
    #         main_fields_privser.pop("contactName", None)  # just delete as unnecessary
    #     if "first_name" in main_fields_privser:
    #         main_fields_privser["firstName"] = main_fields_privser.pop("first_name")
    #     if "last_name" in main_fields_privser:
    #         main_fields_privser["lastName"] = main_fields_privser.pop("last_name")
    #     if "date_of_birth" in main_fields_privser:
    #         main_fields_privser["dateOfBirth"] = main_fields_privser.pop("date_of_birth")
    #
    #     return main_fields_privser, custom_fields_privser, errors

    @staticmethod
    def get_all_fields_from_contact_response(contact_response):
        fields_arr = {}
        response = contact_response
        try:
            contact_response = contact_response.get("contact")
            contact_response.pop("contactName", None)  # just delete as unnecessary
            contact_response.pop("emailLowerCase", None)  # just delete as unnecessary
            contact_response.pop("fullNameLowerCase", None)  # just delete as unnecessary
            contact_response.pop("lastNameLowerCase", None)  # just delete as unnecessary
            contact_response.pop("firstNameLowerCase", None)  # just delete as unnecessary
            custom_field = contact_response.pop("customFields")
        except Exception as e:
            print("response", response)
            raise Exception(response) from e

        for key, value in contact_response.items():
            if isinstance(value, str):
                fields_arr[key] = ''.join(c if ord(c) <= 0xFFFF else '?' for c in value)
            else:
                fields_arr[key] = value

        for item_cf in custom_field:
            cf_value = item_cf.get("value")
            if isinstance(cf_value, str):
                fields_arr[item_cf.get("id")] = ''.join(c if ord(c) <= 0xFFFF else '?' for c in cf_value)
            else:
                fields_arr[item_cf.get("id")] = cf_value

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

    @staticmethod
    def all_notes_to_str_from_res(api_response):
        notes = api_response.get("notes", [])
        note_text = ""
        for note in notes:
            body = note.get("body")
            if body:
                note_text += body + "\n"
        return note_text.strip()

    @staticmethod
    def all_notes_to_list_from_res(api_response):
        notes = api_response.get("notes", [])
        note_list = []
        for note in notes:
            body = note.get("body")
            if body:
                note_list.append(body)
        return note_list

    @staticmethod
    def all_notes_ids_from_res(api_response):
        notes = api_response.get("notes", [])
        ids = []
        for note in notes:
            ids.append(note.get("id"))
        return ids