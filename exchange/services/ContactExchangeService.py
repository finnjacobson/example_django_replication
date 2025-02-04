from django.db import transaction, IntegrityError

from exchange.models import Contacts as ContactsExchange, Contacts_Parameters, Contacts_Prop


class ContactService:
    _relations_fields_list = [
        "MSPA Number",
    ]
    contact_exchange_obj = None
    _new_params, _updated_params, _delete_params = {}, {}, {}
    _prop_obj_by_property_name_dict = {}
    _contact_parameters = {}

    @classmethod
    def get_contact(contact_id, email):
        ContactsExchange.objects.get(contact_id=contact_id, email=email)

    def update_or_create_contact(
            self,
            contact_id,
            email,
            last_modified_time,
            last_modified_name,
            status_code=ContactsExchange.StatusCode.NEW,
            # contact_parameters=None
    ):
        # if contact_parameters is None:
        #     contact_parameters = {}
        # elif not isinstance(contact_parameters, dict):
        #     raise ValueError("contact_parameters must be a dictionary")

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

        # relations_fields, parameters_fields = self.extract_relations_and_parameters_fields(contact_parameters)
        # self._set_prop_obj_by_property_name_dict(contact_parameters)
        #
        # if relations_fields:
        #     self._update_or_create_contact_relations(relations_fields)
        # if parameters_fields:
        #     self._update_or_create_contact_parameters(parameters_fields)

        return self.contact_exchange_obj, created

    def set_contact_parameters(self, contacts_prop: Contacts_Prop, value):
        self._contact_parameters[contacts_prop] = value
        return self

    def get_contact_parameters(self):
        return self._contact_parameters

    def _update_or_create_contact_relations(self, relations_fields=None):
        return

    # def _update_or_create_contact_parameters_OLD(self, parameters_fields=None):
    #     new_params = []
    #     existing_params = []
    #     to_delete_params = []
    #
    #     prop_objs = [self._prop_obj_by_property_name_dict.get(key) for key in parameters_fields.keys() if key in self._prop_obj_by_property_name_dict]
    #
    #     existing_objs = Contacts_Parameters.objects.filter(
    #         contacts_parameters__in=prop_objs,
    #         contacts=self.contact_exchange_obj
    #     ).select_related("contacts_parameters")
    #     existing_objs_dict = {obj.contacts_parameters.id: obj for obj in existing_objs}
    #
    #     for key, value in parameters_fields.items():
    #         prop_obj = self._prop_obj_by_property_name_dict.get(key)
    #         if prop_obj:
    #             obj = existing_objs_dict.get(prop_obj.id)
    #             if obj:
    #                 if value in [None, '', []]:
    #                     to_delete_params.append(obj)
    #                 elif obj.value != value:
    #                     obj.value = value
    #                     existing_params.append(obj)
    #             elif value not in [None, '', []]:
    #                 new_params.append(Contacts_Parameters(
    #                     contacts_parameters=prop_obj,
    #                     contacts=self.contact_exchange_obj,
    #                     value=value
    #                 ))
    #
    #     with transaction.atomic():
    #         Contacts_Parameters.objects.bulk_create(new_params)
    #         Contacts_Parameters.objects.bulk_update(existing_params, ["value", "updated_at"])
    #         Contacts_Parameters.objects.filter(id__in=[obj.id for obj in to_delete_params]).delete()
    #
    #     self._new_params = new_params
    #     self._updated_params = existing_params
    #     self._delete_params = to_delete_params

    def do_update_or_create_contact_parameters(self):
        new_params_prop_to_val = {}
        existing_params_prop_to_val = {}
        to_delete_params_prop_to_val = {}
        new_params_obj = []
        existing_params_obj = []
        to_delete_params_obj = []

        contact_parameters = self.get_contact_parameters()
        prop_objs = list(contact_parameters.keys())

        existing_objs = Contacts_Parameters.objects.filter(
            contacts_parameters__in=prop_objs,
            contacts=self.contact_exchange_obj
        ).select_related("contacts_parameters")
        existing_objs_dict = {obj.contacts_parameters: obj for obj in existing_objs}

        for prop_obj, value in contact_parameters.items():
            if prop_obj:
                obj = existing_objs_dict.get(prop_obj)
                if obj:
                    if value in [None, '', []]:
                        to_delete_params_prop_to_val[prop_obj] = None
                        to_delete_params_obj.append(obj)
                    elif obj.value != value:
                        obj.value = value
                        existing_params_prop_to_val[prop_obj] = value
                        existing_params_obj.append(obj)
                elif value not in [None, '', []]:
                    new_params_prop_to_val[prop_obj] = value
                    new_params_obj.append(Contacts_Parameters(
                        contacts_parameters=prop_obj,
                        contacts=self.contact_exchange_obj,
                        value=value
                    ))

        with transaction.atomic():
            Contacts_Parameters.objects.bulk_create(new_params_obj)
            Contacts_Parameters.objects.bulk_update(existing_params_obj, ["value", "updated_at"])
            Contacts_Parameters.objects.filter(id__in=[obj.id for obj in to_delete_params_obj]).delete()

        self._new_params = new_params_prop_to_val
        self._updated_params = existing_params_prop_to_val
        self._delete_params = to_delete_params_prop_to_val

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

    def get_delete_parameters_obj(self):
        return self._delete_params

    def get_all_changed_parameters_obj(self):
        return {**self._new_params, **self._updated_params, **self._delete_params}
