from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from functools import wraps
from django.db.models import Count, F, Sum, DecimalField
from datetime import timedelta
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.utils.dateparse import parse_date

from django.contrib.auth import get_user_model

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse

from club.models import Profile, CatalogItem, Category
from .forms import CatalogItemForm, CategoryForm, StaffProfileForm, StaffCreateForm, TrainingSessionForm
from shop.models import Order, OrderItem
from training.models import ClassBooking, TrainingSession


def backoffice_required(view_func):
    @login_required(login_url="login")
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        profile = Profile.objects.filter(user=request.user).first()

        if not profile or profile.role not in (
            Profile.Role.POWER_USER,
            Profile.Role.SUPER_ADMIN,
        ):
            return HttpResponseForbidden("You don’t have access to this area.")

        return view_func(request, *args, **kwargs)

    return wrapper


@backoffice_required
def home(request):
    return render(request, "backoffice/home.html")

@backoffice_required
def catalogue(request):
    items = CatalogItem.objects.select_related("category").order_by("name")
    return render(request, "backoffice/catalogue.html", {"items": items})


@backoffice_required
def item_form(request, item_id=None):
    item = get_object_or_404(CatalogItem, pk=item_id) if item_id else None

    if request.method == "POST":
        form = CatalogItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Catalogue item saved.")
            return redirect("backoffice_catalogue")
    else:
        form = CatalogItemForm(instance=item)

    return render(request, "backoffice/catalog_item_form.html", {
        "form": form,
        "item": item,
    })


@backoffice_required
def item_delete(request, item_id):
    if request.user.profile.role != Profile.Role.SUPER_ADMIN:
        return HttpResponseForbidden("Only Super Admins can delete catalogue items.")

    item = get_object_or_404(CatalogItem, pk=item_id)

    if request.method == "POST":
        item.delete()
        messages.success(request, "Catalogue item deleted.")
        return redirect("backoffice_catalogue")

    return render(request, "backoffice/confirm_delete.html", {"item": item})

@backoffice_required
def categories(request):
    category_list = Category.objects.order_by("name")
    return render(request, "backoffice/categories.html", {
        "categories": category_list,
    })


@backoffice_required
def category_form(request, category_id=None):
    category = get_object_or_404(Category, pk=category_id) if category_id else None

    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category saved.")
            return redirect("backoffice_categories")
    else:
        form = CategoryForm(instance=category)

    return render(request, "backoffice/category_form.html", {
        "form": form,
        "category": category,
    })


@backoffice_required
def category_delete(request, category_id):
    if request.user.profile.role != Profile.Role.SUPER_ADMIN:
        return HttpResponseForbidden("Only Super Admins can delete categories.")

    category = get_object_or_404(Category, pk=category_id)

    if request.method == "POST":
        if CatalogItem.objects.filter(category=category).exists():
            messages.error(request, "Move or remove this category’s items before deleting it.")
            return redirect("backoffice_categories")

        if Category.objects.filter(parent=category).exists():
            messages.error(request, "Move or remove this category’s subcategories first.")
            return redirect("backoffice_categories")

        category.delete()
        messages.success(request, "Category deleted.")
        return redirect("backoffice_categories")

    return render(request, "backoffice/category_confirm_delete.html", {
        "category": category,
    })

@backoffice_required
def staff(request):
    profiles = Profile.objects.select_related("user").order_by("user__username")
    return render(request, "backoffice/staff.html", {"profiles": profiles})


@backoffice_required
def staff_form(request, profile_id):
    if request.user.profile.role != Profile.Role.SUPER_ADMIN:
        return HttpResponseForbidden("Only Super Admins can change user roles.")

    profile = get_object_or_404(Profile, pk=profile_id)

    if request.method == "POST":
        form = StaffProfileForm(request.POST, instance=profile)
        if form.is_valid():
            if profile.user == request.user and form.cleaned_data["role"] != profile.role:
                form.add_error("role", "You can’t change your own role.")
            else:
                form.save()
                messages.success(request, "User profile updated.")
                return redirect("backoffice_staff")
    else:
        form = StaffProfileForm(instance=profile)

    return render(request, "backoffice/staff_form.html", {
        "form": form,
        "profile": profile,
    })

@backoffice_required
def staff_delete(request, profile_id):
    if request.user.profile.role != Profile.Role.SUPER_ADMIN:
        return HttpResponseForbidden("Only Super Admins can delete users.")

    profile = get_object_or_404(Profile, pk=profile_id)

    if request.method == "POST":
        if profile.user == request.user:
            messages.error(request, "You can’t delete the account you’re using.")
            return redirect("backoffice_staff")

        if profile.role == Profile.Role.SUPER_ADMIN and Profile.objects.filter(
            role=Profile.Role.SUPER_ADMIN
        ).count() <= 1:
            messages.error(request, "You can’t delete the last Super Admin.")
            return redirect("backoffice_staff")

        if (
            Order.objects.filter(user=profile.user).exists()
            or ClassBooking.objects.filter(member=profile.user).exists()
        ):
            messages.error(request, "This user has order or booking history and can’t be deleted.")
            return redirect("backoffice_staff")

        profile.user.delete()
        messages.success(request, "User deleted.")
        return redirect("backoffice_staff")

    return render(request, "backoffice/staff_confirm_delete.html", {
        "profile": profile,
    })

