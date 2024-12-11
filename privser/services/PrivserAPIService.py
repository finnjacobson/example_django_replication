import requests, json
from decouple import config

from privser.models import Exchange_Contacts_To_Privser_Logs
from exchange.services.ContactsService import ContactsService

privser_url = config("PRIVSER_URL", default=None)
api_key = config("PRIVSER_API_KEY", default=None)

# https://help.gohighlevel.com/support/solutions/articles/48001060529-highlevel-api
class PrivserAPIService:
    def get_headers(self):
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        return headers
    def get_all_contacts(self):
        response = requests.get(f"{privser_url}contacts/", headers=self.get_headers())

        if response.status_code == 200:
            data = response.json()

            formatted_response = json.dumps(data, indent=4, ensure_ascii=False)

            print("Список контактов:", formatted_response)
        else:
            print("Ошибка:", response.status_code, response.text)

    def get_contacts_by_query(self, query):
        if not query:
            raise ValueError("The requested search string is empty.")

        params = {
            "query": query,
        }
        response = requests.get(f"{privser_url}contacts/", headers=self.get_headers(), params=params)
        # if response.status_code == 200:
        #     data = response.json()
        #     formatted_response = json.dumps(data, indent=4, ensure_ascii=False)
        #     print("Список контактов:", formatted_response)
        # else:
        #     print("Ошибка:", response.status_code, response.text)
        return response.json()

    def get_custom_fields(self):
        response = requests.get(f"{privser_url}custom-fields/", headers=self.get_headers())
        return response.json()

    def get_custom_fields_by_user(self, user_id):
        response = requests.get(f"{privser_url}contacts/{user_id}/customFields", headers=self.get_headers())

        return response.json()

    def update_contacts_fields(self, user_id, main_fields = None, custom_fields = None):
        """
        Updates the custom fields in Privser for the specified user.

        Parameters:
        user_id (str): The user"s ID in Privser.
        custom_fields (dict): A dictionary of new values for updating custom fields, where the key is the field ID, and the value is the new value for that field.
        """

        contacts_service = ContactsService()
        # if not custom_fields or len(custom_fields) == 0:
        #     return False, "Custom field is empty"

        data = {
            "customField": custom_fields
        }
        data.update(main_fields)

        response_privser = requests.put(f"{privser_url}contacts/{user_id}", json=data, headers=self.get_headers())

        if response_privser.status_code == 200:
            status = Exchange_Contacts_To_Privser_Logs.StatusCode.COMPLETED
            updated_contact_response = response_privser.json()
            updated_main_fields = updated_contact_response["contact"]
            updated_custom_fields = {field["id"]: field["value"] for field in
                                     updated_contact_response["contact"]["customField"]}


            errors = {}
            for field_id, field_value in custom_fields.items():
                updated_custom_fields_sanitized = contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(updated_custom_fields.get(field_id))
                field_value_sanitized = contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(field_value)
                if updated_custom_fields_sanitized != field_value_sanitized:
                    errors[field_id] = {"Requested": field_value_sanitized, "Received": updated_custom_fields_sanitized}
                    status = Exchange_Contacts_To_Privser_Logs.StatusCode.ERROR

            for field_id, field_value in main_fields.items():
                updated_main_fields_sanitized = contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(updated_main_fields.get(field_id))
                field_value_sanitized = contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(field_value)

                error_bool = True
                if "phone" in field_id:
                    updated_main_fields_sanitized = contacts_service.format_phone_sanitize_to_str(updated_main_fields_sanitized)
                    field_value_sanitized = contacts_service.format_phone_sanitize_to_str(field_value_sanitized)
                    if field_value_sanitized in updated_main_fields_sanitized:
                        error_bool = False

                if error_bool and updated_main_fields_sanitized != field_value_sanitized:
                    errors[field_id] = {"Requested": field_value_sanitized, "Received": updated_main_fields_sanitized}
                    status = Exchange_Contacts_To_Privser_Logs.StatusCode.ERROR

            return status, updated_contact_response, errors
        else:
            status = Exchange_Contacts_To_Privser_Logs.StatusCode.ERROR
            return status, response_privser.json(), {}

    def get_contact_id_from_email(self, email):
        data = self.get_contacts_by_query(email)

        # Check the number of contacts in the received data
        if "contacts" in data and len(data["contacts"]) == 1:
            # If exactly one contact is found, return its ID
            return data["contacts"][0]["id"]
        elif "contacts" not in data or len(data["contacts"]) == 0:
            # If no contacts are found, throw an exception
            raise ValueError("No contact found with this email.")
        else:
            # If more than one contact is found, throw an exception
            raise ValueError("More than one contact found with this email.")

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

        response = requests.put(f"{privser_url}contacts/{user_id}", headers=headers, data=json.dumps(properties))

        if response.status_code == 200:
            return True
        else:
            # print(response.status_code, response.text)
            return False





