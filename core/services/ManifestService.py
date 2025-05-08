from django.db.models import OuterRef, Subquery, Exists
from django.utils.timezone import now
from datetime import timedelta

from company.models import CompanyManifest, Employees


class ManifestService:
    # если хочу брать манифест, только самый свежий по updated_at
    @staticmethod
    def update_is_manifested_flags(employee_id=None):
        twelve_months_ago = now().date() - timedelta(days=365)

        latest_manifest_date = Subquery(
            CompanyManifest.objects.filter(employee=OuterRef("pk"))
            .order_by("-updated_at")
            .values("date")[:1]
        )

        queryset = Employees.objects.annotate(
            latest_date=latest_manifest_date
        )

        if employee_id:
            queryset = queryset.filter(id=employee_id)

        manifested_ids = list(queryset.filter(latest_date__gte=twelve_months_ago).values_list("id", flat=True))
        not_manifested_ids = list(queryset.filter(latest_date__lt=twelve_months_ago).values_list("id", flat=True))

        if manifested_ids:
            Employees.objects.filter(id__in=manifested_ids).update(is_manifested=True)
        if not_manifested_ids:
            Employees.objects.filter(id__in=not_manifested_ids).update(is_manifested=False)

    # если хочу выбирать из всех манифестов
    # @staticmethod
    # def update_is_manifested_flags_from_all_dates():
    #     twelve_months_ago = now().date() - timedelta(days=365)
    #
    #     recent_manifest_exists = Exists(
    #         CompanyManifest.objects.filter(
    #             employee=OuterRef("pk"),
    #             date__gte=twelve_months_ago
    #         )
    #     )
    #
    #     manifested_ids = list(
    #         Employees.objects.annotate(has_recent=recent_manifest_exists)
    #         .filter(has_recent=True)
    #         .values_list("id", flat=True)
    #     )
    #
    #     not_manifested_ids = list(
    #         Employees.objects.annotate(has_recent=recent_manifest_exists)
    #         .filter(has_recent=False)
    #         .values_list("id", flat=True)
    #     )
    #
    #     if manifested_ids:
    #         Employees.objects.filter(id__in=manifested_ids).update(is_manifested=True)
    #     if not_manifested_ids:
    #         Employees.objects.filter(id__in=not_manifested_ids).update(is_manifested=False)
