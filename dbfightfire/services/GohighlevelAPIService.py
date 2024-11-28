import requests, json
from decouple import config

from dbfightfire.services.ContactsService import ContactsService

ghl_url = config('GHL_URL', default=None)
api_key = config('GHL_API_KEY', default=None)

# https://help.gohighlevel.com/support/solutions/articles/48001060529-highlevel-api
class GohighlevelAPIService:
    def get_headers(self):
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        return headers
    def get_all_contacts(self):
        response = requests.get(f'{ghl_url}contacts/', headers=self.get_headers())

        if response.status_code == 200:
            data = response.json()

            formatted_response = json.dumps(data, indent=4, ensure_ascii=False)

            print("Список контактов:", formatted_response)
        else:
            print("Ошибка:", response.status_code, response.text)

    def get_contacts_by_query(self, query):
        params = {
            'query': query,
        }
        response = requests.get(f'{ghl_url}contacts/', headers=self.get_headers(), params=params)
        # if response.status_code == 200:
        #     data = response.json()
        #     formatted_response = json.dumps(data, indent=4, ensure_ascii=False)
        #     print("Список контактов:", formatted_response)
        # else:
        #     print("Ошибка:", response.status_code, response.text)
        return response.json()

    def get_custom_fields(self):
        response = requests.get(f'{ghl_url}custom-fields/', headers=self.get_headers())
        return response.json()

    def get_custom_fields_by_user(self, user_id):
        response = requests.get(f'{ghl_url}contacts/{user_id}/customFields', headers=self.get_headers())

        return response.json()

    def update_custom_fields(self, user_id, new_data):
        """
        Updates the custom fields in GoHighLevel for the specified user.

        Parameters:
        user_id (str): The user's ID in GoHighLevel.
        new_data (dict): A dictionary of new values for updating custom fields, where the key is the field ID, and the value is the new value for that field.

        Returns:
        dict: The response structure containing the update results. The structure includes the following keys:
            - 'success' (bool): Whether the operation was successful (True or False).
            - 'description' (dict): The expected and actual values for each updated field. The keys are field IDs.
            - 'error' (dict): Errors, if any, that occurred during the update. The keys are field IDs with errors and the error descriptions.

        Example of the returned object:
        {
            'success': True,
            'description': {
                'field_id_1': {'Expected': 'new_value_1', 'Got': 'new_value_1'},
                'field_id_2': {'Expected': 'new_value_2', 'Got': 'error'}
            },
            'error': {
                'field_id_2': {'Expected': 'new_value_2', 'Got': 'error'}
            }
        }
        """
        contacts_service = ContactsService()
        res = {'success': True, 'description': {}, 'error': {}}
        if not new_data or len(new_data) == 0:
            res['success'] = False
            res['error'] = 'Custom field'
            return res

        data = {
            "customField": new_data
        }

        response = requests.put(f'{ghl_url}contacts/{user_id}', json=data, headers=self.get_headers())

        if response.status_code == 200:
            updated_contact_response = response.json()
            updated_custom_fields = {field['id']: field['value'] for field in
                                     updated_contact_response['contact']['customField']}


            for field_id, field_value in new_data.items():
                updated_custom_fields_sanitized = contacts_service.sanitize_value(updated_custom_fields.get(field_id))
                field_value_sanitized = contacts_service.sanitize_value(field_value)
                if updated_custom_fields_sanitized == field_value_sanitized:
                    res['description'][field_id] = {'Expected': field_value_sanitized, 'Got': updated_custom_fields_sanitized}
                else:
                    res['success'] = False
                    res['error'][field_id] = {'Expected': field_value_sanitized, 'Got': updated_custom_fields_sanitized}

            return res
        else:
            res['success'] = False
            res['error'] = response.text
            return res

    def get_contact_id_from_email(self, email):
        data = self.get_contacts_by_query(email)

        try:
            #TODO Пока плохо, но будем предполагать, что нашло только одного юзера по этому емеилу
            #(есть много вариантов это проверять. Но пока нету на это времени)
            contact_id = data['contacts'][0]['id']
        except Exception:
            contact_id = None

        return contact_id

    def update_contact(self, user_id, properties):

        # properties = {
        #     "firstName": "test9",
        #     "last_name": "Doe",
        #     "email": "john.doe@example.com",
        #     "phone": "+1234567890"
        # }

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        response = requests.put(f'{ghl_url}contacts/{user_id}', headers=headers, data=json.dumps(properties))

        if response.status_code == 200:
            return True
        else:
            # print(response.status_code, response.text)
            return False





# user_id = 'sZmDH4ccGYCrYZiIYDf5'
# user_email = 'test9@automation.com'

# GohighlevelAPIService().get_contacts()
# GohighlevelAPIService().update_contact()
# GohighlevelAPIService().get_custom_fields()
# data = GohighlevelAPIService().get_custom_fields_by_user('sZmDH4ccGYCrYZiIYDf5')
# data = GohighlevelAPIService().get_contacts_by_query('test9@automation.com')


# formatted_response = json.dumps(data, indent=4, ensure_ascii=False)
# print(formatted_response)

# {
#     "id": "yU4iHxul0jvMAgt5DVWL",
#     "value": 1727740800000
# }





#v1 curl -X GET "https://rest.gohighlevel.com/v1/contacts/" -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJsb2NhdGlvbl9pZCI6Imw2VmtBYTFMWjkxcHU0YVpnNXhWIiwiY29tcGFueV9pZCI6ImhTdG5iUThTMUtRb1ZVY3RkS2RvIiwidmVyc2lvbiI6MSwiaWF0IjoxNzA2MjE4MjI0NTQzLCJzdWIiOiJ1c2VyX2lkIn0.URMxzVLUUwrn4jfUzSLlsy3HUQPMTKyZzX65bCyfYO4" -H "Content-Type: application/json"
#v2 curl -X GET "https://rest.gohighlevel.com/v2/accounts/" -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJsb2NhdGlvbl9pZCI6Imw2VmtBYTFMWjkxcHU0YVpnNXhWIiwiY29tcGFueV9pZCI6ImhTdG5iUThTMUtRb1ZVY3RkS2RvIiwidmVyc2lvbiI6MSwiaWF0IjoxNzA2MjE4MjI0NTQzLCJzdWIiOiJ1c2VyX2lkIn0.URMxzVLUUwrn4jfUzSLlsy3HUQPMTKyZzX65bCyfYO4" -H "Content-Type: application/json"
