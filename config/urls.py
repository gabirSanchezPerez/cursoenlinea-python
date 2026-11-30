from django.urls import include, path

urlpatterns = [
    path("cuenta/", include("apps.accounts.urls")),
]
