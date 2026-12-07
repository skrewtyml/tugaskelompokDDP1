
from django.contrib import admin
from django.urls import path, include
from organizations import views as organization_views


urlpatterns = [
    path("admin/", admin.site.urls),

    # Landing Page
    path("", organization_views.home, name="home"),

    path(
    "workspaces/create/",
    organization_views.workspace_create,
    name="workspace_create",
    
    ),
    path(
        "workspaces/join/",
        organization_views.workspace_join,
        name="workspace_join",
    ),
    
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