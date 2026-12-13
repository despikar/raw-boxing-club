from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from training.models import TrainingSession


class Command(BaseCommand):
    help = "Add three sample boxing sessions to the schedule."

    def handle(self, *args, **options):
        today = timezone.localtime().replace(second=0, microsecond=0)

        classes = [
            ("Boxing Fundamentals", "Learn stance, footwork and basic punches.", "Coach Ana", 1, 18),
            ("Boxing Skills", "Build technique through focused drills.", "Coach Leo", 2, 19),
            ("Boxing Conditioning", "A full-body boxing fitness session.", "Coach Ana", 3, 17),
        ]

        for name, description, coach, days, hour in classes:
            starts_at = (today + timedelta(days=days)).replace(hour=hour, minute=0)
            TrainingSession.objects.get_or_create(
                name=name,
                starts_at=starts_at,
                defaults={
                    "description": description,
                    "coach": coach,
                    "capacity": 12,
                },
            )

        self.stdout.write(self.style.SUCCESS("Added sample schedule sessions."))