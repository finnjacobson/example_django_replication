import json
from decimal import Decimal

from core.services.SanitazerService import SanitazerService
from exchange.models import Request_To_Exchange, Contacts_Prop
from exchange.services.ExchangeApiService import ExchangeApiService
from exchange.services.ExchangeRequestService import ExchangeRequestService
from exchange.services.ExchangeService import ExchangeService
from privser.models import Custom_Fields, Request_To_Privser
from privser.services.PrivserService import PrivserService



# Сначала загоняем все поля в Эксчендж
# Потом из Эксчендж эти поля приходят нам по крону в запрос Привсерв
# После этого тестируем Привсерв
class TestAllFieldsService:

    @staticmethod
    def set_all_identified_fields_to_exchange():
        contact_email_for_test = "test10@automation.com"

        mobilephone_str = "+18888882233"
        email_str = "test10@automation.com"

        datetime_str = "2011-01-11 11:00:00"
        double_str = "11"
        string_str = "Test-11"
        others_str = "Test-11"

        # datetime_str = "2012-01-11 12:00:00"
        # double_str = "12"
        # string_str = "Test-12"
        # others_str = "Test-12"

        property_name_arr, all_properties_arr  = ExchangeService.contact_register_all_properties()


        folder = ExchangeService.get_exchange_folder()
        contact = folder.get(email_addresses=contact_email_for_test)

        result = {}
        errors = {}
        for property_i in all_properties_arr:
            property_name = property_i.get("property_name")
            property_type = property_i.get("property_type")
            old_value_from_exchange = getattr(contact, property_name, None)




            old_value_from_exchange = SanitazerService.normalize_to_str_or_none(old_value_from_exchange)
            if property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME:
                new_value = datetime_str
                new_value_sanitized_for_save_to_exchange = SanitazerService.datetime_str_to_ewsdatetime(new_value)
            elif property_type == Contacts_Prop.TypeChoices.DOUBLE:
                new_value = double_str
                new_value_sanitized_for_save_to_exchange = Decimal(new_value)
            elif property_type == Contacts_Prop.TypeChoices.STRING:
                new_value = string_str
                new_value_sanitized_for_save_to_exchange = str(new_value)
            else:
                new_value = others_str
                new_value_sanitized_for_save_to_exchange = new_value

            setattr(contact, property_name, new_value_sanitized_for_save_to_exchange)
            contact.save(update_fields=[property_name])

            result[f"{property_name}: {property_type}"] = {
                "from": old_value_from_exchange,
                "to--": new_value,
            }
            # print("old_value_from_exchange", type(old_value_from_exchange), old_value_from_exchange)
            # print("new_value", type(new_value), new_value)
            # formatted_result = json.dumps(result, indent=4, ensure_ascii=False)
            # print(formatted_result)

            # print("___")
            # print(f"{property_name}: {property_type}")
            # print("old", old_value_from_exchange)
            # print("new", new_value)

            if old_value_from_exchange != new_value:
                errors[property_name] = {
                    "ERROR": f"{old_value_from_exchange} != {new_value}"
                }
                # print("property_name", property_name)
                # print("old_value_from_exchange", type(old_value_from_exchange), old_value_from_exchange)
                # print("new_value", type(new_value), new_value)
                # formatted_result = json.dumps(errors, indent=4, ensure_ascii=False)
                # print(formatted_result)



        formatted_result = json.dumps(result, indent=4, ensure_ascii=False)
        formatted_errors = json.dumps(errors, indent=4, ensure_ascii=False)

        print(formatted_result)
        print(formatted_errors)

        return {"result": result, "errors": errors}

    @staticmethod
    def set_all_identified_fields_to_exchange_new():
        contact_email_for_test = "test10@automation.com"

        mobilephone_str = "+18888885555"
        email_str = "test10@automation.com"

        datetime_str = "2018-08-18 18:00:00"
        double_str = "18"
        string_str = "Test-18"
        others_str = "Test-18"

        # datetime_str = "2012-01-11 12:00:00"
        # double_str = "12"
        # string_str = "Test-12"
        # others_str = "Test-12"

        contacts_prop_list = ExchangeService.contact_register_and_get_all_properties()
        contacts_prop_db = Contacts_Prop.objects.filter(visibility=True)
        sync_parameters_exchange_dict = {}
        for property_i in contacts_prop_db:
            property_type = property_i.property_type
            property_name = property_i.property_name

            if property_type == Contacts_Prop.TypeChoices.SYSTEM_TIME:
                value = SanitazerService.datetime_str_to_ewsdatetime(datetime_str)
            elif property_type == Contacts_Prop.TypeChoices.DOUBLE:
                value = Decimal(double_str)
            elif property_type == Contacts_Prop.TypeChoices.STRING:
                value = str(string_str)
            else:
                value = others_str


            value = SanitazerService.normalize_to_str_by_property_type_from_exchange(value, property_type, output_format="%Y-%m-%d %H:%M:%S")
            if property_name == "MobilePhone":
                value = mobilephone_str
            if property_name == "Email":
                value = email_str

            sync_parameters_exchange_dict[property_name] = value

        sync_parameters_exchange_dict["job_title"] = string_str
        sync_parameters_exchange_dict["given_name"] = string_str
        sync_parameters_exchange_dict["middle_name"] = string_str
        sync_parameters_exchange_dict["surname"] = string_str
        sync_parameters_exchange_dict["MobilePhone"] = mobilephone_str
        sync_parameters_exchange_dict["Email"] = email_str

        sync_parameters_exchange_dict.pop("Email", None)

        # print(sync_parameters_exchange_dict)
        # exit()
        ExchangeApiService.update_exc_contact_by_email_with_data(email_exc=contact_email_for_test, data=sync_parameters_exchange_dict)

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

        request_to_exchange_db = Request_To_Exchange.objects.get(
            id=1
        )

        status_code, errors, body = ExchangeRequestService.handle_request_to_exchange(request_to_exchange_db)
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

        response_data = {
            "request_to_privser_id": request_to_privser_db.id,
            "response_privser": response_privser,
            "status_code": status.label,
            "errors": errors,
        }
        return response_data