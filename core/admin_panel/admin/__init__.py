from . import TaskResultAdmin

# from .ExchangeSentParametersLogsAdmin import ExchangeSentParametersLogsAdmin
# from .EmployeesNewAdmin import EmployeesNewAdmin
from .EmployeesAdmin import EmployeesAdmin
# from .ChangesInContactsAdmin import ChangesInContactsAdmin
from .ContactsPrivserAdmin import ContactsPrivserAdmin
from .ContactsPropAdmin import ContactsPropAdmin
# from .RequestToPrivserAdmin import RequestToPrivserAdmin
from .CustomFieldsAdmin import CustomFieldsAdmin
from .DocumentationPage import DocumentationPageAdmin
# from .CronLogsAdmin import CronLogsAdmin
# from .RequestToExchangeAdmin import RequestToExchangeAdmin
# from .RequestFromPrivserAdmin import RequestFromPrivserAdmin
# from .SyncAdmin import SyncAdmin
from .SyncParametersLogsAdmin import SyncParametersLogsAdmin
from .SyncDeliveryLogsAdmin import SyncDeliveryLogsAdmin
from .EmployeeChangeQueueAdmin import EmployeeChangeQueueAdmin

from .FireCrewAdmin import FireCrewAdmin
from .DispatchingStatusAdmin import DispatchingStatusAdmin
from .EmergencyContactAdmin import EmergencyContactAdmin
from .MSPAAdmin import MSPAAdmin
from .IdentificationDocumentsAdmin import IdentificationDocumentsAdmin
from .ManifestAdmin import ManifestAdmin
from .DrugTestAdmin import DrugTestAdmin
from .NomexCheckOutAdmin import NomexCheckOutAdmin
from .NomexCheckInAdmin import NomexCheckInAdmin
from .EmploymentPacketAdmin import EmploymentPacketAdmin
from .IQCCardAdmin import IQCCardAdmin
from .InteractionAdmin import InteractionAdmin
from .TaskBookAdmin import TaskBookAdmin
from .AvailabilityAdmin import AvailabilityAdmin
from .CurrentAssignedAdmin import CurrentAssignedAdmin
from .TrainingTypeAdmin import TrainingTypeAdmin
from .CourseAdmin import CourseAdmin
from .TrainingClassAdmin import TrainingClassAdmin
from .StudentAdmin import StudentAdmin
from .RateOfPayAdmin import RateOfPayAdmin
from .FireAdmin import FireAdmin
from .CrewAdmin import CrewAdmin
from .FireRunAdmin import FireRunAdmin
from .EvaluationAdmin import EvaluationAdmin
from .DayOnFireAdmin import DayOnFireAdmin
from .CrewTimeReportAdmin import CrewTimeReportAdmin
from .SavedFilterAdmin import SavedFilterAdmin
from .TaskToggleAdmin import TaskToggleAdmin
from .NotesAdmin import NotesAdmin
from .DispatchAdmin import *
from .DispatchInvoicesAdmin import *
from .ContractsAdmin import ContractsAdmin
from .InvoiceAdmin import InvoiceAdmin
from .NomexAdmin import NomexAdmin
from .SawAdmin import SawAdmin
from .RadioAdmin import RadioAdmin
from .PhoneAdmin import PhoneAdmin
from .TruckAdmin import TruckAdmin
from .DrawsAdmin import DrawsAdmin
from .MqttLogAdmin import MqttLogAdmin
from .VehicleCheckoutAdmin import VehicleCheckoutAdmin
from .CompanyAdmin import CompanyAdmin
from .HelpTicketAdmin import HelpTicketAdmin
from .PaychexCompanyWorkersAdmin import PaychexCompanyWorkersAdmin
from .PaychexPaycheckAdmin import PaychexPaycheckAdmin
from .TaskAdmin import TaskAdmin, CategoryAdmin
from .EmployeesStudentsAdmin import EmployeesStudentsAdmin


class GlobalMediaMixin:
    class Media:
        css = {
            "all": (
                "core/collapsible.css",
                "core/custom_styles.css",
                "grappelli/css/admin_breadcrumbs.css",
                "grappelli/css/admin_overrides.css",
                "admin/css/helpticket_overlay.css",
                "admin/css/fixed_admin_header.css",
            )
        }
        js = (
            "grappelli/js/admin_breadcrumbs.js",
            "grappelli/js/grappelli_related_link.js",
            "core/collapsible.js",
            "admin/js/helpticket_overlay_ajax_no_template.js",
        )


for model, model_admin in admin.site._registry.items():
    old_media = getattr(model_admin, "Media", None)

    old_css = tuple(getattr(getattr(old_media, "__class__", None), "css", {}).get("all", [])) if old_media else ()
    old_js = tuple(getattr(getattr(old_media, "__class__", None), "js", ())) if old_media else ()

    bases = (GlobalMediaMixin.Media,)
    if old_media:
        bases += (old_media.__class__,)


    class NewMedia(*bases):
        css = {"all": tuple(set(GlobalMediaMixin.Media.css["all"] + old_css))}
        js = tuple(set(GlobalMediaMixin.Media.js + old_js))


    model_admin.__class__ = type(
        model_admin.__class__.__name__,
        (model_admin.__class__,),
        {"Media": NewMedia}
    )
