from exchangelib import Credentials, Account, Configuration, ExtendedProperty, DELEGATE, Contact
from decouple import config
import pytz
from datetime import datetime, timedelta
from exchangelib import EWSDateTime
import traceback

from exchangelib.indexed_properties import PhoneNumber

from exchange.models import Exchange_Contacts, Exchange_Contacts_Prop, Exchange_Contacts_Prop_Logs
from exchange.services.ContactsService import ContactsService
from exchange.services.PropertiesService import PropertiesService

before_time_began = datetime(2000, 1, 1, 0, 0, 0, tzinfo=pytz.UTC)

timezone_conf = config("TIMEZONE_CONF", default=None)
privser_primary_smtp_address = config("PRIVSER_PRIMARY_SMTP_ADDRESS", default=None)
privser_username = config("PRIVSER_USERNAME", default=None)
privser_password = config("PRIVSER_PASSWORD", default=None)
property_set_id_conf = config("PROPERTY_SET_ID_CONF", default=None)
folder_path = config("FOLDER_PATH", default=None)


class ExchangeEditFieldsService:
    def __init__(self):
        self.contacts_service = ContactsService()


    def contact_register_property(self, property_name_to_set, field_value_to_set):


        try:
            exchange_contacts_prop = Exchange_Contacts_Prop.objects.get(property_name=property_name_to_set)
            if not hasattr(Contact, property_name_to_set):
                property_type_to_set = PropertiesService.get_property_type_by_data(field_value_to_set)
                class TestDate(ExtendedProperty):
                    property_set_id = property_set_id_conf
                    property_name = property_name_to_set
                    property_type = property_type_to_set

                Contact.register(property_name_to_set, TestDate)
            return exchange_contacts_prop
        except Exchange_Contacts_Prop.DoesNotExist:
            # TODO записать лог в бд
            return None
            print('NNOOOO')






    def handle_data(self, data):

        email = data["email"]
        llld = data["Last Login LD"]

        exchange_contacts_prop_db_arr = []
        for property_name_to_set, field_value_to_set in data.items():
            exchange_contacts_prop_db = self.contact_register_property(property_name_to_set, field_value_to_set)
            if exchange_contacts_prop_db:
                exchange_contacts_prop_db_arr.append(exchange_contacts_prop_db)



        folder = get_exchange_folder()

        try:
            # contact_item = account.contacts.filter(email_addresses=email)
            # contact_item = folder.filter(display_name = email)
            contact_item = folder.get(email_addresses=email)
        except Exception as e:
            add_to_logs_db(email, {"error": f"{email} not found"}, Exchange_Contacts_Prop_Logs.StatusCode.USER_NOT_FOUND)
            return

        for exchange_contacts_prop_db_i in exchange_contacts_prop_db_arr:
            old_value_from_exchange = getattr(contact_item, exchange_contacts_prop_db_i.property_name, None)
            old_value_from_exchange_sanitized = self.contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(
                old_value_from_exchange)

            print("name: ", exchange_contacts_prop_db_i.property_name)
            print("val: ", old_value_from_exchange_sanitized)
            print("___")




        exit()





        return 'good'




    def edit_field(self, property_name_to_set, field_value_to_set, contact_email) -> None:
        property_name_main_list = [
            "job_title",
            "Driver's License Expiration Date",
            "MobilePhone",
        ]
        if property_name_to_set in property_name_main_list:
            self.edit_main_field(property_name_to_set, field_value_to_set, contact_email)
            return



        errors_to_log_dict = {}
        property_type_to_set = PropertiesService.get_property_type_by_data(field_value_to_set)

        try:
            # Define the custom field using the DASL and named properties
            if not hasattr(Contact, property_name_to_set):
                class TestDate(ExtendedProperty):
                    property_set_id = property_set_id_conf
                    property_name = property_name_to_set
                    property_type = property_type_to_set

                # Register the extended property with the Contact item
                Contact.register(property_name_to_set, TestDate)

            folder = get_exchange_folder()

            try:
                # contact_item = account.contacts.filter(email_addresses=contact_email)
                # contact_item = folder.filter(display_name = contact_name)
                contact_item = folder.get(email_addresses=contact_email)
            except Exception as e:
                errors_to_log_dict.update({
                    "error": f"{contact_email} not found",
                })
                add_to_logs_db(contact_email, errors_to_log_dict, Exchange_Contacts_Prop_Logs.StatusCode.USER_NOT_FOUND)
                return

            old_value_from_exchange = getattr(contact_item, property_name_to_set, None)
            old_value_from_exchange_sanitized = self.contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(old_value_from_exchange)

            is_date, date_obj = PropertiesService.parse_date(field_value_to_set)
            if is_date:
                timezone = pytz.timezone(timezone_conf)
                aware_date = timezone.localize(date_obj)
                field_value_to_set = EWSDateTime.from_datetime(aware_date)


            field_value_to_set_sanitized = self.contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(field_value_to_set)

            if old_value_from_exchange_sanitized != field_value_to_set_sanitized:
                status_code = Exchange_Contacts_Prop_Logs.StatusCode.SAVE

                # TODO если это не аттрибут, а главный параметр
                setattr(contact_item, property_name_to_set, field_value_to_set)
                contact_item.save(update_fields=[property_name_to_set])
            else:
                status_code = Exchange_Contacts_Prop_Logs.StatusCode.IGNORE


            errors_to_log_dict.update({
                property_name_to_set: {
                    "from": old_value_from_exchange_sanitized,
                    "to": field_value_to_set_sanitized,
                }
            })

            contact_deregister_properties([property_name_to_set])
            add_to_logs_db(contact_email, errors_to_log_dict, status_code)


        # BaseException
        except Exception as e:
            errors_to_log_dict.update({
                "error": f"{e} + {traceback.format_exc()}",
            })

            add_to_logs_db(contact_email, errors_to_log_dict, Exchange_Contacts_Prop_Logs.StatusCode.CRITICAL)

        finally:
            contact_deregister_properties([property_name_to_set])

    # ужасное дерьмо!!!
    def edit_main_field(self, property_name_to_set, field_value_to_set, contact_email) -> None:
        errors_to_log_dict = {}

        if property_name_to_set == "MobilePhone":
            property_name_to_set = "phone_numbers"
            field_value_to_set = [
                    PhoneNumber(label="MobilePhone", phone_number=field_value_to_set),
                ]
                # email_addresses = [
                #     EmailAddress(label="EmailAddress1", email="test@test.si"),
                #     EmailAddress(label="EmailAddress2", email="test2@test.si"),
                # ],
                # physical_addresses = [
                #     PhysicalAddress(
                #         label="Home",
                #         street="Test 30",
                #         city="TestCity",
                #         country="TestCountry",
                #         zipcode="8237",
                #     )
                # ],
        # elif property_name_to_set == "job_title":





        try:

            folder = get_exchange_folder()

            try:
                # contact_item = account.contacts.filter(email_addresses=contact_email)
                # contact_item = folder.filter(display_name = contact_name)
                contact_item = folder.get(email_addresses=contact_email)
            except Exception as e:
                errors_to_log_dict.update({
                    "error": f"{contact_email} not found",
                })
                add_to_logs_db(contact_email, errors_to_log_dict, Exchange_Contacts_Prop_Logs.StatusCode.USER_NOT_FOUND)
                return

            old_value_from_exchange = getattr(contact_item, property_name_to_set, None)
            old_value_from_exchange_sanitized = self.contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(old_value_from_exchange)
            field_value_to_set_sanitized = self.contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(field_value_to_set)

            if "phone" in property_name_to_set:
                old_value_from_exchange_sanitized = self.contacts_service.format_phone_sanitize_to_str(old_value_from_exchange_sanitized)
                field_value_to_set_sanitized = self.contacts_service.format_phone_sanitize_to_str(field_value_to_set_sanitized)

            if old_value_from_exchange_sanitized != field_value_to_set_sanitized:
                status_code = Exchange_Contacts_Prop_Logs.StatusCode.SAVE
                setattr(contact_item, property_name_to_set, field_value_to_set)
                contact_item.save(update_fields=[property_name_to_set])
            else:
                status_code = Exchange_Contacts_Prop_Logs.StatusCode.IGNORE


            errors_to_log_dict.update({
                property_name_to_set: {
                    "from": old_value_from_exchange_sanitized,
                    "to": field_value_to_set_sanitized,
                }
            })

            add_to_logs_db(contact_email, errors_to_log_dict, status_code)


        # BaseException
        except Exception as e:
            errors_to_log_dict.update({
                "error": f"{e} + {traceback.format_exc()}",
            })

            add_to_logs_db(contact_email, errors_to_log_dict, Exchange_Contacts_Prop_Logs.StatusCode.CRITICAL)


