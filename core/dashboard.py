from urllib.parse import urlencode

from django.test import RequestFactory
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from grappelli.dashboard import modules, Dashboard
from grappelli.dashboard.modules import DashboardModule

from core.models import Saved_Filter
from core.views.metrics_charts import metrics_charts_dashboard


# from grappelli.dashboard.utils import get_admin_site_name

class ChartModule(DashboardModule):
    template = "admin/charts/chart_dashboard.html"

    def __init__(self, **kwargs):
        super().__init__(title="Charts", column=3, **kwargs)

    def init_with_context(self, context):
        request = context.get("request")

        if request:
            response = metrics_charts_dashboard(request)
            context["chart_content"] = response.content.decode("utf-8") if hasattr(response, "content") else ""
        else:
            fake_request = RequestFactory().get(reverse("metrics_charts_dashboard"))
            response = metrics_charts_dashboard(fake_request)
            context["chart_content"] = response.content.decode("utf-8") if hasattr(response, "content") else ""

class CustomIndexDashboard(Dashboard):
    class Media:
        # js = ("npm/chart.js")
        css = {
            "all": ("grappelli/css/custom_dashboard.css",)
        }

    def init_with_context(self, context):
        user = context["request"].user
        # site_name = get_admin_site_name(context)

        saved_filters = Saved_Filter.objects.filter(dashboard=True).order_by("order")

        # Формируем список ссылок на сохранённые фильтры
        filter_links = [
            {
                "title": f"{f.name}",
                "url": reverse("employees_table") + "?" + urlencode(f.params),
                "external": False,
            }
            for f in saved_filters
        ]

        self.children.append(modules.LinkList(
            _('Employees'),
            column=1,
            children=[
                {
                    'title': 'Employees',
                    'url': reverse('employees_table'),
                    'external': False,
                },
                *filter_links,
            ],
        ))

        # self.children.append(modules.ModelList(
        #     _("Company original"),
        #     column=1,
        #     collapsible=False,
        #     models=(
        #         "company.models.Employees.Employees",
        #     )
        # ))

        self.children.append(modules.ModelList(
            _("Properties"),
            column=1,
            collapsible=False,
            models=(
                "company.models.Employees.DispatchingStatus",
                "company.models.Employees.EmergencyContact",
                "company.models.Employees.MSPA",
                "company.models.Employees.IdentificationDocuments",
                "company.models.Employees.CompanyManifest",
                "company.models.Employees.DrugTest",
                "company.models.Employees.NomexCheckOut",
                "company.models.Employees.NomexCheckIn",
                "company.models.Employees.EmploymentPacket",
                "company.models.Employees.IQCCard",
                "company.models.Employees.Interaction",
                "company.models.Employees.TaskBook",
                "company.models.Employees.Availability",
                "company.models.Employees.CurrentAssigned",
                "company.models.Employees.RateOfPay",
                "company.models.Employees.Draws",
            )
        ))

        self.children.append(modules.ModelList(
            _("Exchange"),
            column=1,
            collapsible=False,
            # css_classes=("collapse closed",),
            models=(
                "company.models.Employees.ContactsExchange",
                "exchange.models.ContactsProp.Contacts_Prop",
            ),
        ), )

        self.children.append(modules.ModelList(
            _("Privser"),
            column=1,
            collapsible=False,
            # css_classes=("collapse closed",),
            models=(
                "privser.models.Contacts.Contacts",
                "privser.models.CustomFields.Custom_Fields",
                "privser.models.RequestFromPrivser.Request_From_Privser",
            ),
        ))

        self.children.append(modules.ModelList(
            _("Logs"),
            column=1,
            collapsible=False,
            # css_classes=("collapse closed",),
            models=(
                # "synchronization.models.Sync.*",
                "synchronization.models.SyncParametersLogs.Sync_Parameters_Logs",
                "company.models.EmployeeChangeQueue.Employee_Change_Queue",
                "core.models.MqttLog.Mqtt_Log",
            ),
        ))

        self.children.append(
            modules.LinkList(
                _("Fire crews management"),
                column=2,
                collapsible=False,
                children=[
                    {
                        "title": _("Fire crews (list)"),
                        "url": reverse("admin:company_firecrew_changelist"),
                        "external": False,
                    },
                    {
                        "title": _("Crews management"),
                        "url": reverse("crews_management"),
                        "external": False,
                    },
                ],
            )
        )

        self.children.append(modules.ModelList(
            _("Training"),
            column=2,
            collapsible=False,
            # css_classes=("collapse closed",),
            models=(
                "company.models.Employees.TrainingType",
                "company.models.Employees.Course",
                "company.models.Employees.TrainingClass",
                "company.models.Employees.Student",
            ),
        ))

        self.children.append(modules.ModelList(
            _("Dispatch"),
            column=2,
            collapsible=False,
            # css_classes=("collapse closed",),
            models=(
                # "dispatch.models.Dispatch.*",
                "dispatch.models.*",
            ),
        ))

        self.children.append(modules.ModelList(
            _("Fire History"),
            column=2,
            collapsible=False,
            # css_classes=("collapse closed",),
            models=(
                "company.models.Employees.Fire",
                "company.models.Employees.Crew",
                "company.models.Employees.FireRun",
                "company.models.Employees.DayOnFire",
                "company.models.Employees.CrewTimeReport",
                "company.models.Employees.Evaluation",
            ),
        ))

        # self.children.append(modules.Group(
        #     _("Remote servers"),
        #     column=1,
        #     collapsible=False,
        #     children=[
        #         modules.ModelList(
        #             _("Exchange"),
        #             column=1,
        #             collapsible=False,
        #             css_classes=("collapse closed",),
        #             models=("exchange.models.Contacts.Contacts",),
        #         ),
        #         modules.ModelList(
        #             _("Privser"),
        #             column=1,
        #             collapsible=False,
        #             css_classes=("collapse closed",),
        #             models=("privser.models.CustomFields.Custom_Fields",),
        #         )
        #     ]
        # ))

        # append an app list module for "Applications"
        # self.children.append(modules.AppList(
        #     _("AppList: Applications"),
        #     collapsible=True,
        #     column=1,
        #     css_classes=("collapse closed",),
        #     exclude=("django.contrib.*",),
        # ))

        self.children.append(modules.RecentActions(
            _("Recent actions"),
            limit=5,
            collapsible=False,
            column=3,
            # include_list=("django_celery_results.TaskResult",),
            exclude_list=(
                "django_celery_results.TaskResult",
                "django_celery_results.GroupResult",
                "synchronization.sync_parameters_logs",
                "core.mqtt_log",
            ),
            css_classes=["g-d-12"]
        ))
        self.children.append(modules.ModelList(
            _("Celery"),
            column=3,
            collapsible=True,
            css_classes=("collapse closed grp-closed g-d-12",),
            models=("django_celery_results.*",),
        ))
        self.children.append(modules.ModelList(
            _("Administration"),
            column=3,
            collapsible=True,
            css_classes=("collapse closed grp-closed g-d-12",),
            models=("django.*",),
        ))

        if user.is_superuser:
            self.children.append(modules.LinkList(
                _('Additional..'),
                column=3,
                css_classes=["collapse closed grp-closed g-d-12"],
                children=[
                    {
                        'title': _('Update fields from Privser'),
                        'url': reverse('update_fields_from_privser'),
                        'external': False,
                    },
                    {
                        'title': _('External Sync'),
                        'url': reverse('external_sync'),
                        'external': False,
                    },
                    {
                        'title': _('External PDF'),
                        'url': reverse('external_pdf'),
                        'external': False,
                    },
                    {
                        "title": _("Filters settings"),
                        "url": reverse("admin:core_saved_filter_changelist"),
                        "external": False,
                    },
                    {
                        'title': _('Metrics and charts'),
                        'url': reverse('metrics_charts'),
                        'external': False,
                    },
                    {
                        'title': _('csv_import'),
                        'url': reverse('csv_import'),
                        'external': False,
                    },
                ]
            ))

        self.children.append(modules.ModelList(
            _("Documentation"),
            column=3,
            collapsible=True,
            css_classes=("collapse closed grp-closed g-d-12",),
            models=("core.models.DocumentationPage.Documentation_Page",),
        ))

        self.children.append(ChartModule())



