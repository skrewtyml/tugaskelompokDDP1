
from django.contrib import admin
from django.urls import path, include
from organizations import views as organization_views


urlpatterns = [
    path("admin/", admin.site.urls),

    # Landing Page
    path("", organization_views.home, name="home"),

    # Accounts
    path("accounts/", include("accounts.urls")),

    # Organization Management
    path(
        "w/<int:workspace_id>/",
        include("organizations.urls")
    ),

    # Work Program Management
    path(
        "w/<int:workspace_id>/programs/",
        include("programs.urls")
    ),
]