def contact_register_properties():
    exchange_contacts_prop_db = Exchange_Contacts_Prop.objects.filter(visibility=True)

    property_name_arr = []
    for c_prop_i in exchange_contacts_prop_db:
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


def get_exchange_account():
    credentials = Credentials(username=privser_username, password=privser_password)
    configuration = Configuration(server=privser_primary_smtp_address, credentials=credentials)
    account = Account(
        primary_smtp_address=privser_primary_smtp_address,
        credentials=credentials,
        config=configuration,
        autodiscover=True,
        access_type=DELEGATE
    )

    return account

def get_exchange_folder():
    account = get_exchange_account()
    public_folders_root = account.public_folders_root
    folder = public_folders_root
    for i in folder_path.split("/"):
        folder = folder / i
    return folder

def get_last_modified_time_from_db(remove_all=False, from_date: str = None):
    try:
        if remove_all:
            Exchange_Contacts.objects.all().delete()
            last_modified_time_from_db = before_time_began
        else:
            last_modified_time_from_db = Exchange_Contacts.objects.latest("last_modified_time").last_modified_time
    except Exception:
        last_modified_time_from_db = before_time_began

    if from_date:
        last_modified_time_from_db = datetime.strptime(from_date, "%Y-%m-%d %H:%M:%S")
        last_modified_time_from_db = pytz.UTC.localize(last_modified_time_from_db)

    return last_modified_time_from_db

