import re

from exchangelib import EWSDateTime

class ContactsService:
    @staticmethod
    def format_ewsdatetime_as_naive_utc_or_sanitize_to_str(value) -> str or None:
        if isinstance(value, EWSDateTime):
            naive_utc = value.astimezone(tz=None).replace(tzinfo=None)
            return naive_utc.strftime("%Y-%m-%d %H:%M:%S")
        else:
            if value is None or value == "":
                return None
            elif isinstance(value, str):
                return value.strip()
            return str(value).strip()

    @staticmethod
    def format_ewsdatetime_as_naive_utc_or_sanitize(value, sanitize: bool = False) -> str or None:
        if isinstance(value, EWSDateTime):
            naive_utc = value.astimezone(tz=None).replace(tzinfo=None)
            return naive_utc.strftime("%Y-%m-%d %H:%M:%S")
        else:
            if value is None or value == "":
                return None
            if sanitize:
                if isinstance(value, str):
                    return value.strip()
                return str(value).strip()
            else:
                return value

    @staticmethod
    def format_phone_sanitize_to_str(value) -> str or None:
        if value is None:
            return None
        value = re.sub(r"[\s\-\(\)\+]", "", value)
        return value if value else None
