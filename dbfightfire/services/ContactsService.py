#TODO
# вынести сюда NEW class TestDate(ExtendedProperty)
# get_contact_folder
# credentials = Credentials(username=privser_username, password=privser_password)
# ...

class ContactsService:

    @staticmethod
    def get_contact_folder(value):
        return False

    @staticmethod
    def sanitize_value(value):
        value = str(value) if value is not None else ''
        return None if value == '' else value
