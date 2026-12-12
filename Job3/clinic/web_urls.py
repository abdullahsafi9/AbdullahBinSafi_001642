from django.urls import path
from . import web_views

urlpatterns = [
    path("", web_views.home_view, name="home"),
    path("activate/<uidb64>/<token>/", web_views.activate_account_view, name="activate_account"),
]
