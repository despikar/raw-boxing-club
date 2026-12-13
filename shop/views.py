from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.shortcuts import get_object_or_404, render, redirect
from datetime import timedelta
from club.models import CatalogItem, Category, Profile, Rating
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from .models import Order, OrderItem

def catalog(request):
    items = CatalogItem.objects.filter(is_active=True).select_related(
        "category",
        "category__parent",
    ).annotate(
        avg_rating=Avg("ratings__score"), 
        rating_count=Count("ratings"),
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

def add_to_cart(request, item_id):
    if request.method != "POST":
        return redirect("catalog")

    item = get_object_or_404(CatalogItem, pk=item_id, is_active=True)
    cart_items = request.session.get("cart", {})
    key = str(item.id)

    if item.item_type == CatalogItem.ItemType.MEMBERSHIP:
        cart_items[key] = 1
    else:
        cart_items[key] = cart_items.get(key, 0) + 1

    request.session["cart"] = cart_items
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"message": f"{item.name} added to your bag."})

    messages.success(request, f"{item.name} added to your bag.")
    return redirect("catalog")


def cart(request):
    saved_items = request.session.get("cart", {})
    products = CatalogItem.objects.filter(pk__in=saved_items, is_active=True)

    cart_items = []
    total = Decimal("0.00")

    for product in products:
        quantity = int(saved_items[str(product.id)])
        line_total = product.price * quantity
        cart_items.append({
            "product": product,
            "quantity": quantity,
            "line_total": line_total,
        })
        total += line_total

    return render(request, "shop/cart.html", {
        "cart_items": cart_items,
        "total": total,
    })


def remove_from_cart(request, item_id):
    if request.method == "POST":
        cart_items = request.session.get("cart", {})
        cart_items.pop(str(item_id), None)
        request.session["cart"] = cart_items

    return redirect("cart")


@login_required
def checkout(request):
    if request.method != "POST":
        return redirect("cart")

    saved_items = request.session.get("cart", {})
    products = list(
        CatalogItem.objects.filter(pk__in=saved_items, is_active=True)
    )

    if not products:
        messages.error(request, "Your bag is empty.")
        return redirect("cart")

    plans = [
        product for product in products
        if product.item_type == CatalogItem.ItemType.MEMBERSHIP
    ]
    if len(plans) > 1:
        messages.error(request, "Choose one membership plan at a time.")
        return redirect("cart")

    order_lines = []
    total = Decimal("0.00")

    for product in products:
        quantity = 1 if product in plans else max(
            1, int(saved_items.get(str(product.id), 1))
        )
        order_lines.append((product, quantity))
        total += product.price * quantity

    order = Order.objects.create(user=request.user, total=total)

    for product, quantity in order_lines:
        OrderItem.objects.create(
            order=order,
            item=product,
            item_name=product.name,
            unit_price=product.price,
            quantity=quantity,
        )

    if plans:
        profile = Profile.objects.get(user=request.user)
        now = timezone.now()
        starts_at = max(profile.membership_until or now, now)
        profile.membership_plan = plans[0]
        profile.membership_until = starts_at + timedelta(days=30)
        profile.save(update_fields=["membership_plan", "membership_until"])

    request.session["cart"] = {}
    return redirect("order_complete", order_id=order.id)


@login_required
def order_complete(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "shop/order_complete.html", {"order": order})

@login_required
def rate_item(request, item_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required."}, status=405)

    item = get_object_or_404(CatalogItem, pk=item_id, is_active=True)

    try:
        score = int(request.POST.get("score", ""))
    except ValueError:
        return JsonResponse({"error": "Choose a rating from 1 to 5."}, status=400)

    if score < 1 or score > 5:
        return JsonResponse({"error": "Choose a rating from 1 to 5."}, status=400)

    Rating.objects.update_or_create(
        item=item,
        user=request.user,
        defaults={"score": score},
    )

    result = item.ratings.aggregate(
        average=Avg("score"),
        count=Count("id"),
    )
    return JsonResponse({
        "average": round(float(result["average"] or 0), 1),
        "count": result["count"],
    })