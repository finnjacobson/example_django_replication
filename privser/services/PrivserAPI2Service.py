# https://highlevel.stoplight.io/docs/integrations
import http.client
import json
from decouple import config

api_url = config("PRIVSER_API2_URL", default=None)
api_key = config("PRIVSER_API2_KEY", default=None)
location_id = config("PRIVSER_LOCATION_ID", default=None)


class PrivserAPI2Service:
    @staticmethod
    def __get_headers():
        headers = {
            'Authorization': f"Bearer {api_key}",
            'Version': "2021-07-28",
            "Content-Type": "application/json",
            'Accept': "application/json"
        }
        return headers

    @staticmethod
    def __get_conn():
        return http.client.HTTPSConnection(api_url)

    @staticmethod
    def __get_data_from_res(res):
        data = res.read()
        data = data.decode("utf-8")
        return json.loads(data)

    def get_contacts_by_id(self, contact_id):
        conn = self.__get_conn()
        conn.request("GET", f"/contacts/{contact_id}", headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def search_contacts(self, query=None, page_limit=1):
        # query = {"searchAfter": [1736471515514, "VU1SPQwBqbfa1z9MyaDl"]}
        # query = {
        #     "filters": [
        #         {
        #             "field": "email",
        #             "operator": "eq",
        #             "value": "test10@automation.com"
        #         }
        #     ]
        # }
        query_main = {
            "locationId": location_id,
            "pageLimit": page_limit
        }
        if query is not None:
            query_main.update(query)

        conn = self.__get_conn()
        payload = json.dumps(query_main)
        conn.request("POST", "/contacts/search", payload, headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def get_locations(self):
        conn = self.__get_conn()
        conn.request("GET", "/locations", headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def get_duplicate_contact(self):
        conn = self.__get_conn()
        conn.request("GET", f"/contacts/search/duplicate?locationId={location_id}&email=test10@automation.com", headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def get_custom_fields(self):
        conn = self.__get_conn()
        model = "contact"  # [all, contact, opportunity]
        conn.request("GET", f"/locations/{location_id}/customFields?model={model}", headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def update_contacts_fields(self, contact_id, main_fields=None, custom_fields_list=None):
        conn = self.__get_conn()
        payload = main_fields
        data = {
            "customFields": custom_fields_list
        }
        payload.update(data)

        """
        
        
        {'lastName': 'Test-14', 
        'phone': '+18888883333', 
        'firstName': 'Test-14', 
        'customFields': {'ku5w02dMRKQoGeimT3xd': 'Test-14', 'TCPAAiA5MgpGxScl8kY7': 'Test-14', 'kxSPAdc2wZpRCxLC79SE': 'Test-14', 'PQQjv7xlRat4kyGjGZlc': 'Test-14', 'mTFGa6c5TJR2NI8toH1n': 'Test-14'}}
        
        
        {'succeded': True, 'contact': {'id': 'olV8ESTkIxjTCdPD9peS', 'additionalEmails': [], 'additionalPhones': [], 'dateAdded': '2024-10-23T00:01:51.634Z', 'type': 'lead', 'locationId': 'oCupZJEoKndmFk1XDVio', 'dnd': True, 'dndSettings': {'Call': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'Email': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'SMS': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'FB': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}, 'WhatsApp': {'status': 'inactive', 'message': "Updated by 'Lee Jurasevich' at 2024-10-23T00:02:42.706Z", 'code': '103'}}, 'createdBy': {'source': 'WEB_USER', 'channel': 'APP', 'sourceId': '8bYDHugFPIJHCeVZvESf', 'sourceName': 'Lee Jurasevich', 'timestamp': '2024-10-23T00:01:51.634Z'}, 'tags': ['instagram applicant - no privser'], 'state': 'Test-state', 'country': 'UG', 'city': 'PrivCity555', 'postalCode': 'Test-pcode555', 'dateOfBirth': '2013-03-13', 'fullNameLowerCase': 'test-14 test-14', 'lastName': 'Test-14', 'lastNameLowerCase': 'test-14', 'firstName': 'Test-14', 'firstNameLowerCase': 'test-14', 'phone': '+18888883333', 'dateUpdated': '2025-01-10T05:32:31.949Z', 'emailLowerCase': 'test10@automation.com', 'email': 'test10@automation.com', 'followers': [], 'customFields': [{'id': 'av2V1BswRE3OTEkhgkXl', 'value': '2013-03-13'}, {'id': 'PQQjv7xlRat4kyGjGZlc', 'value': 'Test-13'}, {'id': 'HQ6wROTWYZhoXjucpQMx', 'value': '2013-03-13'}, {'id': 'CYOHsc5h5Uj0LzgTuE4A', 'value': '2013-03-13'}, {'id': 'SY1NoC9xu6wrhBweehkY', 'value': '2013-01-01'}, {'id': 'mTFGa6c5TJR2NI8toH1n', 'value': 'Test-1'}, {'id': '04rXHtJ3rctIgAXu39aM', 'value': 'Test-13'}, {'id': '7uSOnJcfst4XQski7gGU', 'value': '13'}, {'id': 'qO55mCzbPo4JIJSxjJ1D', 'value': '2013-03-13'}, {'id': 'o7uVrVIkplYR9x5qgrVJ', 'value': '2013-03-13'}, {'id': '7IqrnV9HzPusQ4V7wvlA', 'value': '2013-03-13'}, {'id': '3V0WKqUoQWpmRVxk22Aj', 'value': '2013-03-13'}, {'id': 'MAgYPm1JpjAGMljU3Ors', 'value': '2013-03-13'}, {'id': 'Z2Qmxxi9aXTnop12UbQf', 'value': '2013-03-13'}, {'id': 'mZJGsMEbif9YzSVLEICl', 'value': '2013-03-13'}, {'id': '1pFn5QQKFCbR4UiC2ysC', 'value': '2013-03-13'}, {'id': 'd5r6UOOKJgzUOX5973ms', 'value': '2013-03-13'}, {'id': 'ADdO9wSMQhJrkoPJCauP', 'value': '2013-03-13'}, {'id': '3p5fBPus6y8cHplr8EAS', 'value': '2013-03-13'}, {'id': 'H39wKaOL9jiah8ZUvk1j', 'value': '2013-03-13'}, {'id': 'hGyjzjeHrJnJYRHNoaTJ', 'value': '2013-03-13'}, {'id': 'WoV8yMXrNOwBgbnQFCfX', 'value': '2013-03-13'}, {'id': 'r5HgiqUQyKAHYQNps1Is', 'value': '2013-03-13'}, {'id': 'qkEA5LI53NtGF2vk22LK', 'value': '2013-03-13'}, {'id': 'hSOoIA4zEhwoVvVsr95i', 'value': '2013-03-13'}, {'id': 'ds5zBgH8ksu0oYSRcf61', 'value': '2013-03-13'}, {'id': 'TyiuTJjGkL2HTODMqyJt', 'value': '2013-03-13'}, {'id': 'VpFZZBwPGUAiaX8WcDBt', 'value': '2013-03-13'}, {'id': 'aafTPWCAgZ0uh7W0gayv', 'value': '2013-03-13'}, {'id': 's0dFY10H6Y3Tpo5mPZsG', 'value': '2013-03-13'}, {'id': 'u4ESg1KnAfvdwRNoC42O', 'value': '2013-03-13'}, {'id': 'D84JSMkrnUw1jHqwm264', 'value': '2013-03-13'}, {'id': 'vQy8jKokVV1b3vDrK74L', 'value': '2013-03-13'}, {'id': 'rFfIJqx3T2prE6GtWEhv', 'value': '2013-03-13'}, {'id': 'N2XGnWDwy60WLJXKCdZb', 'value': '2013-01-01'}, {'id': 'hTRASf3yPwuzmnx6tqJZ', 'value': '2013-03-13'}, {'id': 'o8VjNMK08RCHbQsxLjsy', 'value': '2013-03-13'}, {'id': '2yah4I5XjQzvrlLwHHFf', 'value': '2013-03-13'}, {'id': 'xDvLnQen4S6droyxyg5g', 'value': 'Test-13'}, {'id': 'G5SsW76vqOL7w1jX0jSN', 'value': 'Test-13'}, {'id': '0hbMYxmLfHaKTgTZGajS', 'value': 'Test-13'}, {'id': '0j80kfR1eLjswVdsWYej', 'value': 'Test-13'}, {'id': '6RfwRaUqFzoJcqnb2WuZ', 'value': 'Test-13'}, {'id': 'mOucgDoTqv0PBLlPeoFn', 'value': 'Test-13'}, {'id': '8TJEU9VQkm6JGjifyWPK', 'value': 'Test-13'}, {'id': 'OZ8LrbZPEL0OHapc6OOW', 'value': 'Test-13'}, {'id': 'BjXuXLoOaTPqWJPeh9Kx', 'value': 'Test-13'}, {'id': 'fLvjQ0ySoDaJN2PpxxBX', 'value': 'Test-13'}, {'id': 'mylXAEjqLkCtbWdWTV1I', 'value': 'Test-13'}, {'id': 'Atg8EXNxpIPEgJ1q8mSx', 'value': 'Test-13'}, {'id': 'ku5w02dMRKQoGeimT3xd', 'value': 'Test-13'}, {'id': 'YsPqqx5PKsJ7mm4t9pvz', 'value': 'Test-13'}, {'id': 'INTJvPgL1Szo6Mpv7CWB', 'value': 'Test-13'}, {'id': 'SsEeU0sZ7mxUNz0WN4dZ', 'value': 'Test-13'}, {'id': 'VCADmKiPTQKspSEeSuja', 'value': 'Test-13'}, {'id': 'jRM6IWVj6jOWbtdEHUO8', 'value': 'Test-13'}, {'id': '90ljiAKT3fE2BVayB1lg', 'value': 'Test-13'}, {'id': 'Nh3k5dCDoLQrx5gCgDQp', 'value': 'Test-13'}, {'id': 'SVQp3GLdl2vJBhRTyHx5', 'value': 'Test-13'}, {'id': 'TCPAAiA5MgpGxScl8kY7', 'value': 'Test-13'}, {'id': 'hOkf3yK2Ivvgk8Jz1jhF', 'value': 'Test-13'}, {'id': '65vjp0QM7IzktB1DpZuo', 'value': 'Test-13'}, {'id': 'wda6XQhA7FV9bg5tMxS6', 'value': 'Test-13'}, {'id': 'qVwsx3Frtew760WrtKRy', 'value': 'Test-13'}, {'id': 'omERogcuVLfW1x5jsuGJ', 'value': 'Test-13'}, {'id': 'HPqgtiImMH8bhslqAnvI', 'value': 'Test-13'}, {'id': 'smnHvIZnHoc49KvnC1kC', 'value': 'Test-13'}, {'id': 'vidKraGmTXWlVkZFHa63', 'value': 'Test-13'}, {'id': 'eSjLZ2SJPlWozgz8ViEh', 'value': 'Test-13'}, {'id': 'g5owdYBnPOXLvUxuDn3m', 'value': 'Test-13'}, {'id': 'xHxUYch3LjSRFFXNozMn', 'value': 'Test-13'}, {'id': '5Yp8IH88UEYiL1J05rGU', 'value': 'Test-13'}, {'id': 'HB2eX4g6JNpTXpF63kQW', 'value': 13}, {'id': 'SOF9OuxEiy2tRSehOprR', 'value': 'Test-13'}, {'id': 'gUrIzyXMEYDCUWGKBw0a', 'value': 'Test-13'}, {'id': '79mquCMiNg6bxWLlwMV1', 'value': 13}, {'id': 'aSYWe6jkeopJJoHnUZ10', 'value': 'Test-13'}, {'id': 'ec1ZnFUfwBA6dgXGK3Vz', 'value': 'Test-13'}, {'id': 'rLVyofvDdBB9JYesGIof', 'value': 'Test-13'}, {'id': 'oPspwpIccg9WS2WYCFJx', 'value': 'Test-13'}, {'id': 'vFXuEfH8wM6pRCS3sPBf', 'value': 'Test-13'}, {'id': 'HbQhrEobGjnx7cihVTEc', 'value': 'Test-13'}, {'id': 'H06KAmcuSIj1DIui3N5f', 'value': 13}, {'id': 'rKjeCXohfsP43llNBB23', 'value': '2013-03-13'}, {'id': '1ZfBSwfshHOF6ZUYMpkg', 'value': '2013-03-13'}, {'id': 'XN6lu00ZcdJSFmJ5Ma6s', 'value': '2013-03-13'}, {'id': 'VqYfJ9Kc8EwRJrCOb83W', 'value': 'Test-13'}, {'id': 'trFpsJ96xtEDHligE7lz', 'value': '2013-03-13'}, {'id': 'ta1NZ20M89rOLlGucd19', 'value': '2013-01-01'}, {'id': 'oK1fsQKY9iT9hfNu4Rlu', 'value': '2013-03-13'}, {'id': '95VrM0Uf4dku8s5OaiVI', 'value': '2013-03-13'}, {'id': 'kxSPAdc2wZpRCxLC79SE', 'value': '2013-01-01'}, {'id': 'XTDGPCYKOVfwFiKWXlzo', 'value': '2013-01-01'}, {'id': 'WQnFngSJ7ObFTTD0Zn7k', 'value': '2013-01-01'}, {'id': 'pqEz57amznOR2hnGHavL', 'value': '2013-03-13'}, {'id': 'ndembB0odlkBYDCVThuD', 'value': '2013-01-01'}, {'id': 'wgYrfUdWKVWAfHY0p1c8', 'value': '2013-03-13'}, {'id': 'IwNHG2Dy13Ny142UlzNd', 'value': '2013-03-13'}, {'id': 'uVKLtVWTnaEpnWR8QvkC', 'value': '2013-01-01'}, {'id': 'jy02XWUXAwEpCSDhytPl', 'value': '2013-01-01'}, {'id': 'OCE8W5Fv5ghitFDkEei9', 'value': '2013-03-13'}, {'id': 'uWYQvRS6Umgn2TBiyLEk', 'value': '2013-03-13'}, {'id': 'bqdJFUkB5TOZoXrYb5Th', 'value': '2013-03-13'}, {'id': 'SNo84AHg1td62sCGgN35', 'value': '2013-03-13'}, {'id': 'rwtNp49NpFt6DiwgPxaX', 'value': '2013-03-13'}, {'id': 'pAnpuWnNTauFZWeEU3iY', 'value': '2013-03-13'}, {'id': 'uJS9UOn5zj7FdguYucvC', 'value': '2013-03-13'}, {'id': 'iVxPMUDZyTXI8YiOsCKg', 'value': '2013-03-13'}]}, 'traceId': 'b4aee2eb-10cc-4dde-b046-df25d7b55bff'}
        
        
        
        payload = {
          "firstName": "rosan",
          "lastName": "Deo",
          "name": "rosan Deo",
          "email": "rosan@deos.com",
          "phone": "+1 888-888-8888",
          "address1": "3535 1st St N",
          "city": "Dolomite",
          "state": "AL",
          "postalCode": "35061",
          "website": "https://www.tesla.com",
          "timezone": "America/Chihuahua",
          "dnd": true,
          "dndSettings": {
            "Call": {
              "status": "active",
              "message": "string",
              "code": "string"
            },
            "Email": {
              "status": "active",
              "message": "string",
              "code": "string"
            },
            "SMS": {
              "status": "active",
              "message": "string",
              "code": "string"
            },
            "WhatsApp": {
              "status": "active",
              "message": "string",
              "code": "string"
            },
            "GMB": {
              "status": "active",
              "message": "string",
              "code": "string"
            },
            "FB": {
              "status": "active",
              "message": "string",
              "code": "string"
            }
          },
          "inboundDndSettings": {
            "all": {
              "status": "active",
              "message": "string"
            }
          },
          "tags": [
            "nisi sint commodo amet",
            "consequat"
          ],
          "customFields": [
            {
              "id": "6dvNaf7VhkQ9snc5vnjJ",
              "key": "my_custom_field",
              "field_value": "9039160788"
            }
          ],
          "source": "public api",
          "country": "US",
          "assignedTo": "y0BeYjuRIlDwsDcOHOJo"
        }
        """

        payload_json = json.dumps(payload)

        formatted_result = json.dumps(payload_json, indent=4, ensure_ascii=False)
        print("__________")
        print("formatted_result", formatted_result)

        conn.request("PUT", f"/contacts/{contact_id}", payload_json, headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def get_contacts_by_email(self, email):
        query = {
            "filters": [
                {
                    "field": "email",
                    "operator": "eq",
                    "value": email
                }
            ]
        }
        data = self.search_contacts(query)

        # Check the number of contacts in the received data
        if "contacts" in data and len(data["contacts"]) == 1 and data["total"] == 1:
            # If exactly one contact is found, return its ID
            return data["contacts"][0]
        elif "contacts" not in data or len(data["contacts"]) == 0 and data["total"] == 0:
            # If no contacts are found, throw an exception
            raise ValueError("No contact found with this email.")
        else:
            # If more than one contact is found, throw an exception
            raise ValueError("More than one contact found with this email.")

    def get_all_notes(self, contact_id):
        conn = self.__get_conn()
        conn.request("GET", f"/contacts/{contact_id}/notes", headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def get_note(self, contact_id, note_id):
        conn = self.__get_conn()
        conn.request("GET", f"/contacts/{contact_id}/notes/{note_id}", headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def create_note(self, contact_id, body):
        conn = self.__get_conn()
        payload = {
            "userId": contact_id,
            "body": body
        }
        payload_json = json.dumps(payload)
        conn.request("POST", f"/contacts/{contact_id}/notes", payload_json, headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def update_note(self, contact_id, note_id, body):
        conn = self.__get_conn()
        payload = {
            "userId": "GCs5KuzPqTls7vWclkEV",
            "body": body
        }
        payload_json = json.dumps(payload)
        conn.request("PUT", f"/contacts/{contact_id}/notes/{note_id}", payload_json, headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())

    def delete_note(self, contact_id, note_id):
        conn = self.__get_conn()
        conn.request("DELETE", f"/contacts/{contact_id}/notes/{note_id}", headers=self.__get_headers())
        return self.__get_data_from_res(conn.getresponse())


"""search_contacts
{
    "contacts": [
        {
            "id": "olV8ESTkIxjTCdPD9peS",
            "phoneLabel": null,
            "country": "UG",
            "address": null,
            "source": null,
            "type": "lead",
            "locationId": "oCupZJEoKndmFk1XDVio",
            "website": null,
            "dnd": true,
            "state": "Test-state",
            "businessName": null,
            "customFields": [
                {
                    "id": "SY1NoC9xu6wrhBweehkY",
                    "value": "2013-01-01T00:00:00.000Z"
                },
                {
                    "id": "04rXHtJ3rctIgAXu39aM",
                    "value": "Test-13"
                },
                {
                    "id": "7uSOnJcfst4XQski7gGU",
                    "value": "13"
                },
            ],
            "tags": [
                "instagram applicant - no privser"
            ],
            "dateAdded": "2024-10-23T00:01:51.634Z",
            "additionalEmails": [],
            "phone": "+18888881234",
            "companyName": null,
            "additionalPhones": [],
            "dateUpdated": "2025-01-09T02:48:53.904Z",
            "city": "PrivCity555",
            "dateOfBirth": 1363132800000,
            "firstNameLowerCase": "test-1",
            "lastNameLowerCase": "test-1",
            "email": "test10@automation.com",
            "assignedTo": null,
            "followers": [],
            "validEmail": null,
            "opportunities": [
                {
                    "pipelineId": "3bkWqh91RmVaZqBdbFuj",
                    "id": "52LlSzhkD96ZlaTkVt3a",
                    "monetaryValue": 0,
                    "pipelineStageId": "9c01ac04-8bd6-4336-a5d2-8eb0e1e4bff1",
                    "status": "open"
                }
            ],
            "postalCode": "Test-pcode555",
            "businessId": null,
            "searchAfter": [
                1729641711634,
                "olV8ESTkIxjTCdPD9peS"
            ]
        }
    ],
    "total": 1,
    "traceId": "d819dffd-a314-4284-b03e-7105273a4333"
}


"""
