from django.http import JsonResponse
from django.shortcuts import render
from django.db.models.functions import ExtractYear, ExtractMonth
from django.db.models import Count
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.cache import cache_page
from django.utils.cache import patch_cache_control
from django.views.decorators.csrf import csrf_exempt
import json

from company.models import Course, TrainingClass
from core.models import Saved_Chart


@staff_member_required
def metrics_charts(request):
    """Рендерит страницу с сохранёнными графиками"""
    title = "Metrics and Charts"
    saved_charts = Saved_Chart.objects.all()

    return render(request, "admin/charts/layout.html", {
        "title": title,
        "saved_charts": saved_charts,
        "filter_chart": None
    })


@staff_member_required
def metrics_charts_settings(request, chart_id=None):
    title = "Metrics and Charts Settings"
    courses = Course.objects.values("id", "training_class_type")

    years = (
        TrainingClass.objects
        .filter(date__year__gte=2010, date__year__lte=2030)
        .exclude(date__isnull=True)
        .dates("date", "year")
        .values_list("date__year", flat=True)
    )
    available_years = sorted(set(years))

    chart = None
    if chart_id:
        chart = Saved_Chart.objects.filter(id=chart_id).first()

    return render(request, "admin/charts/layout.html", {
        "title": title,
        "courses": courses,
        "available_years": available_years,
        "selected_course": str(chart.course_id) if chart else "",
        "selected_year_from": str(chart.year_from) if chart else "",
        "selected_year_to": str(chart.year_to) if chart else "",
        "selected_chart_type": str(chart.chart_type) if chart else "bar",
        "saved_chart": chart,
    })


# @cache_page(60 * 60 * 2)  # Cache 2 hours
def metrics_charts_data(request):
    course_id = request.GET.get("course_id")
    year_from = request.GET.get("year_from")
    year_to = request.GET.get("year_to")

    print("year_from", year_from)
    print("course_id", course_id)

    course_id = int(course_id) if course_id and course_id.isdigit() else None
    year_from = int(year_from) if year_from and year_from.isdigit() else None
    year_to = int(year_to) if year_to and year_to.isdigit() else None

    query = TrainingClass.objects.annotate(
        year=ExtractYear("date"),
        month=ExtractMonth("date")
    )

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

    # patch_cache_control(response, public=True, max_age=60 * 60 * 2)

    return response


@csrf_exempt
def save_chart_settings(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            chart_id = data.get("chart_id")  # Получаем ID графика, если передан
            course_id = data.get("course_id") or None
            name = data.get("name")
            year_from = data.get("year_from") or None
            year_to = data.get("year_to") or None
            chart_type = data.get("chart_type")
            display_order = data.get("display_order", 0)

            # Автогенерация имени, если не передано
            if not name:
                course = Course.objects.filter(id=course_id).first() if course_id else None
                course_name = course.training_class_type if course else "All Courses"
                if year_from and year_to:
                    name = f"{course_name} ({year_from}-{year_to})"
                elif year_from:
                    name = f"{course_name} ({year_from} - ..)"
                elif year_to:
                    name = f"{course_name} (.. - {year_to})"
                else:
                    name = f"{course_name} (.. - ..)"

            if chart_id:
                saved_chart = Saved_Chart.objects.filter(id=chart_id).first()
                if saved_chart:
                    saved_chart.name = name
                    saved_chart.course_id = course_id
                    saved_chart.year_from = year_from
                    saved_chart.year_to = year_to
                    saved_chart.chart_type = chart_type
                    saved_chart.display_order = display_order
                    saved_chart.save()
                    return JsonResponse({"status": "success", "chart_id": saved_chart.id, "message": "Chart updated"})
                else:
                    return JsonResponse({"status": "error", "message": "Chart not found"}, status=404)
            else:
                saved_chart = Saved_Chart.objects.create(
                    name=name,
                    course_id=course_id,
                    year_from=year_from,
                    year_to=year_to,
                    chart_type=chart_type,
                    display_order=display_order
                )
                return JsonResponse({"status": "success", "chart_id": saved_chart.id, "message": "Chart created"})

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid request"}, status=400)
