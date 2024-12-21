import traceback
from decimal import Decimal
from operator import attrgetter

from background_task import background
from exchangelib import Credentials, Account, Configuration, ExtendedProperty, DELEGATE, Contact
from decouple import config
import pytz
from datetime import datetime, timedelta

from exchangelib.indexed_properties import PhoneNumber, EmailAddress

from core.services.SanitazerService import SanitazerService
from exchange.models import Contacts, Contacts_Prop, Contacts_Prop_Logs, Contacts_Parameters, Request_To_Exchange
from exchange.services.ContactsService import ContactsService
# from exchange.services.PropertiesService import PropertiesService
from privser.models import Custom_Fields

before_time_began = datetime(2000, 1, 1, 0, 0, 0, tzinfo=pytz.UTC)

# timezone_conf = config("TIMEZONE_CONF", default=None)
privser_primary_smtp_address = config("PRIVSER_PRIMARY_SMTP_ADDRESS", default=None)
privser_username = config("PRIVSER_USERNAME", default=None)
privser_password = config("PRIVSER_PASSWORD", default=None)
property_set_id_conf = config("PROPERTY_SET_ID_CONF", default=None)
folder_path = config("FOLDER_PATH", default=None)


ignore_register_property_list = [
    "job_title",
    "given_name",
    "middle_name",
    "surname",
    "display_name",
    # "Driver's License Expiration Date",
    "MobilePhone",
    "Email",
]


