from django.contrib import admin
from django.urls import include, path

from LittleLemonAPI.views import bookings_page

urlpatterns = [
    path("admin/", admin.site.urls),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.authtoken")),
    path("bookings-page/", bookings_page),
    path("api/", include("LittleLemonAPI.urls")),
]
