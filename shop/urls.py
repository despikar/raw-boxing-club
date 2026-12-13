from django.urls import path
from . import views

urlpatterns = [
    path("catalog/", views.catalog, name="catalog"),
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:item_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:order_id>/complete/", views.order_complete, name="order_complete"),
    path("rate/<int:item_id>/", views.rate_item, name="rate_item"),
]