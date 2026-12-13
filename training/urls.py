from django.urls import path

from . import views

urlpatterns = [
    path("schedule/", views.schedule, name="schedule"),
    path("book/<int:session_id>/", views.book_session, name="book_session"),
    path("booking/<int:booking_id>/cancel/", views.cancel_booking, name="cancel_booking",),
]