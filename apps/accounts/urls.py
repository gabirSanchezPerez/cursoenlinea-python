from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, reverse_lazy

app_name = "accounts"

urlpatterns = [
    path(
        "entrar/",
        LoginView.as_view(next_page=reverse_lazy("accounts:login")),
        name="login",
    ),
    path(
        "salir/",
        LogoutView.as_view(next_page=reverse_lazy("accounts:login")),
        name="logout",
    ),
]
