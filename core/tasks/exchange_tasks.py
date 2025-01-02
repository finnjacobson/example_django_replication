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
