from datetime import datetime
from urllib.parse import urlparse

from celery import group

from privser.services.PrivserAPIService import PrivserAPIService
from privser.services.PrivserService import PrivserService
from privser.models import Contacts as PrivserContacts
from privser.models import Contacts_Parameters
from core.tasks.privser_tasks import update_from_privser_task
from synchronization.services.SyncService import SyncService


class PrivserUpdatesService(PrivserService):

    @staticmethod
    def get_and_update_all_fields_for_all_contacts(query: str = None, ignore_diff_properties: bool = False):
        privser_api_service = PrivserAPIService()

        result = privser_api_service.get_all_contacts(query)

        # print(result)

        # contact_response = result.get("contacts", [])[0]
        # PrivserUpdatesService.update_all_fields_from_contact(contact_response=contact_response, ignore_diff_properties=ignore_diff_properties)

        # group(
        #     update_from_privser_task.si(contact=contact, ignore_diff_properties=ignore_diff_properties)
        #     for contact in result.get("contacts", [])
        # )().get(timeout=43200)

        group_tasks = group(
            update_from_privser_task.si(contact_response=contact_response, ignore_diff_properties=ignore_diff_properties)
            for contact_response in result.get("contacts", [])
        )
        group_tasks.apply_async()

        # for contact in result.get("contacts", []):
        #     update_from_privser_task.delay(contact=contact, ignore_diff_properties=ignore_diff_properties)

        next_page_url = result.get("meta", {}).get("nextPageUrl")
        if next_page_url:
            print("total: ", result.get("meta", {}).get("total"))
            print("nextPageUrl: ", result.get("meta", {}).get("nextPageUrl"))
            print("currentPage: ", result.get("meta", {}).get("currentPage"))
            print("prevPage: ", result.get("meta", {}).get("prevPage"))
            parsed_url = urlparse(next_page_url)
            query = parsed_url.query
            print("query: ", query)
            PrivserUpdatesService.get_and_update_all_fields_for_all_contacts(query=query, ignore_diff_properties=ignore_diff_properties)

    @staticmethod
    def update_all_fields_from_contact(contact_response, ignore_diff_properties: bool = False):
        fields_arr = PrivserService.get_all_fields_from_contact_response(contact_response)
        PrivserUpdatesService.save_or_update_contacts_from_arr(fields_arr, ignore_diff_properties)

    @staticmethod
    def update_all_fields_from_contact_email(contact_email, ignore_diff_properties: bool = False):
        if contact_email is None:
            return contact_email

        privser_api_service = PrivserAPIService()
        contact_response = privser_api_service.get_contacts_by_query(contact_email)
        contact_response = contact_response.get("contacts")[0]
        fields_arr = PrivserService.get_all_fields_from_contact_response(contact_response)
        PrivserUpdatesService.save_or_update_contacts_from_arr(fields_arr, ignore_diff_properties)
        return contact_email

    @staticmethod
    def save_or_update_contacts_from_arr(fields_arr, ignore_diff_properties: bool = False) -> str:
        contact_id = fields_arr.pop("id")
        email = fields_arr.pop("email")

        last_activity_seconds = fields_arr.pop("lastActivity", 946684800000) / 1000
        last_activity = datetime.fromtimestamp(last_activity_seconds).astimezone()
        date_updated = fields_arr.pop("dateUpdated")

        contacts_obj, created = PrivserContacts.objects.get_or_create(
            contact_id=contact_id,
            defaults={
                "contact_id": contact_id,
                "email": email,
            }
        )

        if created:
            contacts_obj.status_code = PrivserContacts.StatusCode.NEW
        else:
            if not ignore_diff_properties:
                contacts_obj.status_code = PrivserContacts.StatusCode.IN_PROGRESS
            else:
                contacts_obj.status_code = PrivserContacts.StatusCode.NEW

        contacts_obj.date_updated = date_updated
        contacts_obj.last_activity = last_activity
        contacts_obj.email = email
        contacts_obj.save()

        current_properties_in_db_arr = {}
        new_properties_from_aws_arr = {}
        for key, value in fields_arr.items():
            contacts_parameters_obj, created = Contacts_Parameters.objects.get_or_create(
                name=key,
                contacts=contacts_obj,
                defaults={
                    "name": key,
                    "value": value,
                    "contacts": contacts_obj
                }
            )
            if created:
                current_properties_in_db_arr[key] = None
            else:
                current_properties_in_db_arr[key] = contacts_parameters_obj.value
                if contacts_parameters_obj.value != value:
                    contacts_parameters_obj.value = value
                    contacts_parameters_obj.save(update_fields=["value", "updated_at"])

            new_properties_from_aws_arr[key] = value

        if not ignore_diff_properties:
            diff_properties = {}
            for key in current_properties_in_db_arr.keys() & new_properties_from_aws_arr.keys():
                if str(current_properties_in_db_arr[key]) != str(new_properties_from_aws_arr[key]):
                    diff_properties[key] = new_properties_from_aws_arr[key]

            # пробую удалить сохранение changed_properties и отдавать только в обработку Sync
            # changed_properties_new = contacts_obj.changed_properties | diff_properties
            # contacts_obj.changed_properties = changed_properties_new

            changed_properties_new = diff_properties
            # contacts_obj.changed_properties = changed_properties_new

            if changed_properties_new and len(changed_properties_new) > 0:
                # попробую убрать таску и поставить в реал тайм (вроде сработало)
                # SyncService.handle_changed_properties_task(email, changed_properties_privser=changed_properties_new)
                SyncService.handle_changed_properties(email=email, changed_properties_privser=changed_properties_new)
                contacts_obj.status_code = PrivserContacts.StatusCode.IN_PROGRESS
            contacts_obj.test = 3
        else:
            contacts_obj.test = 2
        contacts_obj.save()

        return email