def contact_deregister_properties(property_name_arr):
    for property_name in property_name_arr:
        if hasattr(Contact, property_name):
            Contact.deregister(property_name)

def get_last_modified_contacts_by_time(datetime_after):
    # TODO We do this because the Exchange gives us the object without microseconds. And when we ask him to give us everything that is older, he constantly gives us this object.
    datetime_after_plus_one = datetime_after + timedelta(seconds=1)

    folder = get_exchange_folder()

    # We will always update here, and we will transfer “Exchange Sync” to sending changes via API
    # contacts = folder.filter(last_modified_time__gt = datetime_after_plus_one).order_by("last_modified_time").exclude(last_modified_name="Exchange Sync")
    contacts = folder.filter(last_modified_time__gt = datetime_after_plus_one).order_by("last_modified_time")

    return contacts

def save_last_modified_contact_to_db(contact, property_name_arr) -> str:
    str_from_last_modified_time_EWSDateTime = contact.last_modified_time.strftime("%Y-%m-%d %H:%M:%S")
    last_modified_time_datetime = datetime.strptime(str_from_last_modified_time_EWSDateTime, "%Y-%m-%d %H:%M:%S").replace(tzinfo=pytz.UTC)
    #TODO
    attr = get_some_attributes_from_contact(contact)

    try:
        contact_email = contact.email_addresses[0].email
    except Exception as e:
        contact_email = str(e)

    contacts_service = ContactsService()
    new_properties_from_aws_arr = {}
    for property_name_str in property_name_arr:
        new_value = getattr(contact, property_name_str, None)
        new_value = contacts_service.format_ewsdatetime_as_naive_utc_or_sanitize_to_str(new_value)
        new_properties_from_aws_arr[property_name_str] = new_value

    new_properties_from_aws_arr = new_properties_from_aws_arr | attr


    # get_or_create Exchange_Contacts object
    obj, created = Exchange_Contacts.objects.get_or_create(
        contact_id = contact.id,
        email = contact_email,
        defaults = {
            "contact_id": contact.id,
            "email": contact_email,
            "last_modified_time": last_modified_time_datetime
        }
    )

    current_properties_in_db_arr = obj.properties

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
        obj.status_code = Exchange_Contacts.StatusCode.IN_PROGRESS
    obj.last_modified_time = last_modified_time_datetime
    obj.last_modified_name = contact.last_modified_name
    obj.save()

    return contact_email

