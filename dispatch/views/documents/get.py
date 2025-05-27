from django.views import View
from django.http import HttpRequest, HttpResponse

from company.models import Employees_Parameters
from core.services.DocsService import DocxService
from core.services.DotDeterminantService import DotDeterminantService
from dispatch.models import Dispatch


class DispatchDocsView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        dispatch_id = request.GET.get("id")

        dispatch_instance = Dispatch.objects.get(id=dispatch_id)

        incident_ordering = "111"
        incident_name = dispatch_instance.fire.incident_name if dispatch_instance.fire else ""
        incident_number = dispatch_instance.fire.fire_number if dispatch_instance.fire else ""
        resource_number = dispatch_instance.fire.incident_type if dispatch_instance.fire else ""

        context = {
            "incident_ordering": incident_ordering,
            "incident_name": incident_name,
            "incident_number": incident_number,
            "resource_number": resource_number,
        }

        truck_entries = dispatch_instance.equipment_group.truck_entries.all() if dispatch_instance.equipment_group else []
        employees_entries = dispatch_instance.crew.employees.all() if dispatch_instance.crew.employees else []


        vehicles = []
        for truck_entry in truck_entries:
            make = truck_entry.make or ""
            model = truck_entry.model or ""
            if make and model:
                make_model = f"{make}/{model}"
            else:
                make_model = make or model

            vehicles.append({
                "veh_drv_1": "Driver, name#1",
                "veh_drv_2": "Dri22, name#2",
                "veh_m": make_model,
                "veh_year": truck_entry.year,
                "veh_lic": truck_entry.serial_number
            })


        employees = []
        i = 0
        for employee in employees_entries:
            female = Employees_Parameters.objects.filter(employee=employee, contacts_prop__property_name = "Female (Company Manifest)").first()
            sawyer = Employees_Parameters.objects.filter(employee=employee, contacts_prop__property_name = "Sawyer").first()
            dot_season = DotDeterminantService.get_dot_season(employee=employee)
            i = i+1
            employees.append({
                "emp_nun": str(i),
                "emp_name": f"{employee.last_name}, {employee.first_name}",
                "emp_m": "" if female and female.value else "X",
                "emp_f": female.value if female else "",
                "emp_id": employee.id,
                "emp_ipos": dot_season.job_title,
                "emp_sc": sawyer,
                "emp_exp": dot_season.color
            })

        docx_service = DocxService()
        docx_service.setContext(context)
        docx_service.setEmployeesList(employees)
        docx_service.setVehiclesList(vehicles)
        # docx_service.render_docx_to_file()
        res = docx_service.generate_docx_response()

        return res