class ExchangeService:
    sanitazer_service = SanitazerService()
    get_changes_without_saving = False
    body = {}

    def __init__(self, get_changes_without_saving = False):
        self.contacts_service = ContactsService()
        self.sanitazer_service = SanitazerService()
        self.get_changes_without_saving = get_changes_without_saving
        self.body = {}


    def do_update_from_exchange(self, remove_all = False, from_date: str = None) -> list[str]:
        last_modified_time_from_db = get_last_modified_time_from_db(remove_all, from_date)
        last_modified_contacts = get_last_modified_contacts_by_time(last_modified_time_from_db)
        property_name_arr = contact_register_all_properties()

        list_of_changed_emails = []
        for contact in last_modified_contacts:
            # RUN:
            email = save_last_modified_contact_and_changed_properties(contact, property_name_arr)
            list_of_changed_emails.append(email)

        contact_deregister_properties(property_name_arr)

        return list_of_changed_emails


    def handle_request_to_exchange(self, request_to_exchange: Request_To_Exchange):
        try:
            status_code, errors = self.handle_request_to_exchange_sub(request_to_exchange)
            if not self.get_changes_without_saving:
                request_to_exchange.errors = errors
                request_to_exchange.critical = None
                request_to_exchange.status_code = status_code
                request_to_exchange.save()
        except Exception as e:
            contact_deregister_all_properties()

            status_code = Request_To_Exchange.StatusCode.ERROR
            errors = str(e)
            if not self.get_changes_without_saving:
                request_to_exchange.errors = errors
                request_to_exchange.critical = {"traceback": traceback.format_exc()}
                request_to_exchange.status_code = status_code
                request_to_exchange.save()

        return status_code, errors, self.body




    def handle_request_to_exchange_sub(self, request_to_exchange: Request_To_Exchange):

        data = request_to_exchange.request
        # email = data.get('email')
        email = request_to_exchange.email

        # custom_fields_values = Custom_Fields.objects.all().values("privser_name", "exchange_property__property_name")
        # custom_fields_values = Custom_Fields.objects.select_related("exchange_property").values("privser_name", "exchange_property__property_name")
        custom_fields_values = Custom_Fields.objects.select_related("exchange_property").values(
            "privser_name",
            "exchange_property__property_name",
            "exchange_property__property_type",
            "exchange_property__visibility",
            # "date_time_format",
        )

        lookup = {}
        register_properties_arr = {}
        for field in custom_fields_values:
            if any(field.get("privser_name") in item for item in data):
                if field["exchange_property__visibility"]:
                    lookup[field.get("privser_name")] = {
                        "exchange_property__property_name": field["exchange_property__property_name"],
                        "exchange_property__property_type": field["exchange_property__property_type"],
                        # "date_time_format": field["date_time_format"],
                        "new_value": data.get(field["privser_name"]),
                    }
                    if field.get("exchange_property__property_name") not in ignore_register_property_list:
                        register_properties_arr[field.get("privser_name")] = {
                            "exchange_property__property_name": field["exchange_property__property_name"],
                            "exchange_property__property_type": field["exchange_property__property_type"],
                        }

        # formatted_json = json.dumps(lookup, indent=4)
        # print(formatted_json)
        # exit()


        for data_key, val in register_properties_arr.items():
            self.contact_register_property(val.get("exchange_property__property_name"), val.get("exchange_property__property_type"))

        folder = get_exchange_folder()

        try:
            # contact_item = account.contacts.filter(email_addresses=email)
            # contact_item = folder.filter(display_name = email)
            contact_item = folder.get(email_addresses=email)
        except Exception as e:
            errors = {"Email not found": email}
            status_code = Request_To_Exchange.StatusCode.USER_NOT_FOUND
            return status_code, errors

        # RUN
        status_return_arr = self.handle_lookup(contact_item, lookup, request_to_exchange, email)


        for data_key, val in register_properties_arr.items():
            contact_deregister_properties([val.get("exchange_property__property_name")])

        if Contacts_Prop_Logs.StatusCode.CRITICAL in status_return_arr:
            return Request_To_Exchange.StatusCode.ERROR, {}
        elif Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED in status_return_arr:
            return Request_To_Exchange.StatusCode.ERROR, {}
        elif Contacts_Prop_Logs.StatusCode.SAVE in status_return_arr:
            return Request_To_Exchange.StatusCode.COMPLETED, {}
        elif Contacts_Prop_Logs.StatusCode.IGNORE in status_return_arr:
            return Request_To_Exchange.StatusCode.IGNORE, {}


    def request_to_exchange_find_and_set_status_user_not_found(self, request_to_exchange: Request_To_Exchange) -> None:
        data = request_to_exchange.request
        email = data.get('email')
        folder = get_exchange_folder()

        try:
            folder.get(email_addresses=email)
            request_to_exchange.critical = None
            request_to_exchange.status_code = Request_To_Exchange.StatusCode.IN_PROGRESS
            request_to_exchange.save()
        except Exception as e:
            errors = {"Email not found": email}
            request_to_exchange.errors = errors
            request_to_exchange.critical = None
            request_to_exchange.status_code = Request_To_Exchange.StatusCode.USER_NOT_FOUND
            request_to_exchange.save()


    def handle_lookup(self, contact_item, lookup, request_to_exchange, email):
        status_return_arr = []
        for data_key, val in lookup.items():
            exchange_property__property_name = val.get("exchange_property__property_name")
            new_value = val.get("new_value")



            if exchange_property__property_name == "MobilePhone":
                exchange_property__property_name = "phone_numbers"
                old_value_from_exchange = getattr(contact_item, exchange_property__property_name, None)
                old_value_exclude_current_phone = [phone for phone in old_value_from_exchange if phone.label != "MobilePhone"]
                if new_value:
                    new_value = [
                        PhoneNumber(label="MobilePhone", phone_number=new_value),
                    ]
                    new_value = old_value_exclude_current_phone + new_value
                    new_value.sort(key=attrgetter('label'))
                else:
                    new_value = old_value_exclude_current_phone
                    new_value.sort(key=attrgetter('label'))

            elif exchange_property__property_name == "Email":
                exchange_property__property_name = "email_addresses"
                old_value_from_exchange = getattr(contact_item, exchange_property__property_name, None)
                old_value_exclude_current_email = [email for email in old_value_from_exchange if email.label != "EmailAddress1"]
                if new_value:
                    new_value = [
                        EmailAddress(label="EmailAddress1", email=new_value),
                    ]
                    new_value = old_value_exclude_current_email + new_value
                    new_value.sort(key=attrgetter('label'))
                else:
                    new_value = old_value_exclude_current_email
                    new_value.sort(key=attrgetter('label'))

            elif exchange_property__property_name == "first_name_processed_in_code":
                exchange_property__property_name = "given_name"
                old_value_from_exchange = getattr(contact_item, "given_name", None)

            elif exchange_property__property_name == "last_name_processed_in_code":
                exchange_property__property_name = "surname"
                old_value_from_exchange = getattr(contact_item, "surname", None)



            # Если в названии поля есть phone, то редактируем значение
            # if "phone" in exchange_property__property_name:
            #     old_value_from_exchange = self.sanitazer_service.format_phone_sanitize_to_str(old_value_from_exchange)
            #     new_value = self.sanitazer_service.format_phone_sanitize_to_str(new_value)


            else:
                old_value_from_exchange = getattr(contact_item, exchange_property__property_name, None)

            old_value_from_exchange_sanitized = self.sanitazer_service.normalize_to_str(old_value_from_exchange)
            new_value_sanitized = self.sanitazer_service.normalize_to_str(new_value)
            old_value_from_exchange_sanitized_compare = self.sanitazer_service.normalize_to_str(old_value_from_exchange, output_format="%Y-%m-%d")
            new_value_sanitized_compare = self.sanitazer_service.normalize_to_str(new_value, output_format="%Y-%m-%d")


            if str(old_value_from_exchange_sanitized_compare) != str(new_value_sanitized_compare) and new_value_sanitized_compare is not None:

                try:
                    if val.get("exchange_property__property_type") == Contacts_Prop.TypeChoices.SYSTEM_TIME:
                        new_value_sanitized_for_save_to_exchange = self.sanitazer_service.datetime_str_to_ewsdatetime(new_value_sanitized)
                    elif val.get("exchange_property__property_type") == Contacts_Prop.TypeChoices.DOUBLE:
                        new_value_sanitized_for_save_to_exchange = Decimal(new_value_sanitized)
                    elif val.get("exchange_property__property_type") == Contacts_Prop.TypeChoices.STRING:
                        new_value_sanitized_for_save_to_exchange = str(new_value_sanitized)
                    else:
                        new_value_sanitized_for_save_to_exchange = new_value_sanitized

                    if not self.get_changes_without_saving:
                        # contact_item.phone_numbers.clear()
                        setattr(contact_item, exchange_property__property_name, new_value_sanitized_for_save_to_exchange)
                        contact_item.save(update_fields=[exchange_property__property_name])
                        Contacts_Prop_Logs(
                            email=email,
                            body=
                            {
                                exchange_property__property_name: {
                                    "from": str(old_value_from_exchange_sanitized),
                                    "to--": str(new_value_sanitized),
                                }
                            },
                            request_to_exchange = request_to_exchange,
                            status_code=Contacts_Prop_Logs.StatusCode.SAVE,
                        ).save()
                    self.body[exchange_property__property_name] = {
                        "from": str(old_value_from_exchange_sanitized),
                        "to--": str(new_value_sanitized),
                        "status": Contacts_Prop_Logs.StatusCode.SAVE.label,
                    }
                    status_return_arr.append(Contacts_Prop_Logs.StatusCode.SAVE)
                except Exception as e:
                    if not self.get_changes_without_saving:
                        Contacts_Prop_Logs(
                            email=email,
                            body=
                            {
                                exchange_property__property_name: str(e)
                            },
                            critical={"traceback": traceback.format_exc()},
                            request_to_exchange=request_to_exchange,
                            status_code=Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED,
                        ).save()
                    self.body[exchange_property__property_name] = {
                        "error": str(e),
                        "status": Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED.label,
                    }
                    status_return_arr.append(Contacts_Prop_Logs.StatusCode.FIELD_WAS_NOT_UPDATED)
            else:
                if not self.get_changes_without_saving:
                    Contacts_Prop_Logs(
                        email=email,
                        body=
                        {
                            exchange_property__property_name: {
                                "from": str(old_value_from_exchange_sanitized),
                                "to--": str(new_value_sanitized),
                            }
                        },
                        request_to_exchange=request_to_exchange,
                        status_code=Contacts_Prop_Logs.StatusCode.IGNORE,
                    ).save()
                # self.body[exchange_property__property_name] = {
                #     "from": str(old_value_from_exchange_sanitized),
                #     "to--": str(new_value_sanitized),
                #     "status": Contacts_Prop_Logs.StatusCode.IGNORE.label,
                # }
                status_return_arr.append(Contacts_Prop_Logs.StatusCode.IGNORE)
        return status_return_arr


    def contact_register_property(self, property_name_to_set, property_type_to_set):
        if not hasattr(Contact, property_name_to_set):
            class ContactRegisterExtendedProperty(ExtendedProperty):
                property_set_id = property_set_id_conf
                property_name = property_name_to_set
                property_type = property_type_to_set

            Contact.register(property_name_to_set, ContactRegisterExtendedProperty)
        return

    @staticmethod
    def fetch_request_to_exchange_by_status_and_set_not_found():
        request_to_exchange_db = Request_To_Exchange.objects.filter(status_code__in=[0])
        for request_to_exchange_i in request_to_exchange_db:
            ExchangeService.request_to_exchange_update_statuses_to_user_not_found(request_to_exchange_i.id)

    @staticmethod
    @background(schedule=5)
    def request_to_exchange_update_statuses_to_user_not_found(request_to_exchange_id):
        request_to_exchange_db = Request_To_Exchange.objects.get(id=request_to_exchange_id)

        exchange_service = ExchangeService()
        exchange_service.request_to_exchange_find_and_set_status_user_not_found(request_to_exchange_db)

        print(f"Request {request_to_exchange_db.id} done.")

