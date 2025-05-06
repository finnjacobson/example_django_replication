from celery import shared_task

from core.services.CsvService import CsvService


@shared_task(
    name="import_handle_rows",
)
def import_handle_rows_task(**kwargs):
    importer = CsvService()
    importer.handle_data()
