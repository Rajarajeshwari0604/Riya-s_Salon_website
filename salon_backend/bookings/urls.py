from django.urls import path
from .views import home, bookings_api

urlpatterns = [
    path("", home, name="home"),
    path("api/bookings/", bookings_api, name="bookings_api"),
]