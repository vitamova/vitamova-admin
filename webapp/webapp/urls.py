from django.contrib.admin.forms import AdminAuthenticationForm
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", LoginView.as_view(
        template_name="staff_login.html",
        authentication_form=AdminAuthenticationForm,
        next_page="home",
    ), name="login"),
    path("logout/", LogoutView.as_view(next_page="login"), name="logout"),
]