@backoffice_required
def staff_create(request):
    if request.user.profile.role != Profile.Role.SUPER_ADMIN:
        return HttpResponseForbidden("Only Super Admins can create users.")

    if request.method == "POST":
        form = StaffCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(
                user=user,
                role=form.cleaned_data["role"],
            )
            messages.success(request, "User account created.")
            return redirect("backoffice_staff")
    else:
        form = StaffCreateForm()

    return render(request, "backoffice/staff_create.html", {"form": form})

@backoffice_required
def sessions(request):
    session_list = (
        TrainingSession.objects
        .annotate(booked_count=Count("bookings"))
        .order_by("-starts_at")
    )
    return render(request, "backoffice/sessions.html", {
        "sessions": session_list,
    })


@backoffice_required
def session_form(request, session_id=None):
    session = get_object_or_404(TrainingSession, pk=session_id) if session_id else None

    if request.method == "POST":
        form = TrainingSessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, "Training session saved.")
            return redirect("backoffice_sessions")
    else:
        form = TrainingSessionForm(instance=session)

    return render(request, "backoffice/session_form.html", {
        "form": form,
        "session": session,
    })


@backoffice_required
def session_delete(request, session_id):
    if request.user.profile.role != Profile.Role.SUPER_ADMIN:
        return HttpResponseForbidden("Only Super Admins can delete sessions.")

    session = get_object_or_404(TrainingSession, pk=session_id)

    if request.method == "POST":
        if ClassBooking.objects.filter(session=session).exists():
            messages.error(request, "This session has bookings and can’t be deleted.")
            return redirect("backoffice_sessions")

        session.delete()
        messages.success(request, "Training session deleted.")
        return redirect("backoffice_sessions")

    return render(request, "backoffice/session_confirm_delete.html", {
        "session": session,
    })

@backoffice_required
def booking_list(request):
    bookings = (
        ClassBooking.objects
        .select_related("member", "session")
        .order_by("-booked_at")
    )
    return render(request, "backoffice/bookings.html", {
        "bookings": bookings,
    })


@backoffice_required
def booking_cancel(request, booking_id):
    if request.method == "POST":
        booking = get_object_or_404(ClassBooking, pk=booking_id)
        booking.delete()
        messages.success(request, "Class booking cancelled.")

    return redirect("backoffice_bookings")

def super_admin_only(request):
    return (
        request.user.is_authenticated
        and Profile.objects.filter(
            user=request.user,
            role=Profile.Role.SUPER_ADMIN,
        ).exists()
    )


@backoffice_required
def analytics(request):
    if not super_admin_only(request):
        return HttpResponseForbidden("Only Super Admins can view analytics.")

    return render(request, "backoffice/analytics.html", {
        "categories": Category.objects.filter(is_active=True).order_by("name"),
    })


@backoffice_required
def analytics_data(request):
    if not super_admin_only(request):
        return HttpResponseForbidden("Only Super Admins can view analytics.")

    today = timezone.localdate()
    start = parse_date(request.GET.get("start", "")) or today - timedelta(days=29)
    end = parse_date(request.GET.get("end", "")) or today

    lines = OrderItem.objects.filter(order__created_at__date__range=(start, end))
    category_id = request.GET.get("category")

    if category_id and Category.objects.filter(pk=category_id).exists():
        lines = lines.filter(item__category_id=category_id)

    revenue_sum = Sum(
        F("unit_price") * F("quantity"),
        output_field=DecimalField(max_digits=12, decimal_places=2),
    )

    summary = lines.aggregate(
        total_orders=Count("order_id", distinct=True),
        revenue=revenue_sum,
    )

    daily_orders = list(
        lines.values(day=TruncDate("order__created_at"))
        .annotate(orders=Count("order_id", distinct=True), revenue=revenue_sum)
        .order_by("day")
    )

    best_sellers = list(
        lines.values("item_name")
        .annotate(units_sold=Sum("quantity"))
        .order_by("-units_sold")[:5]
    )

    sold_ids = lines.filter(item_id__isnull=False).values_list("item_id", flat=True)
    unsold = CatalogItem.objects.filter(is_active=True).exclude(id__in=sold_ids)

    if category_id and Category.objects.filter(pk=category_id).exists():
        unsold = unsold.filter(category_id=category_id)

    User = get_user_model()
    registrations = list(
        User.objects.filter(date_joined__date__range=(start, end))
        .annotate(day=TruncDate("date_joined"))
        .values("day")
        .annotate(users=Count("id"))
        .order_by("day")
    )

    return JsonResponse({
        "total_orders": summary["total_orders"] or 0,
        "revenue": summary["revenue"] or 0,
        "daily_orders": daily_orders,
        "best_sellers": best_sellers,
        "unsold_items": list(unsold.values("name")[:10]),
        "registrations": registrations,
    })