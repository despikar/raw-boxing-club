from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactMessageForm


def home(request):
    return render(request, "public_pages/home.html")


def about(request):
    # Render the club's introduction page.
    return render(request, "public_pages/about.html")


def contact(request):
    form = ContactMessageForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your message has been received.")
        return redirect("contact")

    return render(request, "public_pages/contact.html", {"form": form})

def custom_404(request, exception):
    return render(request, "public_pages/404.html", status=404)


def custom_500(request):
    return render(request, "public_pages/500.html", status=500)