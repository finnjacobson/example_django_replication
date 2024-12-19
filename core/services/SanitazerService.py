import re

from dateutil.parser import parse
from datetime import datetime
from exchangelib import EWSDateTime, EWSTimeZone

class SanitazerService:

    @staticmethod
    def normalize_to_str(value, output_format="%Y-%m-%d %H:%M:%S", sanitize: bool = False) -> str or None:
        value = SanitazerService.format_ewsdatetime_as_naive_utc_or_sanitize(value, sanitize)
        value = SanitazerService.format_datetime_str_to_str(value, output_format)
        return value


    @staticmethod
    def format_ewsdatetime_as_naive_utc_or_sanitize(value, sanitize: bool = False) -> str or None:
        if isinstance(value, EWSDateTime):
            local_tz = EWSTimeZone.localzone()
            utc_time = EWSDateTime(
                year=value.year,
                month=value.month,
                day=value.day,
                hour=value.hour,
                minute=value.minute,
                second=value.second,
                tzinfo=EWSTimeZone('UTC')
            )
            localized_time = utc_time.astimezone(local_tz)
            result = localized_time.strftime("%Y-%m-%d %H:%M:%S")
            return result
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
        except Exception as e:
            return input_string


    @staticmethod
    def datetime_str_to_ewsdatetime(input_string):
        if input_string is None or input_string == "":
            return None
        naive_datetime = datetime.strptime(input_string, "%Y-%m-%d %H:%M:%S")

        utc_tz = EWSTimeZone.localzone()

        ews_datetime = EWSDateTime(
            year=naive_datetime.year,
            month=naive_datetime.month,
            day=naive_datetime.day,
            hour=naive_datetime.hour,
            minute=naive_datetime.minute,
            second=naive_datetime.second,
            tzinfo=utc_tz
        )
        return ews_datetime

        # было так
        # timezone = pytz.timezone(timezone_conf)
        # aware_date = timezone.localize(input_string)
        # return EWSDateTime.from_datetime(aware_date)

    @staticmethod
    def format_phone_sanitize_to_str(value) -> str or None:
        if value is None:
            return None
        value = re.sub(r"[\s\-\(\)\+]", "", value)
        return value if value else None