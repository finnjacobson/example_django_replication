from django.db import connection
from exchangelib import Credentials, Account, Configuration, ExtendedProperty, DELEGATE, Contact
from decouple import config
import pytz
from datetime import datetime, timedelta

from dbfightfire.models import Contacts_EWS, Contacts_EWS_Properties
from dbfightfire.services.PropertiesService import PropertiesService

before_time_began = datetime(2000, 1, 1, 0, 0, 0, tzinfo=pytz.UTC)

timezone_conf = config('TIMEZONE_CONF', default=None)
privser_primary_smtp_address = config('PRIVSER_PRIMARY_SMTP_ADDRESS', default=None)
privser_username = config('PRIVSER_USERNAME', default=None)
privser_password = config('PRIVSER_PASSWORD', default=None)
property_set_id_conf = config('PROPERTY_SET_ID_CONF', default=None)
folder_path = config('FOLDER_PATH', default=None)

class EWSService:

    def do_update_from_ews(self, remove_all = False, from_date: str = None) -> list[str]:
        try:
            if remove_all:
                with connection.cursor() as cursor:
                    Contacts_EWS.objects.all().delete()
                    # query = "delete from dbfightfire_contacts_ews"
                    # cursor.execute(query)
                last_modified_time_from_db = before_time_began
            else:
                last_modified_time_from_db = Contacts_EWS.objects.latest('last_modified_time').last_modified_time
        except Exception:
            last_modified_time_from_db = before_time_began

        if from_date:
            last_modified_time_from_db = datetime.strptime(from_date, '%Y-%m-%d %H:%M:%S')
            last_modified_time_from_db = pytz.UTC.localize(last_modified_time_from_db)

        property_name_arr = contact_register_properties()
        last_modified_contacts = get_last_modified_contacts_by_time(last_modified_time_from_db)

        list_of_changed_emails = []
        for contact in last_modified_contacts:
            # RUN: save_last_modified_contact_to_db
            email = save_last_modified_contact_to_db(contact, property_name_arr)
            list_of_changed_emails.append(email)
        contact_deregister_properties(property_name_arr)

        return list_of_changed_emails

def contact_register_properties():
    contacts_ews_properties_db = Contacts_EWS_Properties.objects.filter(visibility=True)

    property_name_arr = []
    for c_prop_i in contacts_ews_properties_db:
        property_name_str = c_prop_i.property_name
        property_type_str = c_prop_i.property_type
        property_set_id_str = property_set_id_conf
        # property_set_id_str = c_prop_i.property_set_id #from DB
        property_name_arr.append(property_name_str)

        if not hasattr(Contact, property_name_str):
            class CustomExtendedProperty(ExtendedProperty):
                property_set_id = property_set_id_str
                # property_tag = 0x881A001F
                property_name = property_name_str
                property_type = property_type_str

            Contact.register(property_name_str, CustomExtendedProperty)

    return property_name_arr

def contact_deregister_properties(property_name_arr):
    for property_name in property_name_arr:
        if hasattr(Contact, property_name):
            Contact.deregister(property_name)

def get_last_modified_contacts_by_time(datetime_after):
    # TODO We do this because the EWS gives us the object without microseconds. And when we ask him to give us everything that is older, he constantly gives us this object.
    datetime_after_plus_one = datetime_after + timedelta(seconds=1)

    credentials = Credentials(username=privser_username, password=privser_password)
    configuration = Configuration(server=privser_primary_smtp_address, credentials=credentials)

    account = Account(
        primary_smtp_address=privser_primary_smtp_address,
        credentials=credentials,
        config=configuration,
        autodiscover=True,
        access_type=DELEGATE
    )

    public_folders_root = account.public_folders_root
    folder = public_folders_root
    for i in folder_path.split('/'):
        folder = folder / i


    # We will always update here, and we will transfer “Exchange Sync” to sending changes via API
    # contacts = folder.filter(last_modified_time__gt = datetime_after_plus_one).exclude(last_modified_name='Exchange Sync')
    contacts = folder.filter(last_modified_time__gt = datetime_after_plus_one).order_by('last_modified_time')

    return contacts

def save_last_modified_contact_to_db(contact, property_name_arr) -> str:
    str_from_last_modified_time_EWSDateTime = contact.last_modified_time.strftime('%Y-%m-%d %H:%M:%S')
    last_modified_time_datetime = datetime.strptime(str_from_last_modified_time_EWSDateTime, '%Y-%m-%d %H:%M:%S').replace(tzinfo=pytz.UTC)

    #TODO
    attr = get_some_attributes_from_contact(contact)

    try:
        contact_email = contact.email_addresses[0].email
    except Exception as e:
        contact_email = str(e)

    # get_or_create Contacts_EWS object
    obj, created = Contacts_EWS.objects.get_or_create(
        contact_id = contact.id,
        email = contact_email,
        defaults = {
            'contact_id': contact.id,
            'email': contact_email,
            'last_modified_time': last_modified_time_datetime
        }
    )

    current_properties_in_db_arr = obj.properties
    new_properties_from_aws_arr = {}
    for property_name_str in property_name_arr:
        new_value = getattr(contact, property_name_str, None)
        new_properties_from_aws_arr[property_name_str] = new_value

    new_properties_from_aws_arr = new_properties_from_aws_arr | attr

    for property_name_str, new_value in new_properties_from_aws_arr.items():
        if PropertiesService.get_property_type_by_data(new_value) == PropertiesService.TYPE_EWSDATETIME:
            new_value = new_value.strftime('%Y-%m-%d %H:%M:%S')
            new_properties_from_aws_arr[property_name_str] = new_value

    diff_properties = {}
    for key in current_properties_in_db_arr.keys() & new_properties_from_aws_arr.keys():
        if current_properties_in_db_arr[key] != new_properties_from_aws_arr[key]:
            diff_properties[key] = new_properties_from_aws_arr[key]

    changed_properties_new = obj.changed_properties | diff_properties

    obj.contact_id = contact.id
    obj.email = contact_email
    obj.properties = new_properties_from_aws_arr
    obj.changed_properties = changed_properties_new

    if changed_properties_new and len(changed_properties_new) > 0:
        obj.status_code = Contacts_EWS.StatusCode.IN_PROGRESS
    obj.last_modified_time = last_modified_time_datetime
    obj.last_modified_name = contact.last_modified_name
    obj.save()

    # Only for logs
    # SetMyLogsService.setData({'UpdateFromEWS': {'email': contact_email}, 'date': last_modified_time_datetime}, force=True)

    return contact_email

def get_some_attributes_from_contact(contact):
    attr = {}
    
    try:
        job_title = contact.job_title
    except Exception as e:
        job_title = str(e)
        
    try:
        phone_number = contact.phone_numbers[0].phone_number
    except Exception as e:
        phone_number = str(e)
        
    attr['job_title'] = job_title
    attr['phone_number'] = phone_number
    
    return attr
