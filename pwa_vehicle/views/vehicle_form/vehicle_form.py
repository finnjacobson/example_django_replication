from django.shortcuts import render

from company.models import Employees
from dispatch.models.Dispatch import Truck
from dispatch.models.VehicleCheckout import VehicleCheckout
from frontend.forms import VehicleCheckoutForm
from pwa_vehicle.decorators import employee_required


@employee_required
def vehicle_form_view(request):
    form = VehicleCheckoutForm()
    employee = Employees.objects.get(id=request.session["employee_id"])

    # 👇 Собираем последние статусы по каждому грузовику
    truck_statuses = {}
    for truck in Truck.objects.all():
        last = VehicleCheckout.objects.filter(truck=truck).order_by("-created_at").first()
        if last:
            truck_statuses[truck.id] = "Returning" if last.status == "Checkout" else "Checkout"
        else:
            truck_statuses[truck.id] = "Checkout"

    try:
        if request.method == "POST":
            form = VehicleCheckoutForm(request.POST, request.FILES)
            if form.is_valid():
                checkout = form.save(commit=False)
                checkout.employee = employee
                checkout.save()
                return render(request, "pwa_vehicle/vehicle_form/vehicle_form_done.html", {"employee": employee})
    except Exception as e:
        return render(request, "pwa_vehicle/vehicle_form/vehicle_form.html", {
            "form": form,
            "employee": employee,
            "error": {"error": str(e)},
            "truck_statuses": truck_statuses
        })

    return render(request, "pwa_vehicle/vehicle_form/vehicle_form.html", {
        "form": form,
        "employee": employee,
        "truck_statuses": truck_statuses
    })