def get_some_attributes_from_contact(contact):
    attr = {}

    attr["job_title"] = contact.job_title

    for i in contact.phone_numbers:
        attr[i.label] = i.phone_number

    for i in contact.email_addresses:
        attr[i.label] = i.email


    """
    subject="Dmyt Svie - Dust Busters Plus, LLC",
    sensitivity="Normal",
    text_body="\r\n\r\n",
    body="<html>\r\n<head>\r\n<meta http-equiv="Content-Type" content="text/html; charset=utf-8">\r\n<meta name="Generator" content="Microsoft Exchange Server">\r\n<!-- converted from rtf -->\r\n<style><!-- .EmailQuote { margin-left: 1pt; padding-left: 4pt; border-left: #800000 2px solid; } --></style>\r\n</head>\r\n<body>\r\n<font face="Calibri" size="2"><span style="font-size:11pt;">\r\n<div>&nbsp;</div>\r\n<div>&nbsp;</div>\r\n</span></font>\r\n</body>\r\n</html>\r\n",
    attachments=[],
    datetime_received=EWSDateTime(2024, 11, 25, 19, 58, 30, tzinfo=EWSTimeZone(key="UTC")),
    size=7721,
    importance="Normal",
    is_submitted=False,
    is_draft=False,
    is_from_me=False,
    is_resend=False,
    is_unmodified=False,
    datetime_sent=EWSDateTime(2024, 11, 25, 19, 58, 30, tzinfo=EWSTimeZone(key="UTC")),
    datetime_created=EWSDateTime(2024, 11, 25, 19, 59, 24, tzinfo=EWSTimeZone(key="UTC")),
    reminder_is_set=False,
    reminder_minutes_before_start=0,
    has_attachments=False,
    Driver's License Expiration Date="5/6/2025",
    culture="en-US",
    effective_rights=EffectiveRights(create_associated=False, create_contents=False, create_hierarchy=False, delete=False, modify=True, read=True, view_private_items=False),
    last_modified_name="Exchange Sync",
    last_modified_time=EWSDateTime(2024, 12, 4, 6, 29, 53, tzinfo=EWSTimeZone(key="UTC")),
    is_associated=False,
    web_client_read_form_query_string="https://mail.privser.com/owa?ItemID=AQIARgAAAxpEc5CqZhHNm8gAqgAvxFoJAPLvDoDoxYxMqFCoMzsBEqUAAAHG5kMAAADy7w6A6MWMTKhQqDM7ARKlAAYBzq84AAAALgAAAxpEc5CqZhHNm8gAqgAvxFoDAPLvDoDoxYxMqFCoMzsBEqUAAAHG5kMAAAA%3D&exvsurl=1&viewmodel=PersonaCardViewModelFactory",
    conversation_id=ConversationId(id="AAQkAGNiZTMxOWU0LWNlMGMtNDk0Yy04N2ExLWMyMTM3YzAyNDdiZAAQAEKgpYbJc0skr4CAHWu131k=", changekey=None),
    file_as="Svie, Dmytro",
    file_as_mapping="LastCommaFirst",
    display_name="Dmo Svi",
    given_name="Dmytro",
    initials="D.S.",
    complete_name=CompleteName(title=None, first_name="Dmytro", middle_name=None, last_name="Svi", suffix=None, initials="D.S.", full_name="Dmy Sviei", nickname=None, yomi_first_name=None, yomi_last_name=None),
    company_name="Dust Busters Plus, LLC",
    email_addresses=[EmailAddress(label="EmailAddress1", email="dmyi@gml.cm")],
    phone_numbers=[PhoneNumber(label="MobilePhone", phone_number="(541) 514-9017")],
    im_addresses=[ImAddress(label="ImAddress1", im_address=None)],
    job_title="Administrative Staff",
    postal_address_index="None",
    surname="Svi"
    """

    return attr

# save to DB
def add_to_logs_db(contact_email=None, errors_to_log_dict=None, error_code=None):
    if errors_to_log_dict is None:
        errors_to_log_dict = {}
    exchange_contacts_prop_logs_db = Exchange_Contacts_Prop_Logs(
        email = contact_email,
        body = errors_to_log_dict,
        status_code = error_code,
    )
    exchange_contacts_prop_logs_db.save()