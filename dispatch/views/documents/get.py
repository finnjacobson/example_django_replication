from django.views import View
from django.http import HttpRequest, HttpResponse

from company.models import JobTitle
from core.services.DocsService import DocxService
from core.services.DotDeterminantService import DotDeterminantService
from dispatch.models import Dispatch


class DispatchDocsView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        dispatch_id = request.GET.get("id")

        dispatch_instance = (
            Dispatch.objects
            .prefetch_related(
                "equipment_group",
                "equipment_group__truck_entries",
            )
            .select_related("fire", "crew")
            .get(id=dispatch_id)
        )

        incident_ordering = ""
        incident_name = dispatch_instance.fire.incident_name if dispatch_instance.fire else ""
        incident_number = dispatch_instance.fire.fire_number if dispatch_instance.fire else ""
        resource_number = dispatch_instance.ec_number or ""
        contractor = dispatch_instance.company or ""
        dispatch_address = dispatch_instance.contract.dispatch_address if dispatch_instance.contract else ""
        contract_number = dispatch_instance.contract.number if dispatch_instance.contract else ""

        context = {
            "incident_ordering": incident_ordering,
            "incident_name": incident_name,
            "incident_number": incident_number,
            "resource_number": resource_number,
            "contractor": contractor,
            "dispatch_address": dispatch_address,
            "contract_number": contract_number,
        }

        groups = list(dispatch_instance.equipment_group.all())
        truck_entries = [t for g in groups for t in g.truck_entries.all()]

        employees_entries = dispatch_instance.crew.employees.all() if dispatch_instance.crew else []

        vehicles = []
        for truck_entry in truck_entries:
            make = truck_entry.make or ""
            model = truck_entry.model or ""
            # truck_emp_license_state_number = truck_entry.empl or "" #employee.get_param_value("Driver's License State, Number")
            if make and model:
                make_model = f"{make}/{model}"
            else:
                make_model = make or model

            vehicles.append({
                "veh_drv_1": "",
                "veh_drv_2": "",
                "veh_drv_3": "",
                "veh_m": make_model or "",
                "veh_year": truck_entry.year or "",
                "veh_lic": truck_entry.license_plate or ""
            })

        employees = []
        i = 0
        for employee in employees_entries:
            female = employee.get_param_value("Female (Company Manifest)")
            dot_season = DotDeterminantService.get_dot_season(employee=employee)
            i = i + 1
            color_str = dot_season.color
            employees.append({
                "emp_nun": str(i),
                # CHANGED: fix quote nesting in f-string
                "emp_name": f"{employee.get_param_value('surname')}, {employee.get_param_value('given_name')}",
                "emp_m": "" if female else "X",
                "emp_f": female if female else "",
                "emp_ica": employee.get_param_value("ICA Number") or "",
                "emp_ipos": normalize_job_title(employee.get_param_value("job_title")),
                "emp_sc": employee.get_param_value("Sawyer") or "",
                "emp_emt": "",
                "emp_exp": color_str[0].upper() if color_str else ""
            })

        docx_service = DocxService()
        docx_service.setContext(context)
        docx_service.setEmployeesList(employees)
        docx_service.setVehiclesList(vehicles)
        # docx_service.render_docx_to_file()
        res = docx_service.generate_docx_response()

        return res

def normalize_job_title(raw_title: str) -> str:
    if not raw_title:
        return ""

    t = raw_title.upper()

    if "FFT1T" in t or "(F1T" in t:
        return JobTitle.FFT1T.value
    if "FFT1" in t:
        return JobTitle.FFT1.value
    if "FFT2" in t:
        return JobTitle.FFT2.value
    if "CRWBT" in t:
        return JobTitle.CRWBT.value
    if "CRWB" in t:
        return JobTitle.CRWB.value
    if "ENGBT" in t:
        return JobTitle.ENGBT.value
    if "ENGB" in t:
        return JobTitle.ENGB.value
    if "REP" in t:
        return JobTitle.REP.value

    return ""