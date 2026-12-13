from django.db.models import Count
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from club.models import Profile

from .models import TrainingSession, ClassBooking


def schedule(request):
    sessions = (
        TrainingSession.objects
        .filter(is_active=True, starts_at__gte=timezone.now())
        .annotate(booked_count=Count("bookings"))
        .order_by("starts_at")
    )

    booked_ids = set()
    has_active_membership = False  # Visitors need a membership before booking
    if request.user.is_authenticated:
        booked_ids = set(
            ClassBooking.objects
            .filter(member=request.user, session__in=sessions)
            .values_list("session_id", flat=True)
        )
        profile = None
    if request.user.is_authenticated:
        profile = Profile.objects.filter(user=request.user).first()
        has_active_membership = bool(
            profile
            and profile.membership_plan
            and profile.membership_until
            and profile.membership_until > timezone.now()
        )

    return render(request, "training/schedule.html", {
        "sessions": sessions,
        "booked_ids": booked_ids,
        "has_active_membership": has_active_membership
    })

@login_required
def book_session(request, session_id):
    if request.method != "POST":
        return redirect("schedule")

    profile = Profile.objects.filter(user=request.user).first()
    if not (
        profile
        and profile.membership_plan
        and profile.membership_until
        and profile.membership_until > timezone.now()
    ):
        messages.error(request, "An active membership is required to book classes.")
        return redirect("catalog")

    session = get_object_or_404(
        TrainingSession,
        pk=session_id,
        is_active=True,
        starts_at__gte=timezone.now(),
    )

    if ClassBooking.objects.filter(session=session, member=request.user).exists():
        messages.info(request, "You’ve already booked this session.")
    elif session.bookings.count() >= session.capacity:
        messages.error(request, "This session is full.")
    else:
        ClassBooking.objects.create(session=session, member=request.user)
        messages.success(request, "Your spot is booked.")

    return redirect("schedule")

@login_required
def cancel_booking(request, booking_id):
    if request.method != "POST":
        return redirect("dashboard")

    booking = get_object_or_404(
        ClassBooking,
        pk=booking_id,
        member=request.user,
    )
    booking.delete()
    messages.success(request, "Your class booking has been cancelled.")

    return redirect("dashboard")