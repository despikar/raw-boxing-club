from django.conf import settings
from django.db import models


class TrainingSession(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    coach = models.CharField(max_length=100)
    starts_at = models.DateTimeField()
    duration_minutes = models.PositiveSmallIntegerField(default=60)
    capacity = models.PositiveSmallIntegerField(default=12)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} — {self.starts_at:%b %d, %H:%M}"


class ClassBooking(models.Model):
    session = models.ForeignKey(
        TrainingSession,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    member = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="class_bookings",
    )
    booked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # A member can book each session only once.
        constraints = [
            models.UniqueConstraint(
                fields=["session", "member"],
                name="one_booking_per_member_per_session",
            )
        ]

    def __str__(self):
        return f"{self.member.username} — {self.session.name}"