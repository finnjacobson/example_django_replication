from dateutil.parser import parse
import pytz
from exchangelib import EWSDateTime
from decouple import config

timezone_conf = config("TIMEZONE_CONF", default=None)

class SanitazerService:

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
    def format_datetime_str_to_str(input_string, output_format="%Y-%m-%d %H:%M:%S"):
        if input_string is None or input_string == "":
            return None
        try:
            parsed_date = parse(input_string)
            return parsed_date.strftime(output_format)
        except ValueError as e:
            return input_string

    @staticmethod
    def datetime_str_to_ewsdatetime(input_string):
        timezone = pytz.timezone(timezone_conf)
        aware_date = timezone.localize(input_string)
        return EWSDateTime.from_datetime(aware_date)