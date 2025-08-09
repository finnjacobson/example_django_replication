from django.views import View
from django.http import HttpRequest, HttpResponse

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
        resource_number = dispatch_instance.ec_number

        context = {
            "incident_ordering": incident_ordering,
            "incident_name": incident_name,
            "incident_number": incident_number,
            "resource_number": resource_number,
        }

        groups = list(dispatch_instance.equipment_group.all())
        truck_entries = [t for g in groups for t in g.truck_entries.all()]

        employees_entries = dispatch_instance.crew.employees.all() if dispatch_instance.crew else []

        vehicles = []
        for truck_entry in truck_entries:
            make = truck_entry.make or ""
            model = truck_entry.model or ""
            if make and model:
                make_model = f"{make}/{model}"
            else:
                make_model = make or model

            vehicles.append({
                "veh_drv_1": "",
                "veh_drv_2": "",
                "veh_m": make_model,
                "veh_year": truck_entry.year,
                "veh_lic": truck_entry.serial_number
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
                "emp_id": employee.get_param_value("ICA Number"),
                "emp_ipos": dot_season.job_title,
                "emp_sc": employee.get_param_value("Sawyer"),
                "emp_exp": color_str[0].upper() if color_str else ""
            })

        docx_service = DocxService()
        docx_service.setContext(context)
        docx_service.setEmployeesList(employees)
        docx_service.setVehiclesList(vehicles)
        # docx_service.render_docx_to_file()
        res = docx_service.generate_docx_response()

        return res
