from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("clinic.urls")),
    path("", include("clinic.web_urls")),
]
