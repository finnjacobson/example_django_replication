"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path("", views.home, name="home")
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path("", Home.as_view(), name="home")
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path("blog/", include("blog.urls"))
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

# from core.admin_panel.views.logs import logs_view
# from core.admin_panel.views.docs_old import docs_view
from core.admin_panel.views.documentation import documentation_view
# from core.views.Exchange.edit_field import ApiView
from core.views.Test.test_py import TestView
from exchange.views.Exchange.create_test_request import create_test_request_to_exchange, create_test_request_to_privser, update_fields_from_privser, \
    set_all_identified_fields_to_exchange
from exchange.views.Exchange.request_to_exchange import request_to_exchange, request_to_exchange_update_statuses_user_not_found, update_contact_from_exchange_by_email
from privser.views.Privser.api import handle_requested_data
from privser.views.Privser.request_to_privser import request_to_privser, update_contact_from_privser_by_email
from privser.views.Privser.create_request_to_privser_from_contact import create_request_to_privser_from_contact


# def docs_old_redirect_view(request):
#     return redirect("docs_old", filename="manual")
def docs_redirect_view(request):
    return redirect("documentation", slug="manual")


urlpatterns = [
    # path("admin/docs_old/", docs_old_redirect_view),
    # path("admin/docs_old/<str:filename>/", docs_view, name="docs_old"),
    path("test", TestView.as_view(), name="test"),
    path("docs/", docs_redirect_view),
    path("admin/docs/<str:slug>/", documentation_view, name="documentation"),
    path("admin/set_all_identified_fields_to_exchange/", set_all_identified_fields_to_exchange, name="set_all_identified_fields_to_exchange"),
    path("admin/create_test_request_to_exchange/", create_test_request_to_exchange, name="create_test_request_to_exchange"),
    path("admin/create_test_request_to_privser/", create_test_request_to_privser, name="create_test_request_to_privser"),
    path('admin/update_fields_from_privser/', update_fields_from_privser, name='update_fields_from_privser'),
    path("admin/update/contact/from/privser/<str:email>", update_contact_from_privser_by_email, name="update_contact_from_privser_by_email"),
    path("admin/update/contact/from/exchange/<str:email>", update_contact_from_exchange_by_email, name="update_contact_from_exchange_by_email"),
    # path("admin/logs/", logs_view, name="logs"),
    path("admin/", admin.site.urls),
    path("markdownx/", include("markdownx.urls")),
    path("api/privser/", handle_requested_data, name="api_privser"),
    path("request/to/exchange/<int:request_to_exchange_id>/<str:operation>", request_to_exchange, name="request_to_exchange"),
    path("request/to/privser/<int:request_to_privser_id>", request_to_privser, name="request_to_privser"),
    path("update/statuses/contacts/", request_to_exchange_update_statuses_user_not_found, name="request_to_exchange_update_statuses_user_not_found"),
    path("create/request/to/privser/<int:contact_id>", create_request_to_privser_from_contact, name="create_request_to_privser_from_contact"),
    # path("api/edit/", api_catch_request, name="api_catch_request"),
    # path("api/edit/", edit_field, name="api_edit_field"),
]
