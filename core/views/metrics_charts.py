from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required

from company.models import Employees
from django.http import JsonResponse


@staff_member_required  # Ограничивает доступ только для админов
def metrics_charts(request):
    title = "Mertics and charts"
    # employees = Employees.objects.order_by("-id")[:100]

    return render(request, "admin/charts/layout.html", {
        # "employees": employees,
        "title": title
    })


def chart_data(request):
    #TODO не забыть сделать кеширование на сутки
    labels = ["Январь", "Февраль", "Март"]
    data = [10,25,2]

    return JsonResponse({"labels": labels, "data": data})
