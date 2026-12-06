
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path("admin/", admin.site.urls),

    # Organization Management
    path("organizations/", include("organizations.urls")),

    # Workspace Management
    path(
        "w/<int:workspace_id>/",
        include("organizations.urls")
    ),

    # Work Program Management
    path(
        "w/<int:workspace_id>/programs/",
        include("programs.urls")
    ),

    # Accounts
    path("accounts/", include("accounts.urls")),
]
