from django.shortcuts import render


def home(request):
    # Render the landing page for the home URL.
    return render(request, "public_pages/home.html")