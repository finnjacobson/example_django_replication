from datetime import datetime

from exchangelib import EWSDateTime


class PropertiesService:
    TYPE_STRING = 'String'
    TYPE_SYSTEMTIME = 'SystemTime'
    TYPE_EWSDATETIME = 'EWSDateTime'
    TYPE_NONE = 'None'

    @staticmethod
    def is_date(value) -> bool:
        date_format = '%Y-%m-%d'
        try:
            datetime.strptime(value, date_format)
            return True
        except ValueError:
            return False

    @staticmethod
    def get_property_type_by_data(value: str) -> str:
        if value is None:
            return ''
        if isinstance(value, EWSDateTime):
            property_type = PropertiesService.TYPE_EWSDATETIME
        elif PropertiesService.is_date(value):
            property_type = PropertiesService.TYPE_SYSTEMTIME
        else:
            property_type = PropertiesService.TYPE_STRING

        return property_type