from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from club.models import CatalogItem, Category


def catalog(request):
    items = CatalogItem.objects.filter(is_active=True).select_related(
        "category",
        "category__parent",
    )

    # Read and trim public filter values
    term = request.GET.get("q", "").strip()[:100]
    color = request.GET.get("color", "").strip()[:40]
    size = request.GET.get("size", "").strip()[:40]
    category_id = request.GET.get("category", "").strip()
    item_type = request.GET.get("type", "").strip()
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()

    if term:
        items = items.filter(name__icontains=term)

    if color:
        items = items.filter(color__icontains=color)

    if size:
        items = items.filter(sizes__icontains=size)

    if item_type in (
        CatalogItem.ItemType.MEMBERSHIP,
        CatalogItem.ItemType.GEAR,
    ):
        items = items.filter(item_type=item_type)

    if category_id.isdigit():
        category = get_object_or_404(Category, pk=category_id, is_active=True)
        category_id = category.pk

        # Selecting a parent category also includes its subcategories
        items = items.filter(
            Q(category=category) | Q(category__parent=category)
        )

    for value, lookup in ((min_price, "gte"), (max_price, "lte")):
        if value:
            try:
                price = Decimal(value)
                if price >= 0:
                    items = items.filter(**{f"price__{lookup}": price})
            except InvalidOperation:
                pass

    categories = Category.objects.filter(is_active=True)

    return render(
        request,
        "shop/catalog.html",
        {
            "items": items,
            "categories": categories,
            "filters": {
                "q": term,
                "color": color,
                "size": size,
                "category": category_id,
                "type": item_type,
                "min_price": min_price,
                "max_price": max_price,
            },
        },
    )