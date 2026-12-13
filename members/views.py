from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from training.models import ClassBooking
from shop.models import Order

from club.models import Profile, Rating, CatalogItem
from .forms import RegisterForm, AccountUpdateForm, PhoneUpdateForm


def register(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegisterForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():
        user = form.save()

        # New public registrations always receive the regular member role
        Profile.objects.create(user=user, role=Profile.Role.MEMBER)

        login(request, user)
        messages.success(request, "Your member account is ready.")
        return redirect("home")


    
    return render(request, "members/register.html", {"form": form})

@login_required
def dashboard(request):
    # A profile is created during registration.
    profile = request.user.profile

    upcoming_bookings = (
        ClassBooking.objects
        .filter(
            member=request.user,
            session__is_active=True,
            session__starts_at__gte=timezone.now(),
        )
        .select_related("session")
        .order_by("session__starts_at")
    )

    has_active_membership = bool(
        profile.membership_plan
        and profile.membership_until
        and profile.membership_until > timezone.now()
    )
    orders = (
        Order.objects
        .filter(user=request.user)
        .prefetch_related("items")
        .order_by("-created_at")[:5]
    )
    liked_categories = Rating.objects.filter(
        user=request.user,
        score__gte=4,
    ).values_list("item__category_id", flat=True)

    rated_items = Rating.objects.filter(
        user=request.user,
    ).values_list("item_id", flat=True)

    recommendations = (
        CatalogItem.objects
        .filter(is_active=True, category_id__in=liked_categories)
        .exclude(id__in=rated_items)
        .distinct()[:4]
    )
    return render(request, "members/dashboard.html", {
        "profile": profile,
        "upcoming_bookings": upcoming_bookings,
        "has_active_membership": has_active_membership,
        "orders": orders,
        "recommendations": recommendations,
    })



@login_required
def edit_profile(request):
    profile = request.user.profile

    if request.method == "POST":
        account_form = AccountUpdateForm(request.POST, instance=request.user)
        phone_form = PhoneUpdateForm(request.POST, instance=profile)

        if account_form.is_valid() and phone_form.is_valid():
            account_form.save()
            phone_form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("dashboard")
    else:
        account_form = AccountUpdateForm(instance=request.user)
        phone_form = PhoneUpdateForm(instance=profile)

    return render(request, "members/edit_profile.html", {
        "account_form": account_form,
        "phone_form": phone_form,
    })