def contact_register_all_properties():
    contacts_prop_db = Contacts_Prop.objects.filter(visibility=True)

    property_name_arr = []
    for c_prop_i in contacts_prop_db:
        property_name_str = c_prop_i.property_name
        property_type_str = c_prop_i.property_type
        property_set_id_str = property_set_id_conf
        # property_set_id_str = c_prop_i.property_set_id #from DB

        if property_name_str not in ignore_register_property_list:
            property_name_arr.append(property_name_str)

            if not hasattr(Contact, property_name_str):
                class CustomExtendedProperty(ExtendedProperty):
                    property_set_id = property_set_id_str
                    # property_tag = 0x881A001F
                    property_name = property_name_str
                    property_type = property_type_str

                Contact.register(property_name_str, CustomExtendedProperty)

    return property_name_arr

def contact_deregister_all_properties():
    contacts_prop_db = Contacts_Prop.objects.filter(visibility=True)
    for c_prop_i in contacts_prop_db:
        contact_deregister_properties(c_prop_i.property_name)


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
            Contacts.objects.all().delete()
            last_modified_time_from_db = before_time_began
        else:
            last_modified_time_from_db = Contacts.objects.latest("last_modified_time").last_modified_time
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

def save_last_modified_contact_and_changed_properties(contact, property_name_arr) -> str:
    str_from_last_modified_time_EWSDateTime = contact.last_modified_time.strftime("%Y-%m-%d %H:%M:%S")
    last_modified_time_datetime = datetime.strptime(str_from_last_modified_time_EWSDateTime, "%Y-%m-%d %H:%M:%S").replace(tzinfo=pytz.UTC)

    try:
        contact_email = contact.email_addresses[0].email
    except Exception as e:
        # str(contact.email_addresses)
        # print("Cant get Email[0].email")
        # print(contact.email_addresses)
        return f"ERROR: Exchange c.id - {contact.id}, display_name = {contact.display_name}"

    print(contact_email)

    # get_or_create Contacts object
    contacts_obj, created = Contacts.objects.get_or_create(
        contact_id = contact.id,
        email = contact_email,
        defaults = {
            "contact_id": contact.id,
            "email": contact_email,
            "last_modified_time": last_modified_time_datetime
        }
    )

    prop_name_arr = property_name_arr.copy()

    new_properties_from_aws_arr = {}
    current_properties_in_db_arr = {}
    prop_name_arr.append("MobilePhone")
    prop_name_arr.append("Email")
    prop_name_arr.append("job_title")
    prop_name_arr.append("given_name")
    prop_name_arr.append("middle_name")
    prop_name_arr.append("surname")
    prop_name_arr.append("display_name")
    for property_name_str in prop_name_arr:

        if property_name_str == "MobilePhone":
            new_value = getattr(contact, "phone_numbers", None)
            if new_value:
                new_value = next(
                    (phone.phone_number for phone in new_value if phone.label == 'MobilePhone'),
                    None
                )
            else:
                new_value = None

        elif property_name_str == "Email":
            new_value = getattr(contact, "email_addresses", None)
            if new_value:
                new_value = next(
                    (email.email for email in new_value if email.label == 'EmailAddress1'),
                    None
                )
            else:
                new_value = None

        # elif property_name_str == "MobilePhone":

        else:
            new_value = getattr(contact, property_name_str, None)


        new_value = ExchangeService.sanitazer_service.normalize_to_str(new_value, output_format="%Y-%m-%d %H:%M:%S")

        if new_value is not None:
            new_value = str(new_value)


        contacts_parameters_obj, created = Contacts_Parameters.objects.get_or_create(
            name=property_name_str,
            contacts=contacts_obj,
            defaults = {
                "name": property_name_str,
                "value": new_value,
                "contacts": contacts_obj
            }
        )
        if created:
            current_properties_in_db_arr[property_name_str] = None
        else:
            current_properties_in_db_arr[property_name_str] = contacts_parameters_obj.value
            contacts_parameters_obj.value = new_value
            contacts_parameters_obj.save()

        new_properties_from_aws_arr[property_name_str] = new_value


    diff_properties = {}
    for key in current_properties_in_db_arr.keys() & new_properties_from_aws_arr.keys():
        if current_properties_in_db_arr[key] != new_properties_from_aws_arr[key]:
            diff_properties[key] = new_properties_from_aws_arr[key]

    changed_properties_new = contacts_obj.changed_properties | diff_properties

    contacts_obj.changed_properties = changed_properties_new

    if changed_properties_new and len(changed_properties_new) > 0:
        contacts_obj.status_code = Contacts.StatusCode.IN_PROGRESS
    contacts_obj.last_modified_time = last_modified_time_datetime
    contacts_obj.last_modified_name = contact.last_modified_name
    contacts_obj.save()

    del prop_name_arr, current_properties_in_db_arr, new_properties_from_aws_arr

    return contact_email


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
