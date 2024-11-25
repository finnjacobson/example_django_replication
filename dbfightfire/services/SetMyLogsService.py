import os

from dbfightfire.models.My_Logs import My_Logs

class SetMyLogsService:
    @staticmethod
    def setData(data_to_body, force: bool = False):
        debug = os.getenv('DEBUG', 'False') == 'True'
        if force or debug:
            My_Logs(
                body=data_to_body,
            ).save()
