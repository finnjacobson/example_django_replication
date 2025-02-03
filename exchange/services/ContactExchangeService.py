from django.db import transaction, IntegrityError

from exchange.models import Contacts as ContactsExchange, Contacts_Parameters, Contacts_Prop


class ContactService:
    _relations_fields_list = [
        "MSPA Number",
    ]
    contact_exchange_obj = None
    _new_params, _updated_params= [], []
    _prop_obj_by_property_name_dict = {}

    def update_or_create_contact(
            self,
            contact_id,
            email,
            last_modified_time,
            last_modified_name,
            status_code=ContactsExchange.StatusCode.NEW,
            contact_parameters=None
    ):
        if contact_parameters is None:
            contact_parameters = {}
        elif not isinstance(contact_parameters, dict):
            raise ValueError("contact_parameters must be a dictionary")

        max_attempts = 4
        attempt = 0
        while attempt < max_attempts:
            try:
                self.contact_exchange_obj, created = ContactsExchange.objects.update_or_create(
                    contact_id=contact_id,
                    email=email,
                    defaults={
                        "last_modified_time": last_modified_time,
                        "last_modified_name": last_modified_name,
                        "status_code": status_code,
                        "test": 0,
                    }
                )
                break
            except IntegrityError as e:
                if "Duplicate entry" in str(e):
                    attempt += 1
                    email = email + f"_duplicate_{attempt}"
                else:
                    raise
        else:
            raise


        # print("contact_parameters", contact_parameters)
        relations_fields, parameters_fields = self.extract_relations_and_parameters_fields(contact_parameters)

        # print("relations_fields", relations_fields)
        # print("parameters_fields", parameters_fields)
        self._set_prop_obj_by_property_name_dict(contact_parameters)



        if relations_fields:
            self._update_or_create_contact_relations(relations_fields)
        if parameters_fields:
            self._update_or_create_contact_parameters(parameters_fields)

        return self.contact_exchange_obj, created


    def _update_or_create_contact_relations(self, relations_fields=None):
        return

    def _update_or_create_contact_parameters(self, parameters_fields=None):
        new_params = []
        existing_params = []

        prop_objs = [self._prop_obj_by_property_name_dict.get(key) for key in parameters_fields.keys() if key in self._prop_obj_by_property_name_dict]

        existing_objs = Contacts_Parameters.objects.filter(
            contacts_parameters__in=prop_objs,
            contacts=self.contact_exchange_obj
        ).select_related("contacts_parameters")
        existing_objs_dict = {obj.contacts_parameters.id: obj for obj in existing_objs}

        for key, value in parameters_fields.items():
            prop_obj = self._prop_obj_by_property_name_dict.get(key)
            if prop_obj:
                obj = existing_objs_dict.get(prop_obj.id)
                if obj:
                    if obj.value != value:
                        obj.value = value
                        existing_params.append(obj)
                else:
                    new_params.append(Contacts_Parameters(
                        contacts_parameters=prop_obj,
                        contacts=self.contact_exchange_obj,
                        value=value
                    ))

        with transaction.atomic():
            Contacts_Parameters.objects.bulk_create(new_params)
            Contacts_Parameters.objects.bulk_update(existing_params, ["value", "updated_at"])

        self._new_params = new_params
        self._updated_params = existing_params

    # def _update_or_create_contact_parameters(self, parameters_fields=None):
    #     for key, value in parameters_fields.items():
    #         prop_obj = self._prop_obj_by_property_name_dict.get(key)
    #         if prop_obj:
    #
    #             contacts_parameters_obj, created = Contacts_Parameters.objects.get_or_create(
    #                 contacts_parameters=prop_obj,
    #                 contacts=self.contact_exchange_obj,
    #                 defaults={
    #                     "value": value,
    #                 }
    #             )

    def extract_relations_and_parameters_fields(self, contact_parameters):
        relations_fields = {}
        parameters_fields = {}
        for key, value in contact_parameters.items():
            if key in self._relations_fields_list:
                relations_fields[key] = value
            else:
                parameters_fields[key] = value
        return relations_fields, parameters_fields

    def _set_prop_obj_by_property_name_dict(self, contact_parameters):
        parameters_keys_list = list(contact_parameters.keys())
        contacts_prop_obj = Contacts_Prop.objects.filter(visibility=True, property_name__in=parameters_keys_list)
        self._prop_obj_by_property_name_dict = {obj.property_name: obj for obj in contacts_prop_obj}

    def get_new_parameters_obj(self):
        return self._new_params

    def get_updated_parameters_obj(self):
        return self._updated_params

    def ssssssssss(self, contact_exchange_obj, prop_obj):
        property_name_str = prop_obj.property_name
        if property_name_str == "MobilePhone":
            new_value = getattr(contact_exchange_obj, "phone_numbers", None)
            if new_value:
                new_value = next(
                    (phone.phone_number for phone in new_value if phone.label == 'MobilePhone'),
                    None
                )
            else:
                new_value = None

        elif property_name_str == "Email":
            new_value = getattr(contact_exchange_obj, "email_addresses", None)
            if new_value:
                new_value = next(
                    (email.email for email in new_value if email.label == 'EmailAddress1'),
                    None
                )
            else:
                new_value = None

        else:
            new_value = getattr(contact_exchange_obj, property_name_str, None)


        return new_value
