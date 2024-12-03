import os

from dbfightfire.models.MyLogs import My_Logs

class SetMy_LogsService:
    @staticmethod
    def setData(data_to_body, force: bool = False):
        debug = os.getenv('DEBUG', 'False') == 'True'
        if force or debug:
            My_Logs(
                body=data_to_body,
            ).save()
