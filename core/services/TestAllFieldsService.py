import json

from exchange.models import Request_To_Exchange, Contacts_Prop
from exchange.services.ExchangeService import ExchangeService
from privser.models import Custom_Fields, Request_To_Privser
from privser.services.PrivserService import PrivserService


class TestAllFieldsService:

    def test_exchange(self, get_changes_without_saving: bool = True):

        get_changes_without_saving = False
        # get_changes_without_saving = True
        mobilephone_str = "+18888882233"
        email_str = "test10@automation.com"
        datetime_str = "2008-01-14 15:00:00"
        double_str = "8"
        string_str = "Test-8"
        others_str = "Test-8"

        exchange_service = ExchangeService(get_changes_without_saving=get_changes_without_saving)

        request_to_exchange_db = Request_To_Exchange.objects.get(
            id=1,
        )

        request_for_test = request_to_exchange_db.request

        data = {"NO PAIRING": [], "NOT FOUND": []}
        for key, value in request_for_test.items():
            try:
                cf = Custom_Fields.objects.get(privser_name=key)
                if cf.exchange_property:
                    if cf.exchange_property.property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME:
                        request_for_test[key] = datetime_str
                    elif cf.exchange_property.property_type == Contacts_Prop.TypeChoices.DOUBLE:
                        request_for_test[key] = double_str
                    elif cf.exchange_property.property_type == Contacts_Prop.TypeChoices.STRING:
                        request_for_test[key] = string_str
                    else:
                        request_for_test[key] = others_str

                    if cf.exchange_property.property_name == "MobilePhone":
                        request_for_test[key] = mobilephone_str
                    if cf.exchange_property.property_name == "Email":
                        request_for_test[key] = email_str
                else:
                    data["NO PAIRING"].append(key)
                    # print("privser_name={} ".format(key))
            except Custom_Fields.DoesNotExist:
                data["NOT FOUND"].append(key)
                # print("privser_name={} NOT FOUND".format(key))

        request_to_exchange_db.request = request_for_test
        request_to_exchange_db.save()


        request_to_privser_db = Request_To_Privser.objects.get(
            id=1
        )
        request_to_privser_db.changed_properties = request_for_test
        request_to_privser_db.save()

        # formatted_response = json.dumps(request_for_test, indent=4, ensure_ascii=False)
        # print(formatted_response)
        # exit()
        #
        # data = request_to_exchange_db.request.json()
        #
        # print(formatted_response)
        # exit()




        request_to_exchange_db = Request_To_Exchange.objects.get(
            id=1
        )

        status_code, errors, body = exchange_service.handle_request_to_exchange(request_to_exchange_db)
        response_data = {
            "request_to_exchange_id": request_to_exchange_db.id,
            "body": body,
            "status_code": status_code.label,
            "errors": errors,
            "NOT FOUND": data["NOT FOUND"],
            "NO PAIRING": data["NO PAIRING"],
        }
        return response_data

    def test_privser(self):

        privser_service = PrivserService()

        request_to_privser_db = Request_To_Privser.objects.get(
            id=1
        )



        status, response_privser, errors = privser_service.handle_request_to_privser(request_to_privser_db)
        # for response_privser_i in response_privser.items():
        #     try:
        #         cf = Custom_Fields.objects.get(privser_id=key)
        #         if cf.exchange_property:
        #             if cf.exchange_property.property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME:
        #                 request_for_test[key] = datetime_str
        #             elif cf.exchange_property.property_type == Contacts_Prop.TypeChoices.DOUBLE:
        #                 request_for_test[key] = double_str
        #             elif cf.exchange_property.property_type == Contacts_Prop.TypeChoices.STRING:
        #                 request_for_test[key] = string_str
        #             else:
        #                 request_for_test[key] = others_str
        #
        #             if cf.exchange_property.property_name == "MobilePhone":
        #                 request_for_test[key] = mobilephone_str
        #             if cf.exchange_property.property_name == "Email":
        #                 request_for_test[key] = email_str
        #         else:
        #             data["NO PAIRING"].append(key)
        #             # print("privser_name={} ".format(key))
        #     except Custom_Fields.DoesNotExist:
        #         data["NOT FOUND"].append(key)
        #         # print("privser_name={} NOT FOUND".format(key))

        response_data = {
            "request_to_privser_id": request_to_privser_db.id,
            "response_privser": response_privser,
            "status_code": status.label,
            "errors": errors,
        }
        return response_data