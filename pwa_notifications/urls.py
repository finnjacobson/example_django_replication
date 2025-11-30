from django.urls import path

from pwa_notifications.views.main import notifications_view, send_notification_view

urlpatterns = [
    path("", notifications_view, name="notifications_index"),
    path("send/", send_notification_view, name="notifications_send"),
]
