import re

from dateutil.parser import parse
from datetime import datetime

from django.utils.timezone import make_aware
from exchangelib import EWSDateTime, EWSTimeZone

class SanitazerService:

    @staticmethod
    def normalize_to_str_or_none(value, output_format="%Y-%m-%d %H:%M:%S", sanitize: bool = False) -> str or None:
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
            if localized_time.year > 3000:
                return None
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
    def format_datetime_str_to_str(input_string, output_format):
        if input_string is None or input_string == "":
            return None
        try:
            pattern = r"(\d{4}[-/](0?[1-9]|1[0-2])[-/](0?[1-9]|[12][0-9]|3[01])|(0?[1-9]|[12][0-9]|3[01])[-/](0?[1-9]|1[0-2])[-/]\d{4}|(0?[1-9]|1[0-2])[-/](0?[1-9]|[12][0-9]|3[01])[-/]\d{4})"

            match = re.search(pattern, input_string)
            if match:
                parsed_date = parse(input_string, fuzzy=False)
                return parsed_date.strftime(output_format)
            else:
                return input_string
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

    @staticmethod
    def datetime_str_to_datetime(input_string):
        if input_string is None or input_string == "":
            return None
        input_string = datetime.strptime(input_string, "%Y-%m-%d %H:%M:%S")
        return make_aware(input_string)

    @staticmethod
    def datetime_to_datetime_str(input_string):

        if input_string is None or input_string == "":
            return None
        input_string = datetime.strptime(input_string, "%Y-%m-%d %H:%M:%S")
        return make_aware(input_string)


    @staticmethod
    def format_phone_sanitize_to_str(value) -> str or None:
        if value is None:
            return None
        value = re.sub(r"[\s\-\(\)\+]", "", value)
        value = value[-10:]
        return value if value else None

    @staticmethod
    def contains_phone(fullphone: str, subphone: str) -> bool:
        return SanitazerService.format_phone_sanitize_to_str(subphone) in SanitazerService.format_phone_sanitize_to_str(fullphone)