from datetime import datetime

from exchangelib import EWSDateTime


class PropertiesService:
    TYPE_STRING = "String"
    TYPE_SYSTEMTIME = "SystemTime"
    TYPE_EWSDATETIME = "EWSDateTime"
    TYPE_NONE = "None"

    @staticmethod
    def parse_date(value):
        formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
            "%H:%M",
        ]

        for date_format in formats:
            try:
                is_date = True
                return is_date, datetime.strptime(value, date_format)
            except ValueError:
                continue
        is_date = False
        return is_date, value

    @staticmethod
    def get_property_type_by_data(value: str) -> str:
        if value is None:
            return ""

        if isinstance(value, EWSDateTime):
            return PropertiesService.TYPE_EWSDATETIME

        is_date, _ = PropertiesService.parse_date(value)
        if is_date:
            property_type = PropertiesService.TYPE_SYSTEMTIME
        else:
            property_type = PropertiesService.TYPE_STRING

        return property_type