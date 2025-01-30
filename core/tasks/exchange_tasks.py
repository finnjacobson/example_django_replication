from celery import shared_task

@shared_task(bind=True, name="update_from_exchange", max_retries=5, default_retry_delay=30)
def update_from_exchange_task(self, datetime_after_str, datetime_before_str=None, ignore_diff_properties=False):
    from exchange.services.ExchangeUpdatesService import ExchangeUpdatesService
    try:
        return ExchangeUpdatesService.do_update_from_exchange_sub(datetime_after_str, datetime_before_str, ignore_diff_properties)
    except Exception as exc:
        self.retry(exc=exc)
