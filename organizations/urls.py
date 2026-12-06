from django.urls import path
from . import views

urlpatterns = [
    path("", views.workspace_home, name="workspace_home"),
    path(
        "structure/",
        views.organization_structure,
        name="organization_structure"
    ),
    path(
        "members/",
        views.member_management,
        name="member_management"
    ),
]
