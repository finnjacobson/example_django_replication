import os

from django.db.models import Q
from django.shortcuts import render, redirect

from company.models import Employees

SECRET_CODE = os.getenv("REGISTRATION_INVITE_CODE")


def login_view(request):
    if request.session.get("employee_id"):
        return redirect("pwa_vehicle_vehicle_form")

    if request.method == "POST":
        raw_input = request.POST.get("raw_input", "").strip()

        try:
            emp = Employees.objects.get(Q(email__iexact=raw_input) | Q(phone=raw_input))
            request.session["employee_id"] = emp.id
            return redirect("pwa_vehicle_vehicle_form")
        except Employees.DoesNotExist:
            return render(request, "pwa_vehicle/accounts/login.html", {"error": "Invalid credentials"})
        except Exception as e:
            return render(request, "pwa_vehicle/accounts/login.html", {"error": str(e)})

    return render(request, "pwa_vehicle/accounts/login.html")


def logout_view(request):
    request.session.pop("employee_id", None)
    return redirect("pwa_vehicle_login")
