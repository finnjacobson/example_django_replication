from django.template.defaultfilters import random
from django.views import View
from exchangelib import Credentials, Account, Contact, ExtendedProperty, EWSDateTime
from django.http import JsonResponse
from decouple import config
from datetime import datetime
import json
import pytz
import random, traceback

from dbfightfire.models import Exchange_Sent_Parameters_Logs
from dbfightfire.services.PropertiesService import PropertiesService

timezone_conf = config('TIMEZONE_CONF', default=None)
privser_primary_smtp_address = config('PRIVSER_PRIMARY_SMTP_ADDRESS', default=None)
privser_username = config('PRIVSER_USERNAME', default=None)
privser_password = config('PRIVSER_PASSWORD', default=None)
property_set_id_conf = config('PROPERTY_SET_ID_CONF', default=None)
folder_path = config('FOLDER_PATH', default=None)

class ApiView(View):

    def get(self, request):
        # with open('responsesPOSTnew.txt', 'w', encoding='utf-8') as file:
        #     file.write(str(request.body))
        # request.GET.get('val', None)

        json_string =  {
            'privser_primary_smtp_address' : privser_primary_smtp_address,
            'status' : 'ok-tests: '+str(random.randint(1000, 9999))
        }

        # property_name_to_set = 'Test 333'
        # property_type_to_set = 'String'
        # field_value_to_set = 't-333'
        # contact_email = 'test10@automation.com'

        property_name_to_set = 'DOB'
        property_type_to_set = 'SystemTime'
        field_value_to_set = 't-333'
        contact_email = 'dmytro.svietnoi@gmail.com'
        edit_field(property_name_to_set, property_type_to_set, field_value_to_set, contact_email)

        return JsonResponse(json_string)

    def post(self, request) -> JsonResponse:
        data = json.loads(request.body)
        response = handle_requested_data(data)

        return JsonResponse(response)

# save to DB
def add_to_logs_db(contact_email=None, errors_to_log_dict=None, error_code=None):
    exchange_sent_parameters_logs_db = Exchange_Sent_Parameters_Logs(
        email = contact_email,
        body = errors_to_log_dict,
        status_code = error_code,
    )
    exchange_sent_parameters_logs_db.save()

def handle_requested_data(data):
    custom_data_arr = data['customData']

    for key, value in custom_data_arr.items():

        property_type_to_set = PropertiesService.get_property_type_by_data(value)

        if PropertiesService.is_date(value):
            timezone = pytz.timezone(timezone_conf)
            date_obj = datetime.strptime(value, '%Y-%m-%d')
            aware_date = timezone.localize(date_obj)
            value = EWSDateTime.from_datetime(aware_date)

        contact_email = data['email']
        try:
            edit_field(key, property_type_to_set, value, contact_email)
        except Exception as e:
            return {'status': Exchange_Sent_Parameters_Logs.StatusCode.CRITICAL, 'error': f'{e} + {traceback.format_exc()}'}

    return {'status': Exchange_Sent_Parameters_Logs.StatusCode.OK}

def edit_field(property_name_to_set, property_type_to_set, field_value_to_set, contact_email) -> None:
    errors_to_log_dict = {}

    try:
        # Define the custom field using the DASL and named properties
        if not hasattr(Contact, property_name_to_set):
            class TestDate(ExtendedProperty):
                property_set_id = property_set_id_conf
                property_name = property_name_to_set
                property_type = property_type_to_set

            # Register the extended property with the Contact item
            Contact.register(property_name_to_set, TestDate)




        credentials = Credentials(username = privser_username, password = privser_password)
        account = Account(privser_primary_smtp_address, credentials = credentials, autodiscover = True)

        # Access the public folders root
        public_folders_root = account.public_folders_root

        folder = public_folders_root
        for i in folder_path.split('/'):
            folder = folder / i


        try:
            # contact_item = account.contacts.filter(email_addresses=contact_email)
            # contact_item = folder.filter(display_name = contact_name)
            contact_item = folder.get(email_addresses = contact_email)
        except Exception as e:
            errors_to_log_dict.update({
                'error': f'{contact_email} not found',
            })
            add_to_logs_db(contact_email, errors_to_log_dict, Exchange_Sent_Parameters_Logs.StatusCode.USER_NOT_FOUND)
            return


        old_value_from_ews = getattr(contact_item, property_name_to_set, None)

        setattr(contact_item, property_name_to_set, field_value_to_set)
        contact_item.save(update_fields=[property_name_to_set])

        errors_to_log_dict.update({
            property_name_to_set: {
                'from': old_value_from_ews.strftime('%m-%d-%Y %H:%M:%S') if isinstance(old_value_from_ews, EWSDateTime) else old_value_from_ews,
                'to': field_value_to_set.strftime('%m-%d-%Y %H:%M:%S') if isinstance(field_value_to_set, EWSDateTime) else field_value_to_set,
            }
        })

        contact_deregister_properties([property_name_to_set])
        add_to_logs_db(contact_email, errors_to_log_dict, Exchange_Sent_Parameters_Logs.StatusCode.OK)


    # BaseException
    except Exception as e:
        errors_to_log_dict.update({
            'error': f'{e} + {traceback.format_exc()}',
        })

        add_to_logs_db(contact_email, errors_to_log_dict, Exchange_Sent_Parameters_Logs.StatusCode.CRITICAL)

    finally:
        contact_deregister_properties([property_name_to_set])

def contact_deregister_properties(property_name_arr):
    for property_name in property_name_arr:
        if hasattr(Contact, property_name):
            Contact.deregister(property_name)