from django.core.management.base import BaseCommand

from company.models import Availability, DispatchingStatus, Interaction
from django.db.models import Count


class Command(BaseCommand):
    help = "cleanTrashDuplicatesCommand"

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE(f"Run cleanTrashDuplicatesCommand."))

        # Availability
        dupes = (
            Availability.objects
            .values(
                "employee",
                "availability_status",
                "date_of_change",
                "date_of_expected_future_change",
                "travel_time",
                "location_state",
                "location_city",
            )
            .annotate(count=Count("id"))
            .filter(count__gt=1)
        )

        for d in dupes:
            entries = Availability.objects.filter(
                employee=d["employee"],
                availability_status=d["availability_status"],
                date_of_change=d["date_of_change"],
                date_of_expected_future_change=d["date_of_expected_future_change"],
                travel_time=d["travel_time"],
                location_state=d["location_state"],
                location_city=d["location_city"],
            ).order_by("id")  # или по updated_at, если нужно

            keep_one = entries.first()
            for e in entries:
                if e != keep_one:
                    print("deleting", e.id, e.employee.id, e.availability_status, e.date_of_change, e.date_of_expected_future_change, e.location_state, e.location_city, e.travel_time, )
                    e.delete()
                # else:
                # print("stay    ", e.id, e.employee.id, e.availability_status, e.date_of_change, e.date_of_expected_future_change, e.location_state, e.location_city, e.travel_time, )

        # DispatchingStatus
        dupes = (
            DispatchingStatus.objects
            .values(
                "employee",
                "date",
                "time",
                "dispatch_status",
                "dispatch_category",
                "positive_interaction",
                "ETA",
                "location",
            )
            .annotate(count=Count("id"))
            .filter(count__gt=1)
        )

        for d in dupes:
            entries = DispatchingStatus.objects.filter(
                employee=d["employee"],
                date=d["date"],
                time=d["time"],
                dispatch_status=d["dispatch_status"],
                dispatch_category=d["dispatch_category"],
                positive_interaction=d["positive_interaction"],
                ETA=d["ETA"],
                location=d["location"],
            ).order_by("id")  # или по updated_at, если нужно

            keep_one = entries.first()
            for e in entries:
                if e != keep_one:
                    print("deleting", e.id, e.employee.id, e.date, e.time, e.dispatch_status, e.dispatch_category, e.positive_interaction, e.ETA, e.location, )
                    e.delete()
                # else:
                #     print("stay    ", e.id, e.employee.id, e.date, e.time, e.dispatch_status, e.dispatch_category, e.positive_interaction, e.ETA, e.location, )

        # Interaction
        dupes = (
            Interaction.objects
            .values(
                "employee",
                "type_of_interaction",
                "date",
                "negative_interaction",
            )
            .annotate(count=Count("id"))
            .filter(count__gt=1)
        )

        for d in dupes:
            entries = Interaction.objects.filter(
                employee=d["employee"],
                type_of_interaction=d["type_of_interaction"],
                date=d["date"],
                negative_interaction=d["negative_interaction"],
            ).order_by("id")  # или по updated_at, если нужно

            keep_one = entries.first()
            for e in entries:
                if e != keep_one:
                    print("deleting", e.id, e.employee.id, e.type_of_interaction, e.date, e.negative_interaction, )
                    e.delete()
                # else:
                #     print("stay    ", e.id, e.employee.id, e.type_of_interaction, e.date, e.negative_interaction, )

        self.stdout.write(self.style.SUCCESS("End cleanTrashDuplicatesCommand."))