# (<class 'django_celery_results.models.TaskResult'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'django_celery_results.models.GroupResult'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.ContactsExchange'>, {'add': False, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.Employees'>, {'add': False, 'change': True, 'delete': True, 'view': True}),
# (<class 'exchange.models.ContactsProp.Contacts_Prop'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'privser.models.Contacts.Contacts'>, {'add': False, 'change': True, 'delete': True, 'view': True}),
# (<class 'privser.models.CustomFields.Custom_Fields'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'privser.models.RequestFromPrivser.Request_From_Privser'>, {'add': False, 'change': True, 'delete': True, 'view': True}),
# (<class 'core.models.DocumentationPage.Documentation_Page'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'synchronization.models.Sync.Sync'>, {'add': False, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.DispatchingStatus'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.EmergencyContact'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.MSPA'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.IdentificationDocuments'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.CompanyManifest'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.DrugTest'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.NomexCheckOut'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.NomexCheckIn'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.EmploymentPacket'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.IQCCard'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.Interaction'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.TaskBook'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.Availability'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.CurrentAssigned'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.RateOfPay'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.Course'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.TrainingClass'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.Student'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.Fire'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.Crew'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.FireRun'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.DayOnFire'>, {'add': True, 'change': True, 'delete': True, 'view': True}),
# (<class 'company.models.Employees.CrewTimeReport'>, {'add': True, 'change': True, 'delete': True, 'view': True})
# (<class 'company.models.Employees.Evaluation'>, {'add': True, 'change': True, 'delete': True, 'view': True}),

# 🔹 auth.models.models.Group
# 🔹 auth.models.models.User
# 🔹 django_celery_results.models.models.TaskResult
# 🔹 django_celery_results.models.models.GroupResult
# 🔹 exchange.models.Employees.ContactsExchange
# 🔹 company.models.Employees.Employees
# 🔹 privser.models.Contacts.Contacts
# 🔹 exchange.models.ContactsProp.Contacts_Prop
# 🔹 privser.models.CustomFields.Custom_Fields
# 🔹 core.models.DocumentationPage.Documentation_Page
# 🔹 privser.models.RequestFromPrivser.Request_From_Privser
# 🔹 synchronization.models.Sync.Sync
# 🔹 company.models.Employees.DispatchingStatus
# 🔹 company.models.Employees.EmergencyContact
# 🔹 company.models.Employees.MSPA
# 🔹 company.models.Employees.IdentificationDocuments
# 🔹 company.models.Employees.CompanyManifest
# 🔹 company.models.Employees.DrugTest
# 🔹 company.models.Employees.NomexCheckOut
# 🔹 company.models.Employees.NomexCheckIn
# 🔹 company.models.Employees.EmploymentPacket
# 🔹 company.models.Employees.IQCCard
# 🔹 company.models.Employees.Interaction
# 🔹 company.models.Employees.TaskBook
# 🔹 company.models.Employees.Availability
# 🔹 company.models.Employees.CurrentAssigned
# 🔹 company.models.Employees.RateOfPay

