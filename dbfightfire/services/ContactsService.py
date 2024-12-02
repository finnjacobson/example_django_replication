#TODO
# вынести сюда NEW class TestDate(ExtendedProperty)
# get_contact_folder
# credentials = Credentials(username=privser_username, password=privser_password)
# ...
from datetime import datetime

class ContactsService:

    @staticmethod
    def get_contact_folder(value):
        return False

    @staticmethod
    def sanitize_value(value, date_time_format = None):
        value = str(value) if value is not None else ''

        if date_time_format and value:
            value = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
            value = value.strftime(date_time_format)

        return None if value == '' else value
