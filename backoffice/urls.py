from django.urls import path

from . import views

urlpatterns = [
    path("catalogue/", views.catalogue, name="backoffice_catalogue"),
    path("catalogue/new/", views.item_form, name="item_create"),
    path("catalogue/<int:item_id>/edit/", views.item_form, name="item_edit"),
    path("catalogue/<int:item_id>/delete/", views.item_delete, name="item_delete"),
    path("categories/", views.categories, name="backoffice_categories"),
    path("categories/new/", views.category_form, name="category_create"),
    path("categories/<int:category_id>/edit/", views.category_form, name="category_edit"),
    path("categories/<int:category_id>/delete/", views.category_delete, name="category_delete"),
    path("staff/", views.staff, name="backoffice_staff"),
    path("staff/<int:profile_id>/edit/", views.staff_form, name="staff_edit"),
    path("staff/<int:profile_id>/delete/", views.staff_delete, name="staff_delete"),
    path("staff/new/", views.staff_create, name="staff_create"),
    path("training/", views.sessions, name="backoffice_sessions"),
    path("training/new/", views.session_form, name="session_create"),
    path("training/<int:session_id>/edit/", views.session_form, name="session_edit"),
    path("training/<int:session_id>/delete/", views.session_delete, name="session_delete"),
    path("bookings/", views.booking_list, name="backoffice_bookings"),
    path("bookings/<int:booking_id>/cancel/", views.booking_cancel, name="backoffice_cancel_booking"),
    path("analytics/", views.analytics, name="backoffice_analytics"),
    path("analytics/data/", views.analytics_data, name="analytics_data"),

    path("", views.home, name="backoffice_home"),
]