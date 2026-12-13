from django.shortcuts import render
from club.models import CatalogItem, Category


def catalog(request):
    # Only show items the club has marked active.
    items = CatalogItem.objects.filter(is_active=True).select_related(
        "category",
        "category__parent",
    )

    categories = Category.objects.filter(is_active=True)

    return render(
        request,
        "shop/catalog.html",
        {"items": items, "categories": categories},
    )