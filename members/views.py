from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from club.models import Profile
from .forms import RegisterForm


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