# user_id = "sZmDH4ccGYCrYZiIYDf5"
# user_email = "test9@automation.com"

# data = PrivserAPIService().get_contacts()
# data = PrivserAPIService().update_contact()
# data = PrivserAPIService().get_custom_fields()
# data = PrivserAPIService().get_custom_fields_by_user("vgMeNhfdYnH0tNPHHc8y")
# data = PrivserAPIService().get_contacts_by_query("dmytro.svietnoi@gmail.com")
# data = PrivserAPIService().get_contact_id_from_email("dmytro.svietnoi@gmail.com") #vgMeNhfdYnH0tNPHHc8y


# formatted_response = json.dumps(data, indent=4, ensure_ascii=False)
# print(data)
# print(formatted_response)

# {
#     "id": "yU4iHxul0jvMAgt5DVWL",
#     "value": 1727740800000
# }





#v1 curl -X GET "https://rest.gohighlevel.com/v1/contacts/" -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJsb2NhdGlvbl9pZCI6Imw2VmtBYTFMWjkxcHU0YVpnNXhWIiwiY29tcGFueV9pZCI6ImhTdG5iUThTMUtRb1ZVY3RkS2RvIiwidmVyc2lvbiI6MSwiaWF0IjoxNzA2MjE4MjI0NTQzLCJzdWIiOiJ1c2VyX2lkIn0.URMxzVLUUwrn4jfUzSLlsy3HUQPMTKyZzX65bCyfYO4" -H "Content-Type: application/json"
#v2 curl -X GET "https://rest.gohighlevel.com/v2/accounts/" -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJsb2NhdGlvbl9pZCI6Imw2VmtBYTFMWjkxcHU0YVpnNXhWIiwiY29tcGFueV9pZCI6ImhTdG5iUThTMUtRb1ZVY3RkS2RvIiwidmVyc2lvbiI6MSwiaWF0IjoxNzA2MjE4MjI0NTQzLCJzdWIiOiJ1c2VyX2lkIn0.URMxzVLUUwrn4jfUzSLlsy3HUQPMTKyZzX65bCyfYO4" -H "Content-Type: application/json"


"""
{
    "contacts": [
        {
            "id": "vgMeNhfdYnH0tNPHHc8y",
            "locationId": "oCupZJEoKndmFk1XDVio",
            "contactName": "dmytro svietnoi",
            "firstName": "dmytro",
            "lastName": "svietnoi",
            "companyName": null,
            "email": "dmytro.svietnoi@gmail.com",
            "phone": "+15415149016",
            "dnd": false,
            "type": "lead",
            "source": "Instagram Ideal Avatar Campaign",
            "assignedTo": "8AFoI4Dzfx2A89bbydrU",
            "city": "Spfld",
            "state": "OR",
            "postalCode": null,
            "address1": null,
            "dateAdded": "2024-10-15T15:43:49.368Z",
            "dateUpdated": "2024-12-01T00:30:07.840Z",
            "dateOfBirth": "1982-05-12",
            "tags": [
                "instagram applicant",
                "new hire cold"
            ],
            "country": "US",
            "website": null,
            "timezone": "America/Los_Angeles",
            "lastActivity": 1732565973230,
            "customField": [
                {
                    "id": "8AEHkBsuIi2CU3FtoQEF",
                    "value": "No"
                },
                {
                    "id": "5G3hJDl19cHN5JbxFrkn",
                    "value": [
                        "Yes, I agree to receive SMS messages, human resource department messages, company information, news, appointment reminders, work notices, work requests, training, task requests, task request completions"
                    ]
                },
                {
                    "id": "cgOl1pIhu7ixapY8D118",
                    "value": "Yes"
                },
                {
                    "id": "jt0pWC1iWI2ceKl1Zocr",
                    "value": "No"
                },
                {
                    "id": "8TJEU9VQkm6JGjifyWPK",
                    "value": "OR, C727195"
                },
                {
                    "id": "SY1NoC9xu6wrhBweehkY",
                    "value": 1746489600000
                },
                {
                    "id": "av2V1BswRE3OTEkhgkXl",
                    "value": 1735689600000
                }
            ]
        }
    ],
    "meta": {
        "total": 1,
        "nextPageUrl": "http://rest.gohighlevel.com/v1/contacts/?query=dmytro.svietnoi%40gmail.com&startAfter=1729007029368&startAfterId=vgMeNhfdYnH0tNPHHc8y",
        "startAfterId": "vgMeNhfdYnH0tNPHHc8y",
        "startAfter": 1729007029368,
        "currentPage": 1,
        "nextPage": "",
        "prevPage": null
    }
}
"""