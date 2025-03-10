import json

from django.db.models import Count
from django.db.models.functions import ExtractYear, ExtractMonth
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.cache import cache_page
from django.utils.cache import patch_cache_control
from django.views.decorators.csrf import csrf_exempt

from company.models import Course, TrainingClass
from django.http import JsonResponse

from core.models import Saved_Chart


@staff_member_required
def metrics_charts(request):
    title = "Mertics and charts"
    # employees = Employees.objects.order_by("-id")[:100]

    return render(request, "admin/charts/layout.html", {
        # "employees": employees,
        "title": title
    })

def metrics_charts_test(request):
    title = "Mertics and charts"

    courses = Course.objects.values("id", "training_class_type")

    years = (
        TrainingClass.objects
        .exclude(date__isnull=True)
        .dates("date", "year")
        .values_list("date__year", flat=True)
    )
    available_years = sorted(set(years))

    selected_course = request.GET.get("course_id", "")
    selected_year_from = request.GET.get("year_from", "")
    selected_year_to = request.GET.get("year_to", "")
    selected_chart_type = request.GET.get("chart_type", "line")

    return render(request, "admin/charts/test_chart.html", {
        "title": title,
        "courses": courses,
        "available_years": available_years,
        "selected_course": selected_course,
        "selected_year_from": selected_year_from,
        "selected_year_to": selected_year_to,
        "selected_chart_type": selected_chart_type,
    })
    # data = (
    #     TrainingClass.objects
    #     .values(year=ExtractYear("date"), month=ExtractMonth("date"))
    #     .annotate(count=Count("id"))
    #     .order_by("year", "month")
    # )
    #
    # # Преобразуем в удобный формат для JS
    # years = sorted(set(entry["year"] for entry in data if entry["year"]))
    # data_by_year = {
    #     year: [0] * 12 for year in years
    # }
    #
    # for entry in data:
    #     year, month, count = entry["year"], entry["month"], entry["count"]
    #     if year in data_by_year:
    #         data_by_year[year][month - 1] = count  # JS использует 0-индексированные массивы
    #
    # print(data_by_year)  # Это отдашь в JS



@cache_page(60 * 60 * 2)  # Cache 2 hours
def metrics_charts_data(request):
    course_id = request.GET.get("course_id")
    year_from = request.GET.get("year_from")
    year_to = request.GET.get("year_to")

    query = TrainingClass.objects.annotate(
        year=ExtractYear("date"),
        month=ExtractMonth("date")
    ).filter(year__gte=2010, year__lte=2030)

    if course_id:
        query = query.filter(course_id=course_id)

    if year_from:
        query = query.filter(year__gte=int(year_from))
    if year_to:
        query = query.filter(year__lte=int(year_to))

    data = (
        query.values("year", "month")
        .annotate(count=Count("id"))
        .order_by("year", "month")
    )

    years = sorted(set(entry["year"] for entry in data if entry["year"]))
    data_by_year = {year: [0] * 12 for year in years}

    for entry in data:
        year, month, count = entry["year"], entry["month"], entry["count"]
        if year in data_by_year:
            data_by_year[year][month - 1] = count

    response = JsonResponse(data_by_year)

    patch_cache_control(response, public=True, max_age=60 * 60 * 2)

    return response

@csrf_exempt
def save_chart_settings(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            course_id = data.get("course_id")
            name = data.get("name")
            year_from = data.get("year_from")
            year_to = data.get("year_to")
            chart_type = data.get("chart_type")
            display_order = data.get("display_order", 0)

            # course = Course.objects.filter(id=course_id).first() if course_id else None

            saved_chart = Saved_Chart.objects.create(
                name=name,
                course=course_id,
                year_from=year_from,
                year_to=year_to,
                chart_type=chart_type,
                display_order=display_order
            )

            return JsonResponse({"status": "success", "chart_id": saved_chart.id})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)
