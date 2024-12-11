#TODO
# вынести сюда NEW class TestDate(ExtendedProperty)
# ...
from datetime import datetime

from exchangelib import EWSDateTime


class ContactsService:

    @staticmethod
    def get_contact_folder(value):
        return False

    @staticmethod
    def format_ewsdatetime_as_naive_utc_or_sanitize_to_str(value) -> str or None:
        if isinstance(value, EWSDateTime):
            naive_utc = value.astimezone(tz=None).replace(tzinfo=None)
            return naive_utc.strftime('%Y-%m-%d %H:%M:%S')
        else:
            if value is None or value == '':
                return None
            elif isinstance(value, str):
                return value.strip()
            return str(value).strip()
