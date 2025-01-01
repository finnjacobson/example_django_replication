from celery import shared_task


@shared_task(name="update_from_exchange")
def do_update_from_exchange_task(datetime_after_str, datetime_before_str=None, ignore_diff_properties=False) -> list[str]:
    # Не работает. после обновления статуса на SUCCESS имя возвращается на стандартное
    # if ignore_diff_properties:
    #     TaskResult.objects.filter(task_id=do_update_from_exchange_task.request.id).update(
    #         task_name=do_update_from_exchange_task.name + 'ignore_diff_properties'
    #     )
    from exchange.services.ExchangeUpdatesService import ExchangeUpdatesService
    return ExchangeUpdatesService.do_update_from_exchange_sub(datetime_after_str, datetime_before_str, ignore_diff_properties)


@shared_task(name="update_from_privser")
def do_update_from_privser_task(contact, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact(contact, ignore_diff_properties)

@shared_task(name="update_from_privser_by_email")
def do_update_from_privser_by_email_task(contact_email, ignore_diff_properties=False):
    from privser.services.PrivserUpdatesService import PrivserUpdatesService
    return PrivserUpdatesService.update_all_fields_from_contact_email(contact_email, ignore_diff_properties)
